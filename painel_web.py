"""Rotas do painel local do bot."""
from http import HTTPStatus
import json
import re
from urllib.parse import parse_qs, urlsplit

from automatico import prepare
import garimpo_painel
import regras_grupos
import relatorio_shopee
import shopee_afiliados
from settings import ROOT

ASSETS = {
    "/": ("index.html", "text/html"),
    "/painel.css": ("painel.css", "text/css"),
    "/painel.js": ("painel.js", "text/javascript"),
    "/administracao.js": ("administracao.js", "text/javascript"),
    "/operacao.js": ("operacao.js", "text/javascript"),
    "/inter.woff2": ("inter.woff2", "font/woff2"),
}
ORIGIN = "http://127.0.0.1:8768"


def group_context(server):
    group = server.whatsapp.group_scope()
    if not group:
        return None
    rule = regras_grupos.ref(group).get().to_dict() or {}
    inventory = server.group_inventory or []
    name = next((item["name"] for item in inventory if item["id"] == group), rule.get("nome", group))
    choices = [{"id": key, "nome": title} for key, title in garimpo_painel.GROUP_NICHES.items()
               if regras_grupos.matches(rule, key)]
    return {"id": group, "nome": name, "nichos": choices, "limite": rule.get("limite", 0),
            "intervalo": rule.get("intervalo", 0), "proximo_envio": rule.get("proximo_envio", 0)}


def require_group(server, data):
    group = server.whatsapp.group_scope()
    if not group:
        raise ValueError("Selecione um grupo ativo na aba Grupos.")
    if data.get("grupo", group) != group:
        raise ValueError("O grupo ativo mudou. Atualize a página antes de continuar.")
    return group


def phone_number(value):
    if not isinstance(value, str) or not re.fullmatch(r"\+?[0-9 ().-]{1,30}", value.strip()):
        raise ValueError("Informe o telefone completo com código do país e DDD.")
    number = re.sub(r"\D", "", value)
    if not re.fullmatch(r"[1-9][0-9]{9,14}", number) or (number.startswith("55") and len(number) not in {12, 13}):
        raise ValueError("Informe o telefone completo com código do país e DDD, como +55 11 91234-5678.")
    return number


