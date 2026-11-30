"""Persistência operacional da fila e dos acessos no Cloud Firestore."""
from functools import lru_cache
from datetime import datetime
import json
import re
import secrets
from threading import Lock
import time
from zoneinfo import ZoneInfo

from google.api_core.exceptions import AlreadyExists
from google.cloud.firestore import DELETE_FIELD, Increment
from google.cloud.firestore_v1.base_query import FieldFilter

from firebase_db import database, document_key, transaction
from links import validate_link
import regras_grupos

LEASE_SECONDS = 90
STATES = ("pendente", "lendo", "pronta", "revisao", "concluida", "verificar")
INITIAL = {"envio_automatico": False, "quantidade": None, "restantes": None,
           "proximo_id": 1, "revisao": 0}


def settings_ref():
    return database().collection("configuracao").document("fila")


def offers():
    return database().collection("ofertas")


def offer_ref(identifier):
    return offers().document(f"{identifier:019d}")


def active_link(link, group=None):
    key = document_key(group, link) if group else document_key(link)
    return database().collection("links_ativos").document(key)


def duplicate_ref(group, key):
    return database().collection("duplicatas").document(document_key(group, key))


def setup():
    state = database().collection("configuracao").document("migracao").get().to_dict()
    if state and state["estado"] != "concluida":
        raise RuntimeError("A migração do SQLite ainda está em andamento neste namespace.")
    ref = settings_ref()
    if ref.get().exists:
        return
    try:
        ref.create(INITIAL)
    except AlreadyExists:
        pass


def config():
    return settings_ref().get().to_dict()


def changed_settings(tx, **fields):
    tx.update(settings_ref(), {"revisao": Increment(1), **fields})


def save_limit(quantity):
    if quantity is not None and (type(quantity) is not int or not 1 <= quantity <= 999_999):
        raise ValueError("Informe uma quantidade inteira de 1 a 999.999 ofertas.")
    settings_ref().update({"quantidade": quantity, "restantes": quantity, "revisao": Increment(1)})
    return {"quantidade": quantity, "restantes": quantity}


def save_auto(enabled):
    settings_ref().update({"envio_automatico": enabled, "revisao": Increment(1)})


def within_schedule(schedule, now=None):
    if schedule is None:
        return True
    current = (now if now is not None else datetime.now(ZoneInfo("America/Sao_Paulo"))).strftime("%H:%M")
    start, end = schedule["inicio"], schedule["fim"]
    if start < end:
        return start <= current < end
    return current >= start or current < end


def save_schedule(start, end):
    schedule = None
    if start != "" or end != "":
        if any(not isinstance(value, str) or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value)
               for value in (start, end)):
            raise ValueError("Informe os dois horários ou deixe ambos em branco.")
        if start == end:
            raise ValueError("Escolha horários diferentes para início e fim.")
        schedule = {"inicio": start, "fim": end}
    settings_ref().update({"horario_envio": schedule, "revisao": Increment(1)})
    invalidate_dashboard()


def enqueue(urls, import_id=None, *, niche="geral", group=None):
    for url in urls:
        validate_link(url)
    return transaction(_enqueue, urls, import_id, None, niche, "manual", group)


def _enqueue(tx, urls, import_id, approved_prices=None, niche="geral", lane="manual", group=None):
    imported = (database().collection("importacoes").document(document_key(*import_id))
                if import_id else None)
    if imported:
        already = imported.get(transaction=tx).to_dict()
        if already:
            return [(already["oferta"], False)]
    meta = settings_ref().get(transaction=tx).to_dict()
    identifier = meta["proximo_id"]
    links = {url: active_link(url, group).get(transaction=tx).to_dict() for url in dict.fromkeys(urls)}
    rows = []
    for url in urls:
        saved = links[url]
        if saved:
            rows.append((saved["oferta"], False))
            continue
        data = {"id": identifier, "link": url, "estado": "pendente", "dados": None, "erro": None, "fila": lane}
        if group:
            data.update(grupo=group, nicho=niche)
        if approved_prices:
            data["preco_aprovado"] = approved_prices[url]
            data["nicho"] = niche
        tx.create(offer_ref(identifier), data)
        tx.create(active_link(url, group), {"oferta": identifier})
        links[url] = {"oferta": identifier}
        rows.append((identifier, True))
        identifier += 1
    if imported:
        tx.create(imported, {"oferta": rows[0][0]})
    if identifier != meta["proximo_id"]:
        changed_settings(tx, proximo_id=identifier)
    return rows


