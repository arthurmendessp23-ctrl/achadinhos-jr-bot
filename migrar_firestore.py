"""Importa bancos SQLite anteriores para um namespace novo do Cloud Firestore."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing, contextmanager
import hashlib
import json
from pathlib import Path
import sqlite3

from firebase_db import STORAGE_ERRORS, client, database, document_key, transaction
from fila_firestore import INITIAL


@contextmanager
def read_sqlite(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        yield db


def read_groups(db):
    settings = dict(db.execute("SELECT chave, valor FROM configuracao"))
    active = {row[0] for row in db.execute("SELECT oferta FROM ofertas_em_envio")}
    jobs = defaultdict(dict)
    for offer, target, state, message_id, error in db.execute("SELECT * FROM jobs_envio"):
        jobs[offer][target] = {"estado": state, "mensagem_id": message_id, "erro": error, "ate": 0}

    maximum = 0
    links = {}
    for row in db.execute("SELECT * FROM fila ORDER BY id"):
        identifier, state = row["id"], row["estado"]
        maximum = max(maximum, identifier)
        data = {"id": identifier, "link": row["link"], "estado": state,
                "dados": json.loads(row["dados"]) if row["dados"] else None, "erro": row["erro"],
                "envios": jobs[identifier], "em_envio": identifier in active and state == "pronta"}
        if state == "lendo":
            data.update(estado="pendente")
        if state in {"pendente", "lendo", "revisao", "pronta"}:
            links.setdefault(row["link"], identifier)
        yield "ofertas", f"{identifier:019d}", data

    for link, identifier in sorted(links.items()):
        yield "links_ativos", document_key(link), {"oferta": identifier}
    for target, key, identifier in db.execute("SELECT * FROM duplicatas ORDER BY destino, chave"):
        yield "duplicatas", document_key(target, key), {"oferta": identifier}
    for origin, remote_id, identifier in db.execute("SELECT * FROM importacoes_remotas ORDER BY origem, id_remoto"):
        yield "importacoes", document_key(origin, remote_id), {"oferta": identifier}
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='acessos_whatsapp'").fetchone():
        for phone, name in db.execute("SELECT telefone, nome FROM acessos_whatsapp ORDER BY telefone"):
            yield "acessos", phone, {"telefone": phone, "nome": name}
    yield "configuracao", "fila", {
        **INITIAL, "envio_automatico": bool(settings.get("envio_automatico", 0)),
        "quantidade": None if settings.get("limite_envio", -1) == -1 else settings["limite_envio"],
        "restantes": None if settings.get("restantes_envio", -1) == -1 else settings["restantes_envio"],
        "proximo_id": maximum + 1,
    }


def read_cloud(db):
    keys = defaultdict(list)
    for target, key, identifier in db.execute("SELECT * FROM chaves ORDER BY destino, chave"):
        keys[identifier].append(key)
        yield "duplicatas_cloud", document_key(target, key), {"envio": str(identifier)}
    for row in db.execute("SELECT * FROM envios ORDER BY id"):
        data = dict(row)
        identifier = data.pop("id")
        yield "envios_cloud", str(identifier), {**data, "chaves": keys[identifier]}
    for key, data in db.execute("SELECT * FROM cache ORDER BY chave"):
        yield "cache", document_key(key), {"valor": json.loads(data)}


def read_posts(db):
    for row in db.execute("SELECT * FROM posts ORDER BY rowid"):
        data = {**dict(row), "estado": "publicada"}
        if data["destino"] == "mural":
            data["mural_em"] = data["criado"]
        identifier = document_key(*(data[key] for key in ("destino", "fonte", "url", "preco")))
        yield "publicacoes", identifier, data


def import_snapshot(documents):
    root = database()
    marker = root.collection("configuracao").document("migracao")
    encoded = json.dumps(documents, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    fingerprint = hashlib.sha256(encoded.encode()).hexdigest()

    def begin(tx):
        progress = marker.get(transaction=tx).to_dict()
        if progress:
            if progress["sha256"] != fingerprint:
                raise ValueError("Este namespace já tem uma migração de outra origem.")
            return progress["estado"] != "concluida"
        if any(collection.limit(1).get(transaction=tx) for collection in
               (root.collection(name) for name in sorted({name for name, _, _ in documents} | {"configuracao"}))):
            raise ValueError("Escolha um FIRESTORE_NAMESPACE novo e importe antes de iniciar o bot.")
        tx.create(marker, {"sha256": fingerprint, "estado": "em_andamento"})
        return True

    if not transaction(begin):
        return False
    for offset in range(0, len(documents), 300):
        chunk = documents[offset:offset + 300]
        refs = {root.collection(collection).document(identifier): data
                for collection, identifier, data in chunk}
        batch = client().batch()
        for snapshot in client().get_all(refs):
            expected = refs[snapshot.reference]
            if snapshot.exists:
                if snapshot.to_dict() != expected:
                    raise ValueError(f"Documento divergente na coleção {snapshot.reference.parent.id}.")
            else:
                batch.create(snapshot.reference, expected)
        batch.commit()
    marker.update({"estado": "concluida"})
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grupos", type=Path, help="caminho de fila_grupos.sqlite3")
    parser.add_argument("--cloud", type=Path, help="caminho de envios.sqlite3")
    parser.add_argument("--mural", type=Path, help="caminho de ofertas.sqlite3")
    parser.add_argument("--aplicar", action="store_true", help="grava no Firestore após validar a origem")
    args = parser.parse_args()
    paths = [(args.grupos, read_groups), (args.cloud, read_cloud), (args.mural, read_posts)]
    if not any(path for path, _ in paths):
        parser.error("Informe ao menos um banco de origem com --grupos, --cloud ou --mural.")
    documents = []
    try:
        for path, reader in paths:
            if path:
                with read_sqlite(path) as db:
                    documents.extend(reader(db))
        for name, quantity in sorted(Counter(name for name, _, _ in documents).items()):
            print(f"{name}: {quantity}")
        if args.aplicar:
            print("Migração concluída." if import_snapshot(documents) else "Esta origem já foi importada.")
        else:
            print("Prévia da migração. Use --aplicar para gravar no Firestore.")
    except (OSError, sqlite3.Error, ValueError, KeyError, *STORAGE_ERRORS) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