def get(handler, queue):
    url = urlsplit(handler.path)
    path = url.path
    if path in ASSETS:
        name, mime = ASSETS[path]
        data = (ROOT / "painel" / name).read_bytes()
        handler.send_response(HTTPStatus.OK)
        handler.send_header("Content-Type", f"{mime}; charset=utf-8" if mime.startswith("text/") else mime)
        handler.send_header("Content-Length", str(len(data)))
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("X-Content-Type-Options", "nosniff")
        handler.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' https://*.img.susercontent.com https://cf.shopee.com.br; frame-ancestors 'none'; base-uri 'none'")
        handler.end_headers()
        handler.wfile.write(data)
    elif path == "/painel/sessao":
        admin = handler.server.admin
        handler.answer(200, {"autenticado": admin.authorized(handler.headers), "ativado": admin.profile.exists()})
    elif not handler.server.admin.authorized(handler.headers):
        handler.answer(401, {"erro": "Entre como administrador mestre."})
    elif path == "/painel/administracao/whatsapp":
        handler.answer(200, handler.server.whatsapp.status())
    elif path in {"/painel/administracao/artes/chave", "/painel/administracao/descricao/chave"}:
        key = (handler.server.whatsapp.arts_key(description=True) if "/descricao/" in path
               else handler.server.whatsapp.arts_key())
        if key:
            handler.answer(200, {"chave": key})
        else:
            handler.answer(409, {"erro": "Conecte o WhatsApp e aguarde o serviço de artes iniciar."})
    elif path == "/painel/administracao/logs":
        filters = parse_qs(url.query)
        handler.answer(200, {"eventos": handler.server.events.recent(
            filters.get("nivel", [None])[0], filters.get("origem", [None])[0])})
    elif path == "/painel/grupos":
        server = handler.server
        saved, active = server.whatsapp.saved_destinations()
        handler.answer(200, {"grupos": server.group_inventory, "configurados": server.configured_groups,
                             "aviso": server.group_issue, "modo": server.mode,
                             "salvos": saved, "destinos": active})
    elif path in {"/painel/garimpo", "/painel/garimpo-automatico"}:
        context = group_context(handler.server)
        automatic = path.endswith("-automatico")
        allowed = {item["id"] for item in context["nichos"]} if context else set()
        niches = [{"id": key, "nome": name} for key, (name, _) in garimpo_painel.NICHES.items()
                  if garimpo_painel.offer_niche(key) in allowed and (not automatic or key != "personalizado")]
        state = {}
        if context:
            load = garimpo_painel.automatic_status if automatic else garimpo_painel.status
            state = load(context["id"])
        invalid = state.get("filtros") and state["filtros"]["nicho"] not in {item["id"] for item in niches}
        if invalid:
            state.update(filtros=None, erro="Os nichos do grupo mudaram. Salve uma nova configuração.")
            if automatic:
                state["ativo"] = False
            else:
                state.update(sugestoes=[], perfil=None)
        handler.answer(200, {"disponivel": shopee_afiliados.configured(), "grupo": context,
                             "nichos": niches, "modo": handler.server.mode, **state})
    elif path == "/painel/grupos/regras":
        server = handler.server
        saved, _ = server.whatsapp.saved_destinations()
        names = {group["id"]: group["name"] for group in server.group_inventory or []}
        rules = regras_grupos.all_rules()
        groups = []
        for identifier in saved:
            rule = rules.get(regras_grupos.group_tag(identifier), {})
            groups.append({"id": identifier, "nome": names.get(identifier, rule.get("nome", identifier)),
                           **{key: rule.get(key, default) for key, default in
                              (("nichos", []), ("limite", 0), ("intervalo", 0))}})
        handler.answer(200, {"grupos": groups, "ativo": server.whatsapp.group_scope(), "nichos": garimpo_painel.GROUP_NICHES})
    elif path == "/painel/desempenho":
        try:
            report = relatorio_shopee.report(parse_qs(url.query).get("dias", ["7"])[0])
        except (RuntimeError, ValueError, KeyError, TypeError):
            handler.answer(503, {"erro": "Não foi possível consultar o relatório da Shopee."})
        else:
            handler.answer(200, report)
    elif path == "/painel/whitelist":
        handler.answer(200, {"contatos": queue.contacts()})
    elif path == "/painel/fila":
        settings = queue.config()
        context = group_context(handler.server)
        counts, rows = queue.group_overview(settings["revisao"], context["id"]) if context else ({}, [])
        automatic = garimpo_painel.automatic_status(context["id"]) if context else {}
        offers = []
        for row in rows:
            item = row["dados"] or {}
            sends = [{"grupo": handler.server.group_names.get(target, target),
                      "estado": job["estado"], "erro": job.get("erro")}
                     for target, job in sorted(row.get("envios", {}).items())]
            offers.append({"id": row["id"], "estado": row["estado"], "link": row["link"], "erro": row["erro"],
                           "fila": row.get("fila", "manual"),
                           "nicho_id": row.get("nicho", "geral"),
                           "nicho": garimpo_painel.GROUP_NICHES.get(row.get("nicho"), "Geral"),
                           "nome": item.get("nome"), "preco": item.get("por"),
                           "tem_previa": bool(row["dados"]), "envios": sends,
                           "envio_imediato": row.get("envio_imediato", False)})
        handler.answer(200, {"modo": handler.server.mode, "envio_automatico": settings["envio_automatico"],
                             "garimpo_automatico": automatic.get("ativo", False), "grupo": context,
                             "horario_envio": settings.get("horario_envio"),
                             "dentro_do_horario": queue.within_schedule(settings.get("horario_envio")),
                             "proximo_envio": context["proximo_envio"] if context else 0,
                             "limite_envio": {key: settings[key] for key in ("quantidade", "restantes")},
                             "contagens": counts, "ofertas": offers})
    else:
        handler.answer(404, {"erro": "Página não encontrada."})


def save_manual(queue, data, offer_id):
    current = data.get("preco")
    if not isinstance(current, str) or not re.fullmatch(r"[0-9]{1,6}(?:[,.][0-9]{1,2})?", current.strip()):
        raise ValueError("Informe o preço como 38,90.")
    name = data.get("nome")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 500:
        raise ValueError("Informe o nome do produto.")
    if type(data.get("a_partir")) is not bool:
        raise ValueError("Confirme se o preço é uma faixa.")
    def transform(link):
        item = {"link": link, "nome": name.strip(), "por": current.strip().replace(",", "."),
                "a_partir": data["a_partir"]}
        prepare({**item, "chamada": "Olha esse achado da Shopee!"})
        return {"estado": "pronta", "dados": item, "erro": None}

    return queue.revise(offer_id, "revisao", transform, reapprove_price=True)