def by_state(state):
    return offers().where(filter=FieldFilter("estado", "==", state))


def automatic_settings_ref(group=None):
    key = "garimpo_automatico_" + regras_grupos.group_tag(group) if group else "garimpo_automatico"
    return database().collection("configuracao").document(key)


def in_group(query, group):
    return query.where(filter=FieldFilter("grupo", "==", group)) if group else query


def active_automatic(limit, tx=None, group=None, niche=None):
    count = 0
    for state in ("pendente", "lendo", "pronta"):
        rows = in_group(by_state(state), group).where(filter=FieldFilter("fila", "==", "automatica"))
        if niche:
            rows = rows.where(filter=FieldFilter("nicho", "==", niche))
        count += len(rows.limit(limit - count).get(transaction=tx))
        if count == limit:
            break
    return count


def take():
    return transaction(_take)


def _take(tx):
    now = int(time.time())
    pending = by_state("pendente").order_by("__name__").limit(1).get(transaction=tx)
    expired = offers().where(filter=FieldFilter("desde", "<", now - LEASE_SECONDS)).limit(1).get(transaction=tx)
    if not pending and not expired:
        return None
    row = min(pending + expired, key=lambda item: item.id)
    data = row.to_dict()
    lease = secrets.token_urlsafe(20)
    tx.update(row.reference, {"estado": "lendo", "desde": now, "lease": lease})
    if data["estado"] != "lendo":
        changed_settings(tx)
    task = {"id": data["id"], "link": data["link"], "lease": lease}
    if data.get("preco_aprovado"):
        task["preco_aprovado"] = data["preco_aprovado"]
    return task


