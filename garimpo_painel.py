"""Configuração, sugestões e aprovação do garimpo de afiliados."""
from decimal import Decimal, InvalidOperation
from math import log1p
from random import shuffle
from threading import Event
import time

import catalogo_shopee as catalog
from firebase_db import STORAGE_ERRORS, client, database, document_key, transaction
import fila_firestore as queue
import regras_grupos

INTERVAL = 6 * 3600
COOLDOWN = 7 * 86400
MAX_AGE = 86400
LIMIT = 48
SCAN_WAKE = Event()
AUTO_WAKE = Event()
AUTO_CAPACITY = 6
ORDERS = {"equilibrado", "vendas", "comissao", "taxa", "aleatorio"}
NICHES = {
    "tudo": ("Tudo", ()),
    "aleatorio": ("Aleatório", ()),
    "variedades": ("Variedades", ("organizador", "utensílios de cozinha", "acessório para celular",
                                   "acessórios para cachorro", "ferramentas manuais")),
    "cozinha": ("Cozinha", ("utensílios de cozinha", "potes herméticos", "acessórios para cozinha")),
    "pet": ("Pet", ("acessórios para cachorro", "acessórios para gato", "brinquedos pet")),
    "casa": ("Casa e organização", ("organizador de casa", "organizador de gavetas", "itens para lavanderia")),
    "beleza": ("Beleza e cuidados", ("acessórios de maquiagem", "cuidados com cabelo", "skin care")),
    "eletronicos": ("Eletrônicos", ("acessórios para celular", "fone bluetooth", "acessórios para computador")),
    "moda": ("Moda e acessórios", ("moda feminina", "moda masculina", "bolsas e acessórios")),
    "ferramentas": ("Ferramentas", ("kit de ferramentas", "ferramentas manuais", "acessórios para furadeira")),
    "bebe": ("Bebê e infantil", ("itens para bebê", "brinquedos educativos", "organização infantil")),
    "esporte": ("Esporte e lazer", ("acessórios fitness", "artigos esportivos", "acampamento")),
    "personalizado": ("Busca personalizada", ()),
}
GROUP_NICHES = {"geral": "Geral e links manuais",
                **{key: name for key, (name, words) in NICHES.items() if words}}


def ref(group=None):
    key = "garimpo_" + regras_grupos.group_tag(group) if group else "garimpo"
    return database().collection("configuracao").document(key)


def seen_ref(link, group=None):
    key = document_key(group, link) if group else document_key(link)
    return database().collection("garimpo_exibidos").document(key)


def status(group=None):
    state = ref(group).get().to_dict() or {}
    return {key: state.get(key, default) for key, default in
            (("filtros", None), ("sugestoes", []), ("atualizado", None),
             ("proxima", None), ("erro", None), ("busca", None), ("perfil", None),
             ("buscando", False))}


def number(data, key, default, minimum, maximum, *, integer=False):
    raw = data.get(key)
    try:
        value = Decimal(str(raw).replace(",", ".")) if raw not in (None, "") else Decimal(default)
        if not value.is_finite() or not minimum <= value <= maximum or (integer and value % 1):
            raise ValueError
    except (InvalidOperation, ValueError):
        raise ValueError(f"Confira o valor do campo {key}.") from None
    return int(value) if integer else str(value)