def post(handler, queue):
    local_origin = "http://" + handler.headers["Host"]
    if handler.headers.get("Origin") != local_origin or handler.headers.get_content_type() != "application/json":
        handler.answer(403, {"erro": "Abra o painel no endereço local do bot."})
        return
    size = int(handler.headers.get("Content-Length", "0"))
    if not 0 < size <= 16384:
        raise ValueError("Envie até 16 KB por vez.")
    data = json.loads(handler.rfile.read(size))
    if not isinstance(data, dict):
        raise ValueError("Dados inválidos.")
    admin = handler.server.admin
    if handler.path in {"/painel/sessao/entrar", "/painel/sessao/ativar"}:
        setup = handler.path.endswith("/ativar")
        status, error, cookie = admin.sign_in(data, setup=setup)
        if cookie:
            handler.server.events.add("painel", "info", "admin_ativado" if setup else "admin_entrou",
                                      "Administrador mestre ativado." if setup else "Sessão administrativa iniciada.")
        elif status == 401:
            handler.server.events.add("painel", "aviso", "admin_acesso_recusado", "Credencial administrativa recusada.")
        handler.answer(status, {"autenticado": True} if cookie else {"erro": error}, cookie=cookie)
    elif not admin.authorized(handler.headers):
        handler.answer(401, {"erro": "Entre como administrador mestre."})
    elif handler.path == "/painel/sessao/sair":
        handler.answer(200, {}, cookie=admin.logout(handler.headers))
    elif handler.path == "/painel/administracao/whatsapp/iniciar":
        handler.server.whatsapp.connect()
        handler.answer(202, {})
    elif handler.path == "/painel/administracao/whatsapp/parar":
        handler.server.whatsapp.disconnect()
        handler.answer(202, {})
    elif handler.path in {"/painel/grupos/adicionar", "/painel/grupos/remover"}:
        handler.server.whatsapp.change_destinations(data.get("link"), handler.path.endswith("/remover"))
        handler.answer(200, {"ok": True})
    elif handler.path == "/painel/grupos/selecionar":
        handler.server.whatsapp.select_destination(data.get("id"), data.get("ativo"))
        handler.answer(200, {"ok": True})
    elif handler.path == "/painel/grupos/regras":
        identifier = data.get("id")
        saved, _ = handler.server.whatsapp.saved_destinations()
        if not isinstance(identifier, str) or identifier not in saved:
            raise ValueError("Selecione um grupo salvo.")
        with handler.server.whatsapp.destination_lock:
            if identifier != handler.server.whatsapp.group_scope():
                raise ValueError("O grupo ativo mudou. Atualize as regras.")
            regras_grupos.save(identifier, data.get("nichos"), data.get("limite"), data.get("intervalo"),
                               garimpo_painel.GROUP_NICHES)
        handler.answer(200, {"ok": True})
    elif handler.path in {"/painel/whitelist", "/painel/whitelist/remover"}:
        number = phone_number(data.get("telefone"))
        if handler.path.endswith("/remover"):
            queue.remove_contact(number)
        else:
            name = data.get("nome", "")
            if not isinstance(name, str) or len(name.strip()) > 80:
                raise ValueError("Use um nome de até 80 caracteres.")
            queue.save_contact(number, name.strip())
        handler.answer(200, {"contatos": queue.contacts()})
    elif handler.path == "/painel/limite-envio":
        if "quantidade" not in data:
            raise ValueError("Escolha quantas ofertas enviar.")
        limit = queue.save_limit(data["quantidade"])
        queue.invalidate_dashboard()
        handler.answer(200, {"limite_envio": limit})
    elif handler.path == "/painel/envio-automatico":
        enabled = data.get("ativo")
        if type(enabled) is not bool:
            raise ValueError("Escolha se o envio automático deve ficar ativo.")
        queue.save_auto(enabled)
        queue.invalidate_dashboard()
        handler.answer(200, {"envio_automatico": enabled})
    elif handler.path == "/painel/garimpo-automatico":
        if not shopee_afiliados.configured():
            raise ValueError("Configure a API de Afiliados da Shopee.")
        garimpo_painel.save_automatic(data, require_group(handler.server, data))
        handler.server.whatsapp.publish_wake.set()
        handler.answer(202, {"ok": True})
    elif handler.path == "/painel/horario-envio":
        queue.save_schedule(data.get("inicio"), data.get("fim"))
        handler.answer(200, {"ok": True})
    elif handler.path in {"/painel/garimpo/filtros", "/painel/garimpo/perfil", "/painel/garimpo/buscar", "/painel/garimpo/aprovar"}:
        if not shopee_afiliados.configured():
            raise ValueError("Configure a API de Afiliados da Shopee.")
        group = require_group(handler.server, data)
        if handler.path.endswith("/aprovar"):
            handler.answer(200, garimpo_painel.approve(data.get("links"), data.get("atualizado"), group))
        else:
            if handler.path.endswith(("/filtros", "/perfil")):
                garimpo_painel.save_filters(data, profile=handler.path.endswith("/perfil"), group=group)
            else:
                garimpo_painel.request_scan(group)
            handler.answer(202, {"ok": True})
    elif handler.path == "/painel/adicionar":
        urls = data.get("links")
        if not isinstance(urls, list) or not 1 <= len(urls) <= 50:
            raise ValueError("Informe de 1 a 50 links por vez.")
        if any(not isinstance(url, str) or len(url) > 4000 for url in urls):
            raise ValueError("Confira os links de afiliado.")
        group = require_group(handler.server, data)
        niche = data.get("nicho") or regras_grupos.default_niche(group)
        if not isinstance(niche, str) or niche not in garimpo_painel.GROUP_NICHES:
            raise ValueError("Escolha o nicho da oferta.")
        garimpo_painel.check_niche(group, niche)
        rows = queue.enqueue(urls, niche=niche, group=group)
        queue.invalidate_dashboard()
        handler.answer(200, {"adicionadas": sum(created for _, created in rows),
                             "existentes": sum(not created for _, created in rows)})
    elif handler.path == "/painel/oferta-nicho":
        identifier, niche = data.get("id"), data.get("nicho")
        if type(identifier) is not int or not 0 < identifier < 2**63:
            raise ValueError("Oferta inválida.")
        if not isinstance(niche, str) or niche not in garimpo_painel.GROUP_NICHES:
            raise ValueError("Escolha o nicho da oferta.")
        group = require_group(handler.server, data)
        queue.change_offer_niche(identifier, group, niche)
        handler.server.whatsapp.publish_wake.set()
        handler.answer(200, {"ok": True})
    elif handler.path == "/painel/enviar-agora":
        offer = data.get("id")
        if type(offer) is not int or not 0 < offer < 2**63:
            raise ValueError("Oferta inválida.")
        server = handler.server
        with server.whatsapp.destination_lock:
            scope = require_group(server, data)
            if server.mode != "enviando" or not server.group_names:
                raise ValueError("Conecte o WhatsApp para enviar ao grupo ativo.")
            queue.request_immediate(offer, [scope], scope=scope)
        server.whatsapp.publish_wake.set()
        handler.answer(202, {"ok": True})
    elif handler.path in {"/painel/tentar", "/painel/previa", "/painel/manual"}:
        offer_id = data.get("id")
        if type(offer_id) is not int or not 0 < offer_id < 2**63:
            raise ValueError("Oferta inválida.")
        group = require_group(handler.server, data)
        row = queue.offer_ref(offer_id).get().to_dict() or {}
        if row.get("grupo") != group:
            raise ValueError("Esta oferta pertence a outra fila de grupo. Atualize a página.")
        if handler.path == "/painel/previa":
            item = queue.read_offer(offer_id)
            item.setdefault("chamada", "Olha esse achado da Shopee!")
            handler.answer(200, {"mensagem": prepare(item)[0]})
            return
        if handler.path == "/painel/manual":
            changed = save_manual(queue, data, offer_id)
            issue = "A oferta precisa estar em revisão."
        else:
            changed = queue.revise(offer_id, "revisao", lambda _: {"estado": "pendente", "erro": None})
            issue = "Esta oferta não tem uma leitura em revisão."
        queue.invalidate_dashboard()
        handler.answer(200 if changed else 409, {} if changed else {"erro": issue})
    else:
        handler.answer(404, {"erro": "Operação desconhecida."})