def finish_read(identifier, lease, transform):
    def finish(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if not row or row["estado"] != "lendo" or lease != row.get("lease"):
            raise ValueError("A leitura expirou. A fila pode atribuí-la novamente.")
        tx.update(ref, {"lease": DELETE_FIELD, "desde": DELETE_FIELD, **transform(row["link"])})
        changed_settings(tx)

    transaction(finish)


def revise(identifier, source_state, transform, *, reapprove_price=False):
    def save(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if not row or row["estado"] != source_state:
            return False
        updates = transform(row["link"])
        if updates.get("estado") != "pronta":
            updates["envio_imediato"] = False
        if reapprove_price and row.get("preco_aprovado"):
            previous = row.get("dados") or {}
            data = updates["dados"]
            for key in ("link", "id"):
                if previous.get(key):
                    data[key] = previous[key]
            updates["preco_aprovado"] = data["por"]
        tx.update(ref, updates)
        changed_settings(tx)
        return True

    return transaction(save)


def read_offer(identifier):
    row = offer_ref(identifier).get().to_dict()
    if not row or not row["dados"]:
        raise ValueError("Essa oferta ainda não foi lida.")
    return row["dados"]


def recent(limit):
    return [entry.to_dict() for entry in offers().order_by("id", direction="DESCENDING").limit(limit).stream()]


@lru_cache(maxsize=1)
def overview(revision, legacy_manual=None):
    counts = {state: by_state(state).count().get()[0][0].value for state in STATES}
    if legacy_manual is None:
        return counts, recent(100)
    history = offers().order_by("__name__", direction="DESCENDING")
    manual = [row.to_dict() for row in history.where(filter=FieldFilter("fila", "==", "manual")).limit(100).stream()]
    if len(manual) < 100 and legacy_manual:
        legacy = offers().where(filter=FieldFilter("id", "<=", legacy_manual)).order_by(
            "id", direction="DESCENDING").limit(100)
        known = {item["id"] for item in manual}
        manual.extend(row.to_dict() for row in legacy.stream() if int(row.id) not in known)
    automated = history.where(filter=FieldFilter("fila", "==", "automatica")).limit(100)
    return counts, sorted(manual, key=lambda row: -row["id"])[:100] + [row.to_dict() for row in automated.stream()]


_overview_lock = Lock()
_cached_at = 0
_cached_snapshot = None


def dashboard():
    global _cached_at, _cached_snapshot
    with _overview_lock:
        if _cached_snapshot is None or time.monotonic() - _cached_at >= 15:
            meta = config()
            counts, rows = overview(meta["revisao"], meta.get("ultimo_id_fila_legada"))
            _cached_snapshot = meta, counts, rows
            _cached_at = time.monotonic()
        return _cached_snapshot


@lru_cache(maxsize=16)
def group_overview(revision, group):
    counts = {state: in_group(by_state(state), group).count().get()[0][0].value for state in STATES}
    history = in_group(offers(), group).order_by("__name__", direction="DESCENDING")
    rows = []
    for lane in ("manual", "automatica"):
        rows.extend(row.to_dict() for row in history.where(filter=FieldFilter("fila", "==", lane)).limit(100).stream())
    return counts, rows


def invalidate_dashboard():
    global _cached_at
    with _overview_lock:
        _cached_at = 0


def contacts():
    values = [row.to_dict() for row in database().collection("acessos").stream()]
    return sorted(values, key=lambda row: (row["nome"].casefold(), row["telefone"]))


def contact_ref(phone):
    return database().collection("acessos").document(phone)


def authorized(phone):
    if not isinstance(phone, str) or not phone.isascii() or not phone.isdecimal():
        return False
    return contact_ref(phone).get().exists


def save_contact(phone, name):
    contact_ref(phone).set({"telefone": phone, "nome": name})


def remove_contact(phone):
    contact_ref(phone).delete()


def next_to_publish(after=None, group=None):
    meta = config()
    manual = meta["envio_automatico"]
    if group:
        scope = automatic_settings_ref(group).get().to_dict() or {}
        rule = regras_grupos.ref(group).get().to_dict() or {}
        discovery = scope.get("ativo", False) and regras_grupos.matches(rule, scope.get("nicho_envio", "geral"))
        meta["proximo_envio"] = rule.get("proximo_envio", 0)
    else:
        discovery = meta.get("garimpo_automatico", False)
    if not publication_window(meta) or not (manual or discovery):
        return None
    query = in_group(by_state("pronta"), group)
    query = query.order_by("__name__")
    if discovery and not manual:
        query = query.where(filter=FieldFilter("fila", "==", "automatica"))
    elif manual and not discovery and meta["restantes"] == 0:
        query = query.where(filter=FieldFilter("em_envio", "==", True))
    size = 1
    while True:
        page = query.start_after({"__name__": offer_ref(after)}) if after else query
        rows = page.limit(size).get()
        for snap in rows:
            row = snap.to_dict()
            if row.get("fila") == "automatica":
                if discovery:
                    return row
            elif manual and (meta["restantes"] != 0 or row.get("em_envio")):
                return row
        if len(rows) < size:
            return None
        after = int(rows[-1].id)
        size = 12


def automatic_available(meta):
    return meta["envio_automatico"] and publication_window(meta)


def publication_window(meta):
    return time.time() >= meta.get("proximo_envio", 0) and within_schedule(meta.get("horario_envio"))


def next_immediate(group=None):
    rows = in_group(offers(), group).where(filter=FieldFilter("envio_imediato", "==", True)).order_by("__name__").limit(1).get()
    return rows[0].to_dict() if rows else None


def request_immediate(identifier, groups, *, scope=None):
    def mark(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if not row or row["estado"] != "pronta" or not row.get("dados"):
            raise ValueError("A oferta precisa estar pronta para envio.")
        if scope and row.get("grupo") != scope:
            raise ValueError("Esta oferta pertence a outra fila de grupo. Atualize a página.")
        if row.get("fila") == "automatica":
            raise ValueError("Ative a fila automática para publicar esta oferta.")
        jobs = row.get("envios", {})
        for group in groups:
            if group in jobs:
                continue
            rule = regras_grupos.ref(group).get(transaction=tx).to_dict() or {}
            if scope and not regras_grupos.matches(rule, row.get("nicho", "geral")):
                raise ValueError("O nicho da oferta não está habilitado nas regras deste grupo.")
            if regras_grupos.matches(rule, row.get("nicho", "geral")) and regras_grupos.can_send(rule, time.time()):
                tx.update(ref, {"envio_imediato": True})
                changed_settings(tx)
                return
        raise ValueError("O grupo atingiu o limite ou está no intervalo entre ofertas.")
    transaction(mark)
    invalidate_dashboard()


def change_offer_niche(identifier, group, niche):
    def change(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if (not row or row.get("grupo") != group or row.get("fila") != "manual" or
                row["estado"] != "pronta" or row.get("envios") or row.get("envio_imediato")):
            raise ValueError("O nicho pode ser alterado em uma oferta manual pronta antes do envio.")
        rule = regras_grupos.ref(group).get(transaction=tx).to_dict() or {}
        if not regras_grupos.matches(rule, niche):
            raise ValueError("Escolha um nicho habilitado no grupo ativo.")
        tx.update(ref, {"nicho": niche})
        changed_settings(tx)
    transaction(change)
    invalidate_dashboard()


def clear_immediate(identifier):
    def clear(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if row and row.get("envio_imediato"):
            tx.update(ref, {"envio_imediato": False})
            changed_settings(tx)
    transaction(clear)
    invalidate_dashboard()


def reserve(identifier, group, keys, old, name=None, *, immediate=False, niche=None):
    encoded = [json.dumps([item, f"{price:.2f}"]) for item, price in sorted(keys)]
    return transaction(_reserve, identifier, group, encoded, bool(keys & old), name, immediate, niche)


def _reserve(tx, identifier, group, encoded, legacy_duplicate, name=None, immediate=False, niche=None):
    meta = settings_ref().get(transaction=tx).to_dict()
    ref = offer_ref(identifier)
    row = ref.get(transaction=tx).to_dict()
    if row["estado"] != "pronta":
        return "encerrada"
    scope = row.get("grupo")
    if scope and scope != group:
        return "fora_do_nicho"
    if niche is not None and niche != row.get("nicho", "geral"):
        return "fora_do_nicho"
    discovery = row.get("fila") == "automatica"
    if immediate and not row.get("envio_imediato"):
        return "encerrada"
    jobs = row.get("envios", {})
    job = jobs.get(group)
    if job:
        return "aguardar" if job.get("ate", 0) > time.time() else "ignorar"
    group_ref = regras_grupos.ref(group)
    rule = group_ref.get(transaction=tx).to_dict() or {}
    if not immediate:
        discovery_enabled = meta.get("garimpo_automatico", False)
        if scope:
            meta["proximo_envio"] = rule.get("proximo_envio", 0)
            if discovery:
                automatic = automatic_settings_ref(scope).get(transaction=tx).to_dict() or {}
                discovery_enabled = automatic.get("ativo", False) and regras_grupos.matches(
                    rule, automatic.get("nicho_envio", "geral"))
        if not publication_window(meta) or not (discovery_enabled if discovery else meta["envio_automatico"]):
            return "pausada"
    if not regras_grupos.matches(rule, row.get("nicho", "geral")):
        return "fora_do_nicho"
    now = time.time()
    keys = [duplicate_ref(group, key) for key in encoded]
    duplicate = legacy_duplicate or any(key.get(transaction=tx).exists for key in keys)
    if not duplicate and not regras_grupos.can_send(rule, now):
        return "limite_grupo"
    updates = {}
    if not duplicate and not immediate and not discovery and not row.get("em_envio"):
        if meta["restantes"] == 0:
            return "pausada"
        updates["em_envio"] = True
        if meta["restantes"] is not None:
            meta["restantes"] -= 1
    jobs[group] = {"estado": "duplicada" if duplicate else "verificar", "erro": None,
                   "ate": 0 if duplicate else int(time.time()) + 120}
    tx.update(ref, {"envios": jobs, **updates})
    changed_settings(tx, restantes=meta["restantes"])
    if duplicate:
        return "ignorar"
    tx.set(group_ref, regras_grupos.record(rule, name or group, now), merge=True)
    for key in keys:
        tx.create(key, {"oferta": identifier})
    return "reservada"


def record_send(identifier, group, message_id=None, error=None, interval=0):
    def save(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        jobs = row["envios"]
        jobs[group].update({"estado": "enviada" if message_id else "verificar",
                            "mensagem_id": message_id, "erro": error, "ate": 0})
        tx.update(ref, {"envios": jobs})
        due = time.time() + interval
        if row.get("grupo"):
            tx.set(regras_grupos.ref(group), {"proximo_envio": due}, merge=True)
            changed_settings(tx)
        else:
            changed_settings(tx, proximo_envio=due)

    transaction(save)
    invalidate_dashboard()


def finish_publish(identifier, groups):
    def finish(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if row["estado"] != "pronta":
            return
        jobs = row.get("envios", {})
        if any(group not in jobs or jobs[group].get("ate", 0) > time.time() for group in groups):
            return
        active = active_link(row["link"], row.get("grupo"))
        link = active.get(transaction=tx).to_dict()
        if link and link["oferta"] == identifier:
            tx.delete(active)
        state = "verificar" if any(job["estado"] == "verificar" for job in jobs.values()) else "concluida"
        tx.update(ref, {"estado": state, "em_envio": False, "envio_imediato": False})
        changed_settings(tx)

    transaction(finish)
