"""Cache de leitura e histórico dos modos Cloud API, mural e Telegram."""
import json
import time

from google.api_core.exceptions import AlreadyExists

from firebase_db import database, document_key, transaction


def cache(key, value=None):
    ref = database().collection("cache").document(document_key(key))
    if value is not None:
        ref.set({"valor": value})
        return None
    saved = ref.get().to_dict()
    return saved["valor"] if saved else None


def cloud_records():
    return database().collection("envios_cloud")


def cloud_key(destination, key):
    return database().collection("duplicatas_cloud").document(document_key(destination, key))


def cloud_ref(identifier):
    return cloud_records().document(str(identifier))


def reserve_cloud(destination, keys, message):
    encoded = [json.dumps([identifier, f"{amount:.2f}"]) for identifier, amount in sorted(keys)]
    ref = cloud_records().document()
    return transaction(_reserve_cloud, ref, destination, encoded, message)


def _reserve_cloud(tx, ref, destination, encoded, message):
    keys = [cloud_key(destination, key) for key in encoded]
    if any(key.get(transaction=tx).exists for key in keys):
        return None
    tx.create(ref, {"destino": destination, "estado": "em_verificacao", "texto": message,
                    "criado": int(time.time()), "meta_id": None, "chaves": encoded})
    for key in keys:
        tx.create(key, {"envio": ref.id})
    return ref.id


def finish_cloud(identifier, state, meta_id=None):
    def finish(tx):
        ref = cloud_ref(identifier)
        row = ref.get(transaction=tx).to_dict()
        if row["estado"] != "em_verificacao":
            return
        if state == "rejeitado":
            for key in row["chaves"]:
                tx.delete(cloud_key(row["destino"], key))
        tx.update(ref, {"estado": state, "meta_id": meta_id})

    transaction(finish)


def cloud_history():
    query = cloud_records().order_by("criado", direction="DESCENDING").limit(30)
    return ((row.id, row.to_dict()) for row in query.stream())


def post_ref(destination, source, url, price):
    return database().collection("publicacoes").document(document_key(destination, source, url, price))


def publish_post(destination, source, url, price, message, sender):
    ref = post_ref(destination, source, url, price)
    created = int(time.time())
    data = {"destino": destination, "fonte": source, "url": url, "preco": price,
            "texto": message, "criado": created, "estado": "em_verificacao" if sender else "publicada"}
    if not sender:
        data["mural_em"] = created
    try:
        ref.create(data)
    except AlreadyExists:
        return False
    if sender:
        sender(message)
        ref.update({"estado": "publicada"})
    return True


def recent_posts():
    return [row.to_dict() for row in database().collection("publicacoes")
            .order_by("mural_em", direction="DESCENDING").limit(50).stream()]