def parse_filters(data):
    niche = data.get("nicho", "personalizado")
    if not isinstance(niche, str) or niche not in NICHES:
        raise ValueError("Selecione um nicho válido.")
    order = data.get("ordem", "equilibrado")
    if not isinstance(order, str) or order not in ORDERS:
        raise ValueError("Selecione um modo de descoberta válido.")
    if niche == "aleatorio":
        order = "aleatorio"
    words = list(NICHES[niche][1])
    if niche == "personalizado":
        text = data.get("buscas")
        if not isinstance(text, str) or len(text) > 300:
            raise ValueError("Informe até cinco buscas separadas por vírgula.")
        words = list(dict.fromkeys(word.strip().casefold() for word in text.split(",") if word.strip()))
        if len(words) > 5 or (not words and order != "aleatorio"):
            raise ValueError("Informe até cinco buscas ou escolha Tudo para explorar o catálogo.")
    try:
        low, high = (Decimal(str(data[key]).replace(",", ".")) if data.get(key) else None
                     for key in ("minimo", "maximo"))
        if any(value is not None and (not value.is_finite() or not 0 <= value <= 999999)
               for value in (low, high)) or (low is not None and high is not None and low > high):
            raise ValueError
    except (InvalidOperation, ValueError):
        raise ValueError("Informe uma faixa de preço válida.") from None
    hours = number(data, "intervalo", "6", 3, 24, integer=True)
    if hours not in (3, 6, 12, 24):
        raise ValueError("Escolha um intervalo de atualização disponível.")
    return {"nicho": niche, "buscas": words, "minimo": str(low) if low is not None else "",
               "maximo": str(high) if high is not None else "", "ordem": order, "intervalo": hours,
               "nota": number(data, "nota", "4.3", 0, 5),
               "vendas": number(data, "vendas", "1", 1, 1_000_000, integer=True),
               "comissao": number(data, "comissao", "0", 0, 999999),
               "limite": number(data, "limite", "24", 6, LIMIT, integer=True)}


def offer_niche(niche):
    return niche if niche in GROUP_NICHES else "geral"


def check_niche(group, niche, tx=None):
    if group:
        rules = regras_grupos.ref(group).get(transaction=tx).to_dict() or {}
        if not regras_grupos.matches(rules, offer_niche(niche)):
            raise ValueError("Escolha um dos nichos habilitados nas regras do grupo ativo.")


def save_filters(data, *, profile=False, group=None):
    filters = parse_filters(data)
    update = {"filtros": filters, "solicitado": time.time(), "proxima": 0, "catalogo": {},
              "continuacoes": 0, "buscando": True, "sugestoes": [],
              "atualizado": None, "erro": None, "busca": None}
    if profile:
        name = data.get("nome")
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 80:
            raise ValueError("Informe o nome do grupo ou do público, com até 80 caracteres.")
        update["perfil"] = {"nome": name.strip()}
    transaction(update_filters, update, group)
    SCAN_WAKE.set()


def update_filters(tx, update, group=None):
    state = ref(group).get(transaction=tx).to_dict() or {}
    check_niche(group, update["filtros"]["nicho"], tx)
    if not state.get("perfil") and "perfil" in update:
        # Import the history that existed before the first permanent refresh.
        old = set(state.get("ultimas", {})) | {item["link"] for item in state.get("sugestoes", [])}
        for link in old:
            tx.set(seen_ref(link, group), {"link": link})
    tx.set(ref(group), update, merge=True)


