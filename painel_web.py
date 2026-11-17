"""Rotas do painel local do bot."""
from http import HTTPStatus
import json
import re
from urllib.parse import parse_qs, urlsplit

from automatico import prepare
from settings import ROOT

ASSETS = {
    "/": ("index.html", "text/html"),
    "/painel.css": ("painel.css", "text/css"),
    "/painel.js": ("painel.js", "text/javascript"),
    "/administracao.js": ("administracao.js", "text/javascript"),
}
ORIGIN = "http://127.0.0.1:8768"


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
        handler.send_header("Content-Type", f"{mime}; charset=utf-8")
        handler.send_header("Content-Length", str(len(data)))
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("X-Content-Type-Options", "nosniff")
        handler.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        handler.end_headers()
        handler.wfile.write(data)
    elif path == "/painel/sessao":
        admin = handler.server.admin
        handler.answer(200, {"autenticado": admin.authorized(handler.headers), "ativado": admin.profile.exists()})
    elif not handler.server.admin.authorized(handler.headers):
        handler.answer(401, {"erro": "Entre como administrador mestre."})
    elif path == "/painel/administracao/whatsapp":
        handler.answer(200, handler.server.whatsapp.status())
    elif path == "/painel/administracao/logs":
        filters = parse_qs(url.query)
        handler.answer(200, {"eventos": handler.server.events.recent(
            filters.get("nivel", [None])[0], filters.get("origem", [None])[0])})
    elif path == "/painel/grupos":
        server = handler.server
        handler.answer(200, {"grupos": server.group_inventory, "configurados": server.configured_groups,
                             "aviso": server.group_issue, "modo": server.mode,
                             "destinos": list(server.group_names)})
    elif path == "/painel/whitelist":
        handler.answer(200, {"contatos": queue.contacts()})
    elif path == "/painel/fila":
        settings, counts, rows = queue.dashboard()
        offers = []
        for row in rows:
            item = row["dados"] or {}
            sends = [{"grupo": handler.server.group_names.get(target, target),
                      "estado": job["estado"], "erro": job.get("erro")}
                     for target, job in sorted(row.get("envios", {}).items())]
            offers.append({"id": row["id"], "estado": row["estado"], "link": row["link"], "erro": row["erro"],
                           "nome": item.get("nome"), "preco": item.get("por"),
                           "tem_previa": bool(row["dados"]), "envios": sends})
        handler.answer(200, {"modo": handler.server.mode, "envio_automatico": settings["envio_automatico"],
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

    return queue.revise(offer_id, "revisao", transform)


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
    elif handler.path == "/painel/adicionar":
        urls = data.get("links")
        if not isinstance(urls, list) or not 1 <= len(urls) <= 50:
            raise ValueError("Informe de 1 a 50 links por vez.")
        if any(not isinstance(url, str) or len(url) > 4000 for url in urls):
            raise ValueError("Confira os links de afiliado.")
        rows = queue.enqueue(urls)
        queue.invalidate_dashboard()
        handler.answer(200, {"adicionadas": sum(created for _, created in rows),
                             "existentes": sum(not created for _, created in rows)})
    elif handler.path in {"/painel/tentar", "/painel/previa", "/painel/manual"}:
        offer_id = data.get("id")
        if type(offer_id) is not int or not 0 < offer_id < 2**63:
            raise ValueError("Oferta inválida.")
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
