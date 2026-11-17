"""Persistência operacional da fila e dos acessos no Cloud Firestore."""
from functools import lru_cache
import json
import secrets
from threading import Lock
import time

from google.api_core.exceptions import AlreadyExists
from google.cloud.firestore import DELETE_FIELD, Increment
from google.cloud.firestore_v1.base_query import FieldFilter

from firebase_db import database, document_key, transaction
from links import validate_link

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


def active_link(link):
    return database().collection("links_ativos").document(document_key(link))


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


def enqueue(urls, import_id=None):
    for url in urls:
        validate_link(url)
    return transaction(_enqueue, urls, import_id)


def _enqueue(tx, urls, import_id):
    imported = (database().collection("importacoes").document(document_key(*import_id))
                if import_id else None)
    if imported:
        already = imported.get(transaction=tx).to_dict()
        if already:
            return [(already["oferta"], False)]
    meta = settings_ref().get(transaction=tx).to_dict()
    identifier = meta["proximo_id"]
    links = {url: active_link(url).get(transaction=tx).to_dict() for url in dict.fromkeys(urls)}
    rows = []
    for url in urls:
        saved = links[url]
        if saved:
            rows.append((saved["oferta"], False))
            continue
        tx.create(offer_ref(identifier), {"id": identifier, "link": url, "estado": "pendente",
                                         "dados": None, "erro": None})
        tx.create(active_link(url), {"oferta": identifier})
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
    return {"id": data["id"], "link": data["link"], "lease": lease}


def finish_read(identifier, lease, transform):
    def finish(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if not row or row["estado"] != "lendo" or lease != row.get("lease"):
            raise ValueError("A leitura expirou. A fila pode atribuí-la novamente.")
        tx.update(ref, {"lease": DELETE_FIELD, "desde": DELETE_FIELD, **transform(row["link"])})
        changed_settings(tx)

    transaction(finish)


def revise(identifier, source_state, transform):
    def save(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if not row or row["estado"] != source_state:
            return False
        tx.update(ref, transform(row["link"]))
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
def overview(revision):
    counts = {state: by_state(state).count().get()[0][0].value for state in STATES}
    return counts, recent(100)


_overview_lock = Lock()
_cached_at = 0
_cached_snapshot = None


def dashboard():
    global _cached_at, _cached_snapshot
    with _overview_lock:
        if _cached_snapshot is None or time.monotonic() - _cached_at >= 15:
            meta = config()
            counts, rows = overview(meta["revisao"])
            _cached_snapshot = meta, counts, rows
            _cached_at = time.monotonic()
        return _cached_snapshot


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


def next_to_publish():
    meta = config()
    if not meta["envio_automatico"]:
        return None
    query = (offers().where(filter=FieldFilter("em_envio", "==", True))
             if meta["restantes"] == 0 else by_state("pronta"))
    rows = query.order_by("__name__").limit(1).get()
    return rows[0].to_dict() if rows else None


def reserve(identifier, group, keys, old):
    encoded = [json.dumps([item, f"{price:.2f}"]) for item, price in sorted(keys)]
    return transaction(_reserve, identifier, group, encoded, bool(keys & old))


def _reserve(tx, identifier, group, encoded, legacy_duplicate):
    meta = settings_ref().get(transaction=tx).to_dict()
    if not meta["envio_automatico"]:
        return "pausada"
    ref = offer_ref(identifier)
    row = ref.get(transaction=tx).to_dict()
    if row["estado"] != "pronta":
        return "encerrada"
    jobs = row.get("envios", {})
    job = jobs.get(group)
    if job:
        return "aguardar" if job.get("ate", 0) > time.time() else "ignorar"
    keys = [duplicate_ref(group, key) for key in encoded]
    duplicate = legacy_duplicate or any(key.get(transaction=tx).exists for key in keys)
    updates = {}
    if not duplicate and not row.get("em_envio"):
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
    for key in keys:
        tx.create(key, {"oferta": identifier})
    return "reservada"


def record_send(identifier, group, message_id=None, error=None):
    def save(tx):
        ref = offer_ref(identifier)
        jobs = ref.get(transaction=tx).to_dict()["envios"]
        jobs[group].update({"estado": "enviada" if message_id else "verificar",
                            "mensagem_id": message_id, "erro": error, "ate": 0})
        tx.update(ref, {"envios": jobs})
        changed_settings(tx)

    transaction(save)


def finish_publish(identifier, groups):
    def finish(tx):
        ref = offer_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if row["estado"] != "pronta":
            return
        jobs = row.get("envios", {})
        if any(group not in jobs or jobs[group].get("ate", 0) > time.time() for group in groups):
            return
        active = active_link(row["link"])
        link = active.get(transaction=tx).to_dict()
        if link and link["oferta"] == identifier:
            tx.delete(active)
        state = "verificar" if any(job["estado"] == "verificar" for job in jobs.values()) else "concluida"
        tx.update(ref, {"estado": state, "em_envio": False})
        changed_settings(tx)

    transaction(finish)