def take_variety(available, limit):
    selected, counts = [], {}
    for item in available:
        theme = item.get("tema")
        if counts.get(theme, 0) < max(1, limit // 2):
            selected.append(item["link"])
            counts[theme] = counts.get(theme, 0) + 1
        if len(selected) == limit:
            break
    chosen = set(selected)
    if len(chosen) < limit:
        chosen.update([item["link"] for item in available if item["link"] not in chosen][:limit - len(chosen)])
    return [item for item in available if item["link"] in chosen]


def request_scan(group=None):
    if not status(group)["filtros"]:
        raise ValueError("Salve as buscas primeiro.")
    ref(group).update({"solicitado": time.time(), "proxima": 0, "erro": None,
                  "buscando": True, "continuacoes": 0})
    SCAN_WAKE.set()


def rank(products, filters):
    low = Decimal(filters["minimo"] or "0")
    high = Decimal(filters["maximo"] or "999999")
    low_rating = Decimal(filters.get("nota", "4.3"))
    low_sales = filters.get("vendas", 1)
    low_commission = Decimal(filters.get("comissao", "0"))
    eligible = {}
    for item in products:
        if not all(value.is_finite() for value in (item.price, item.rating, item.commission_rate)):
            continue
        if (not item.name or not low <= item.price <= high or item.price <= 0
                or item.rating < low_rating or item.sales < low_sales or not 0 < item.commission_rate <= 1):
            continue
        estimate = item.price * item.commission_rate
        if estimate < low_commission:
            continue
        score = log1p(item.sales) * log1p(float(estimate))
        eligible[item.url] = (score, item, estimate)
    order = filters.get("ordem", "equilibrado")
    rows = list(eligible.values())
    if order == "aleatorio":
        shuffle(rows)
    else:
        score = {"equilibrado": lambda row: row[0], "vendas": lambda row: row[1].sales,
                 "comissao": lambda row: row[2], "taxa": lambda row: row[1].commission_rate}[order]
        rows.sort(key=lambda row: (-score(row), row[1].url))
    return [
        {"link": item.url, "nome": item.name, "preco": str(item.price), "vendas": item.sales,
         "nota": str(item.rating), "taxa": str(item.commission_rate * 100),
         "comissao": str(estimate.quantize(Decimal("0.01"))), "foto": item.image_url}
        for _, item, estimate in rows
    ]


def finish_scan(tx, request_id, suggestions, error, details=None, scan=None, group=None):
    state = ref(group).get(transaction=tx).to_dict() or {}
    if state.get("solicitado") != request_id:
        return
    now = time.time()
    filters = state["filtros"]
    frequency = filters.get("intervalo", INTERVAL // 3600) * 3600
    fields = {"erro": error, "proxima": now + (600 if error else frequency), "buscando": False}
    if scan is not None:
        fields["catalogo"] = scan
    if details is not None:
        fields["busca"] = details
    if not error:
        recent = {link: approved for link, approved in state.get("ultimas", {}).items()
                  if now - approved < COOLDOWN}
        limit = filters.get("limite", 24)
        candidates = {item["link"]: seen_ref(item["link"], group) for item in suggestions}
        snapshots = client().get_all(list(candidates.values()), transaction=tx) if candidates else ()
        seen = {snap.id for snap in snapshots if snap.exists}
        available = [item for item in suggestions
                     if candidates[item["link"]].id not in seen and item["link"] not in recent]
        shown = take_variety(available, limit) if filters.get("nicho") == "variedades" else available[:limit]
        for item in shown:
            tx.create(candidates[item["link"]], {"link": item["link"], "exibido": now})
        if details is not None:
            fields["busca"] = {**details, "ja_exibidos": len(suggestions) - len(available)}
        if scan is not None:
            selected = {item["link"] for item in shown}
            scan["buffer"] = [item for item in available if item["link"] not in selected]
        if not shown and scan and details["avancou"] and not scan["esgotado"] and state.get("continuacoes", 0) < 3:
            fields.update(buscando=True, proxima=now + 2, continuacoes=state.get("continuacoes", 0) + 1)
        else:
            fields.update(sugestoes=shown, atualizado=now, ultimas=recent, continuacoes=0)
    tx.update(ref(group), fields)
    return fields["buscando"]


def sort_catalog_rows(rows, order):
    if order == "aleatorio":
        shuffle(rows)
        return rows
    scores = {"equilibrado": lambda item: log1p(item["vendas"]) * log1p(float(item["comissao"])),
              "vendas": lambda item: item["vendas"], "comissao": lambda item: Decimal(item["comissao"]),
              "taxa": lambda item: Decimal(item["taxa"])}
    return sorted(rows, key=lambda item: (-scores[order](item), item["link"]))


def search(filters, scan=None, group=None):
    scan = scan or {}
    if scan.get("esgotado") and not scan.get("buffer"):
        scan = {}
    sources = scan.get("fontes", [{"termo": term, "pagina": 1} for term in filters["buscas"] or [None]])
    buffered = {item["link"]: item for item in scan.get("buffer", [])}
    backlog = scan.get("pendentes_feed", {})
    retries = scan.get("tentativas_feed", {})
    cursors = scan.get("feeds", {})
    turn = scan.get("vez_feed", 0)
    calls = failures = pages = scanned = 0
    verified_page = False
    products = {}
    themes = {}
    limit = filters.get("limite", 24)
    feeds = None
    if len(buffered) < limit:
        for index, source in enumerate(sources):
            if not source["pagina"]:
                continue
            calls += 1
            try:
                items, sources[index] = catalog.offer_page(source)
            except RuntimeError:
                failures += 1
                continue
            pages += 1
            scanned += len(items)
            for item in items:
                products.setdefault(item.url, item)
                themes.setdefault(item.url, source["termo"])
        calls += 1
        try:
            feeds = catalog.feeds(int(time.time()) // 600)
        except RuntimeError:
            failures += 1
        if feeds and not backlog:
            ready = []
            for feed in feeds:
                key = str(feed["referenceId"])
                prior = cursors.get(key, {})
                offset = prior.get("offset")
                if offset is None and prior.get("id") == feed["datafeedId"]:
                    continue
                # Preserve progress when Shopee publishes a new version of the same feed.
                offset = offset if offset is not None and offset < int(feed["totalCount"]) else 0
                ready.append((key, feed, offset))
            if ready:
                key, feed, offset = ready[turn % len(ready)]
                calls += 1
                try:
                    refs, next_offset = catalog.feed_page(feed, offset, filters)
                    cursors[key] = {"id": feed["datafeedId"], "offset": next_offset}
                    turn += 1
                    pages += 1
                    scanned += catalog.FEED_LIMIT if next_offset is not None else min(
                        catalog.FEED_LIMIT, max(0, int(feed["totalCount"]) - offset))
                    refs = {link: theme for link, theme in refs.items() if link not in buffered and link not in products}
                    snapshots = client().get_all([seen_ref(link, group) for link in refs]) if refs else ()
                    seen = {snap.id for snap in snapshots if snap.exists}
                    backlog = {link: theme for link, theme in refs.items() if seen_ref(link, group).id not in seen}
                except RuntimeError:
                    failures += 1
                    turn += 1
        if backlog:
            links = sorted(backlog, key=lambda link: (retries.get(link, 0), link))[:catalog.DETAIL_LIMIT]
            calls += 1
            verified, checked = catalog.verify_feed(links)
            verified_page = bool(checked)
            if len(checked) < len(links):
                failures += 1
            for item in verified:
                products.setdefault(item.url, item)
                themes.setdefault(item.url, backlog.get(item.url))
            for link in links:
                tries = retries.get(link, 0) + 1
                if link in checked or tries >= 3:
                    backlog.pop(link, None)
                    retries.pop(link, None)
                else:
                    retries[link] = tries
    for item in rank(products.values(), filters):
        if filters.get("nicho") == "variedades":
            item["tema"] = themes[item["link"]]
        buffered[item["link"]] = item
    exhausted = not backlog and not any(source["pagina"] for source in sources) and feeds is not None and all(
        cursors.get(str(feed["referenceId"])) == {"id": feed["datafeedId"], "offset": None} for feed in feeds)
    advanced = bool(pages or scanned or products or verified_page)
    source_pages = scan.get("paginas", 0) + pages
    source_total = scan.get("avaliados", 0) + scanned
    updated = {"fontes": sources, "buffer": [], "pendentes_feed": backlog, "tentativas_feed": retries, "feeds": cursors,
               "vez_feed": turn, "esgotado": exhausted, "paginas": source_pages, "avaliados": source_total}
    details = {"encontrados": len(products), "falhas": failures, "termos": calls, "avancou": advanced,
               "paginas": source_pages, "avaliados": source_total, "catalogo_esgotado": exhausted,
               "entradas_feed": sum(int(feed["totalCount"]) for feed in feeds) if feeds else scan.get("entradas_feed", 0)}
    updated["entradas_feed"] = details["entradas_feed"]
    error = "Não foi possível avançar no catálogo da Shopee. Tente recarregar em instantes." if failures and not advanced and not buffered else None
    return sort_catalog_rows(list(buffered.values()), filters.get("ordem", "equilibrado")), error, details, updated


def run(stop, events, selected_group=None):
    while not stop.is_set():
        wait = 25
        try:
            group = selected_group() if selected_group else None
            state = (ref(group).get().to_dict() or {}) if group or not selected_group else {}
            filters = state.get("filtros")
            if filters and state.get("perfil") and state.get("proxima", 0) <= time.time():
                try:
                    results, error, details, scan = search(filters, state.get("catalogo"), group)
                    if transaction(finish_scan, state.get("solicitado"), results, error, details, scan, group):
                        wait = 3
                    if details["falhas"]:
                        events.add("garimpo", "aviso", "termos_indisponiveis",
                                   f'{details["falhas"]} de {details["termos"]} buscas falharam na Shopee.')
                except (RuntimeError, ValueError, TypeError, KeyError, ArithmeticError) as error:
                    transaction(finish_scan, state.get("solicitado"), [],
                                "A Shopee não respondeu à busca. Tente novamente.", None, None, group)
                    events.add("garimpo", "aviso", "busca_falhou", type(error).__name__)
        except STORAGE_ERRORS:
            pass
        SCAN_WAKE.wait(wait)
        SCAN_WAKE.clear()


def automatic_status(group=None):
    state = queue.automatic_settings_ref(group).get().to_dict() or {}
    return {"ativo": state.get("ativo", False), "filtros": state.get("filtros"),
            "erro": state.get("erro"), "atualizado": state.get("atualizado"),
            "inseridas": state.get("inseridas", 0), "busca": state.get("busca")}


def save_automatic(data, group=None):
    enabled = data.get("ativo")
    niche = data.get("nicho")
    if type(enabled) is not bool or not isinstance(niche, str) or niche not in NICHES or niche == "personalizado":
        raise ValueError("Escolha um nicho e informe se a fila automática está ativa.")
    filters = parse_filters({**data, "limite": AUTO_CAPACITY})

    def save(tx):
        ref = queue.automatic_settings_ref(group)
        old = ref.get(transaction=tx).to_dict() or {}
        if enabled:
            check_niche(group, filters["nicho"], tx)
        meta = queue.settings_ref().get(transaction=tx).to_dict() if not group else None
        update = {"ativo": enabled, "filtros": filters, "nicho_envio": offer_niche(filters["nicho"]), "solicitado": time.time(),
                  "proxima": 0, "erro": None}
        if filters != old.get("filtros"):
            update.update(catalogo={}, busca=None)
        tx.set(ref, update, merge=True)
        if meta is not None:
            flags = {"garimpo_automatico": enabled}
            if "ultimo_id_fila_legada" not in meta:
                flags["ultimo_id_fila_legada"] = meta["proximo_id"] - 1
            queue.changed_settings(tx, **flags)

    transaction(save)
    queue.invalidate_dashboard()
    AUTO_WAKE.set()


def finish_automatic(tx, request_id, suggestions, error, details, scan, group=None):
    ref = queue.automatic_settings_ref(group)
    state = ref.get(transaction=tx).to_dict() or {}
    if not state.get("ativo") or state["solicitado"] != request_id:
        return 0
    niche = state["filtros"]["nicho"]
    if group:
        rules = regras_grupos.ref(group).get(transaction=tx).to_dict() or {}
        if not regras_grupos.matches(rules, offer_niche(niche)):
            return 0
    capacity = AUTO_CAPACITY - queue.active_automatic(AUTO_CAPACITY, tx, group, offer_niche(niche) if group else None)
    refs = {item["link"]: seen_ref(item["link"], group) for item in suggestions}
    snapshots = client().get_all(list(refs.values()), transaction=tx) if refs else ()
    seen = {snap.id for snap in snapshots if snap.exists}
    available = [item for item in suggestions if refs[item["link"]].id not in seen]
    if capacity and niche == "variedades":
        chosen = take_variety(available, capacity)
    else:
        chosen = available[:capacity]
    prices = {item["link"]: item["preco"] for item in chosen}
    if prices:
        queued = queue._enqueue(tx, list(prices), None, prices, offer_niche(niche), "automatica", group)
        added = sum(created for _, created in queued)
        for link in prices:
            tx.create(refs[link], {"link": link, "exibido": time.time(), "fila": "automatica"})
    else:
        added = 0
    if scan is not None:
        scan["buffer"] = [item for item in available if item["link"] not in prices]
    update = {"proxima": time.time() + (300 if added or error or (scan and scan["esgotado"]) else 40),
              "erro": error, "atualizado": time.time(), "busca": details,
              "inseridas": state.get("inseridas", 0) + added}
    if scan is not None:
        update["catalogo"] = scan
    tx.update(ref, update)
    return added


def run_automatic(stop, server):
    while not stop.is_set():
        try:
            group = next(iter(server.group_names), None)
            state = (queue.automatic_settings_ref(group).get().to_dict() or {}) if group else {}
            if state.get("ativo") and state.get("proxima", 0) <= time.time():
                filters = state["filtros"]
                rule = regras_grupos.ref(group).get().to_dict() or {}
                niche = offer_niche(filters["nicho"])
                if (regras_grupos.matches(rule, niche) and
                        queue.active_automatic(AUTO_CAPACITY, group=group, niche=niche) < AUTO_CAPACITY):
                    try:
                        results, error, details, scan = search(filters, state.get("catalogo"), group)
                    except (RuntimeError, ValueError, TypeError, KeyError, ArithmeticError):
                        results, error, details, scan = [], "A Shopee não respondeu à busca automática.", None, None
                    added = transaction(finish_automatic, state["solicitado"], results, error, details, scan, group)
                    if added:
                        queue.invalidate_dashboard()
                        server.events.add("garimpo", "info", "fila_automatica", f"{added} oferta(s) adicionadas à fila automática.")
        except STORAGE_ERRORS:
            pass
        AUTO_WAKE.wait(30)
        AUTO_WAKE.clear()


def approve(links, snapshot, group=None):
    if (not isinstance(links, list) or not 1 <= len(links) <= LIMIT
            or any(not isinstance(link, str) for link in links)):
        raise ValueError("Selecione as ofertas que deseja aprovar.")
    result = transaction(approve_transaction, list(dict.fromkeys(links)), snapshot, group)
    queue.invalidate_dashboard()
    return result


def approve_transaction(tx, links, snapshot, group=None):
    state = ref(group).get(transaction=tx).to_dict() or {}
    now = time.time()
    if now - (state.get("atualizado") or 0) > MAX_AGE:
        raise ValueError("Atualize as sugestões antes de aprovar.")
    if state["atualizado"] != snapshot:
        raise ValueError("A busca atualizou os preços. Confira as sugestões antes de aprovar.")
    candidates = {item["link"]: item for item in state.get("sugestoes", [])}
    if any(link not in candidates for link in links):
        raise ValueError("Uma das sugestões mudou. Atualize a lista e tente novamente.")
    prices = {link: candidates[link]["preco"] for link in links}
    niche = state.get("filtros", {}).get("nicho")
    check_niche(group, niche, tx)
    results = queue._enqueue(tx, links, None, prices, offer_niche(niche), "manual", group)
    recent = {link: approved for link, approved in state.get("ultimas", {}).items()
              if now - approved < COOLDOWN}
    recent.update(dict.fromkeys(links, now))
    tx.update(ref(group), {"sugestoes": [item for link, item in candidates.items() if link not in prices],
                      "ultimas": recent})
    return {"adicionadas": sum(created for _, created in results), "existentes": sum(not created for _, created in results)}
