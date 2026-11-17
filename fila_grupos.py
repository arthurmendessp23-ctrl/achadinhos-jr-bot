"""Fila SQLite para a extensão da Shopee e envio a grupos pelo WhatsApp Web."""
import argparse
from decimal import Decimal
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import sys
from queue import Empty, Queue
import secrets
import socket
import sqlite3
import subprocess
from threading import Event, Thread
import time
import webbrowser

import painel_web

from automatico import legacy_history, prepare
from bot import connect
from links import validate_link
from settings import ROOT

DB = ROOT / "fila_grupos.sqlite3"
KEY = ROOT / ".fila-chave"
ADDRESS = "127.0.0.1", 8768
LEASE_SECONDS = 90


def setup():
    with connect(DB) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS importacoes_remotas (
                origem TEXT NOT NULL, id_remoto INTEGER NOT NULL, oferta INTEGER NOT NULL,
                PRIMARY KEY (origem, id_remoto)
            );
            CREATE TABLE IF NOT EXISTS configuracao (
                chave TEXT PRIMARY KEY, valor INTEGER NOT NULL
            );
            INSERT OR IGNORE INTO configuracao VALUES ('envio_automatico', 1);
            INSERT OR IGNORE INTO configuracao VALUES ('limite_envio', -1);
            INSERT OR IGNORE INTO configuracao VALUES ('restantes_envio', -1);
            CREATE TABLE IF NOT EXISTS ofertas_em_envio (oferta INTEGER PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS acessos_whatsapp (
                telefone TEXT PRIMARY KEY, nome TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS fila(
                id INTEGER PRIMARY KEY, link TEXT NOT NULL, estado TEXT NOT NULL,
                lease TEXT, desde INTEGER, dados TEXT, erro TEXT
            );
            CREATE TABLE IF NOT EXISTS jobs_envio(
                oferta INTEGER NOT NULL, destino TEXT NOT NULL, estado TEXT NOT NULL,
                mensagem_id TEXT, erro TEXT, PRIMARY KEY(oferta, destino)
            );
            CREATE TABLE IF NOT EXISTS duplicatas(
                destino TEXT NOT NULL, chave TEXT NOT NULL, oferta INTEGER NOT NULL,
                PRIMARY KEY(destino, chave)
            );
        """)


def auto_send_enabled(db):
    return bool(db.execute(
        "SELECT valor FROM configuracao WHERE chave='envio_automatico'"
    ).fetchone()[0])


def send_limit(db):
    values = dict(db.execute(
        "SELECT chave, valor FROM configuracao WHERE chave IN ('limite_envio', 'restantes_envio')"
    ))
    return {"quantidade": None if values["limite_envio"] == -1 else values["limite_envio"],
            "restantes": None if values["restantes_envio"] == -1 else values["restantes_envio"]}


def save_send_limit(db, quantity):
    if quantity is not None and (type(quantity) is not int or not 1 <= quantity <= 999_999):
        raise ValueError("Informe uma quantidade inteira de 1 a 999.999 ofertas.")
    value = -1 if quantity is None else quantity
    db.execute("UPDATE configuracao SET valor=? WHERE chave IN ('limite_envio', 'restantes_envio')", (value,))


def key():
    try:
        with KEY.open("x", encoding="ascii") as file:
            file.write(secrets.token_urlsafe(32))
    except FileExistsError:
        pass
    value = KEY.read_text(encoding="ascii").strip()
    if not value:
        raise RuntimeError("A chave da extensão está vazia. Reinicie o bot após corrigir .fila-chave.")
    return value


def take():
    now = int(time.time())
    with connect(DB) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("""
            SELECT id, link FROM fila WHERE estado='pendente'
            OR (estado='lendo' AND desde<?) ORDER BY id LIMIT 1
        """, (now - LEASE_SECONDS,)).fetchone()
        if not row:
            return None
        lease = secrets.token_urlsafe(20)
        db.execute("UPDATE fila SET estado='lendo', lease=?, desde=? WHERE id=?",
                   (lease, now, row[0]))
        return {"id": row[0], "link": row[1], "lease": lease}


def finish_read(data):
    with connect(DB) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT link FROM fila WHERE id=? AND lease=? AND estado='lendo'",
                         (data["id"], data["lease"])).fetchone()
        if row is None:
            raise ValueError("A leitura expirou. A fila pode atribuí-la novamente.")
        if data.get("erro"):
            db.execute("UPDATE fila SET estado='revisao', erro=?, lease=NULL WHERE id=?",
                       (str(data["erro"])[:400], data["id"]))
        else:
            offer = data["oferta"]
            if not isinstance(offer["produto"], str) or not all(part.isdecimal() for part in offer["produto"].split("/")) or offer["produto"].count("/") != 1:
                raise ValueError("ID do produto inválido.")
            item = {**offer_from_read(row[0], offer), "id": offer["produto"]}
            db.execute("UPDATE fila SET estado='pronta', dados=?, erro=NULL, lease=NULL WHERE id=?",
                       (json.dumps(item, ensure_ascii=False), data["id"]))
    return {"ok": True}


def offer_from_read(link, offer):
    for field in ("atual", "antigo", "semCupom"):
        if type(offer[field]) is not int or not 0 <= offer[field] < 100_000_000:
            raise ValueError("Preço fora do formato esperado.")
    return {
        "link": link, "nome": offer["nome"], "por": str(Decimal(offer["atual"]) / 100),
        "de": str(Decimal(offer["antigo"]) / 100) if offer["antigo"] else None,
        "sem_cupom": str(Decimal(offer["semCupom"]) / 100) if offer["semCupom"] else None,
        "a_partir": offer["faixa"], "condicao": offer["condicao"],
    }


def enqueue(db, urls):
    for url in urls:
        validate_link(url)
    if not db.in_transaction:
        db.execute("BEGIN IMMEDIATE")
    result = []
    for url in urls:
        existing = db.execute(
            "SELECT id FROM fila WHERE link=? AND estado IN ('pendente','lendo','pronta','revisao')",
            (url,),
        ).fetchone()
        if existing:
            result.append((existing[0], False))
        else:
            row = db.execute("INSERT INTO fila(link, estado) VALUES (?, 'pendente')", (url,))
            result.append((row.lastrowid, True))
    return result


def save_remote(origin, remote_id, link):
    with connect(DB) as db:
        db.execute("BEGIN IMMEDIATE")
        previous = db.execute(
            "SELECT oferta FROM importacoes_remotas WHERE origem=? AND id_remoto=?",
            (origin, remote_id),
        ).fetchone()
        if previous:
            return previous[0]
        offer_id = enqueue(db, [link])[0][0]
        db.execute("INSERT INTO importacoes_remotas VALUES (?, ?, ?)", (origin, remote_id, offer_id))
        return offer_id


def get_offer(db, offer_id):
    row = db.execute("SELECT dados FROM fila WHERE id=?", (offer_id,)).fetchone()
    if not row or not row[0]:
        raise ValueError("Essa oferta ainda não foi lida.")
    return json.loads(row[0])


def retry_read(db, offer_id):
    return bool(db.execute(
        "UPDATE fila SET estado='pendente', erro=NULL WHERE id=? AND estado='revisao'",
        (offer_id,),
    ).rowcount)


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.allow_reuse_address = False
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class QueueAPI(BaseHTTPRequestHandler):
    def valid_host(self):
        host, port = self.server.server_address
        return self.headers.get("Host") == f"{host}:{port}"

    def answer(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.valid_host():
            self.answer(403, {"erro": "Use o endereço local do bot."})
            return
        try:
            painel_web.get(self, sys.modules[__name__])
        except (OSError, ValueError, sqlite3.Error):
            self.answer(503, {"erro": "O painel não conseguiu consultar a fila agora."})

    def do_POST(self):
        if not self.valid_host():
            self.answer(403, {"erro": "Use o endereço local do bot."})
            return
        panel = self.path.startswith("/painel/")
        if not panel and not hmac.compare_digest(
                self.headers.get("Authorization", "").encode(), self.server.authorization):
            self.answer(403, {"erro": "Confira a chave local do bot."})
            return
        try:
            if panel:
                painel_web.post(self, sys.modules[__name__])
            elif self.path == "/ler":
                self.answer(200, {"tarefa": take()})
            elif self.path in {"/resultado", "/whatsapp/acesso", "/whatsapp/modelo"}:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 16384:
                    raise ValueError("Resultado inválido.")
                data = json.loads(self.rfile.read(size))
                if self.path == "/resultado":
                    self.answer(200, finish_read(data))
                else:
                    with connect(DB) as db:
                        allowed = db.execute("SELECT 1 FROM acessos_whatsapp WHERE telefone=?",
                                             (data["telefone"],)).fetchone() is not None
                    if self.path == "/whatsapp/acesso":
                        self.answer(200, {"autorizado": allowed})
                    elif not allowed:
                        self.answer(403, {"erro": "Acesso revogado."})
                    else:
                        validate_link(data["link"])
                        item = offer_from_read(data["link"], data["oferta"])
                        self.answer(200, {"mensagem": prepare(item)[0]})
            else:
                self.answer(404, {"erro": "Operação desconhecida."})
        except (KeyError, ValueError, TypeError, AttributeError, ArithmeticError) as error:
            self.answer(400, {"erro": str(error)})
        except sqlite3.Error:
            self.answer(503, {"erro": "O banco está ocupado. Tente novamente."})

    def log_message(self, *_args):
        pass


def call_results(process, output, server):
    try:
        for line in process.stdout:
            data = json.loads(line)
            if "inventario" in data:
                server.group_inventory = data["inventario"]
            else:
                output.put(data)
    finally:
        output.put(None)


def received(output, timeout):
    try:
        data = output.get(timeout=timeout)
    except Empty:
        raise RuntimeError("O WhatsApp Web não respondeu a tempo.") from None
    if data is None or data.get("error"):
        raise RuntimeError((data or {}).get("error", "O WhatsApp Web desconectou."))
    return data


def reserve(offer_id, group, keys, old):
    with connect(DB) as db:
        db.execute("BEGIN IMMEDIATE")
        if not auto_send_enabled(db):
            return None
        if db.execute("SELECT 1 FROM jobs_envio WHERE oferta=? AND destino=?",
                      (offer_id, group)).fetchone():
            return False
        encoded = [json.dumps([identifier, f"{price:.2f}"]) for identifier, price in keys]
        duplicate = bool(keys & old) or any(
            db.execute("SELECT 1 FROM duplicatas WHERE destino=? AND chave=?", (group, entry)).fetchone()
            for entry in encoded)
        if not duplicate and not db.execute(
                "SELECT 1 FROM ofertas_em_envio WHERE oferta=?", (offer_id,)
        ).fetchone():
            remaining = send_limit(db)["restantes"]
            if remaining == 0:
                return None
            if remaining is not None:
                db.execute("UPDATE configuracao SET valor=valor-1 WHERE chave='restantes_envio'")
            db.execute("INSERT INTO ofertas_em_envio VALUES (?)", (offer_id,))
        db.execute("INSERT INTO jobs_envio VALUES (?, ?, ?, NULL, NULL)",
                   (offer_id, group, "duplicada" if duplicate else "verificar"))
        if duplicate:
            return False
        db.executemany("INSERT INTO duplicatas VALUES (?, ?, ?)",
                       [(group, entry, offer_id) for entry in encoded])
        return True


def publish(process, output, groups, interval):
    while process.poll() is None:
        with connect(DB) as db:
            row = None
            if groups and auto_send_enabled(db):
                remaining = send_limit(db)["restantes"]
                row = db.execute("""
                    SELECT id, dados FROM fila WHERE estado='pronta' AND
                    (? IS NOT 0 OR id IN (SELECT oferta FROM ofertas_em_envio))
                    ORDER BY id LIMIT 1
                """, (remaining,)).fetchone()
        if row is None:
            time.sleep(2)
            continue
        offer_id, raw = row
        item = json.loads(raw)
        try:
            identity = item["id"].split("/") if item.get("id") else None
            body, keys = prepare(item, identity)
        except (ValueError, RuntimeError, KeyError, TypeError, ArithmeticError) as error:
            with connect(DB) as db:
                db.execute("UPDATE fila SET estado='revisao', erro=? WHERE id=?", (str(error), offer_id))
            continue
        for group in groups:
            group_id = group["id"]
            reservation = reserve(offer_id, group_id, keys, legacy_history(group_id))
            if reservation is None:
                time.sleep(2)
                break
            if not reservation:
                continue
            try:
                process.stdin.write(json.dumps({"group": group_id, "body": body}) + "\n")
                process.stdin.flush()
                message_id = received(output, 75)["id"]
            except (RuntimeError, OSError, KeyError) as error:
                with connect(DB) as db:
                    db.execute("UPDATE jobs_envio SET erro=? WHERE oferta=? AND destino=?",
                               (str(error), offer_id, group_id))
                raise RuntimeError(f"Confira a oferta {offer_id} no grupo “{group['name']}” antes de reenviar. {error}") from None
            with connect(DB) as db:
                db.execute("UPDATE jobs_envio SET estado='enviada', mensagem_id=? WHERE oferta=? AND destino=?",
                           (message_id, offer_id, group_id))
            print(f"Oferta {offer_id} enviada para {group['name']}.", flush=True)
            time.sleep(interval)
        else:
            with connect(DB) as db:
                uncertain = db.execute("SELECT 1 FROM jobs_envio WHERE oferta=? AND estado='verificar'", (offer_id,)).fetchone()
                db.execute("UPDATE fila SET estado=? WHERE id=?",
                           ("verificar" if uncertain else "concluida", offer_id))
                db.execute("DELETE FROM ofertas_em_envio WHERE oferta=?", (offer_id,))
    raise RuntimeError("O WhatsApp Web desconectou.")


def configured_remote():
    try:
        from supabase_fila import RemoteQueue
    except ModuleNotFoundError as error:
        if error.name != "supabase_fila":
            raise
        raise ValueError("Para importar do Supabase, copie supabase_fila.py para a pasta do bot.") from None
    remote = RemoteQueue.from_env()
    if remote is None:
        raise ValueError("Configure SUPABASE_URL e SUPABASE_SECRET_KEY no .env para importar links remotos.")
    return remote


def start(preview, open_panel=False, use_supabase=False):
    remote = configured_remote() if use_supabase else None
    stop = Event()
    try:
        run_bot(preview, open_panel, remote, stop)
    finally:
        stop.set()


def run_bot(preview, open_panel, remote, stop):
    secret = key()
    with Server(ADDRESS, QueueAPI) as server:
        server.authorization = ("Bearer " + secret).encode()
        server.mode = "previa" if preview else "conectando"
        server.group_names = {}
        server.group_inventory = None
        server.configured_groups = []
        server.group_issue = None
        try:
            config = json.loads((ROOT / "grupos.json").read_text(encoding="utf-8-sig"))
            names = config["grupos"]
            interval = config.get("intervalo_segundos", 60)
            if (not isinstance(names, list) or
                    not all(isinstance(name, str) and name.strip() for name in names)
                    or len(set(names)) != len(names) or type(interval) is not int or interval < 0):
                raise ValueError("Confira a lista de grupos e o intervalo em grupos.json.")
            server.configured_groups = names
        except (OSError, ValueError, KeyError, AttributeError) as error:
            if not preview:
                raise
            server.group_issue = str(error)
        print(f"Painel: {painel_web.ORIGIN}", flush=True)
        if open_panel:
            webbrowser.open(painel_web.ORIGIN)
        print("Chave local para ligar a extensão: " + secret, flush=True)
        if remote:
            remote.start(save_remote, stop)
            print("Importação do Supabase ativa.", flush=True)
        if preview:
            print("Modo prévia. Nenhuma mensagem será enviada.", flush=True)
            server.serve_forever()
            return
        worker = subprocess.Popen(
            ["node", str(ROOT / "grupos-web.cjs"), *names], cwd=ROOT,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8",
            env={**os.environ, "ACHADINHOS_FILA_CHAVE": secret},
        )
        output = Queue()
        Thread(target=call_results, args=(worker, output, server), daemon=True).start()
        http_thread = Thread(target=server.serve_forever, daemon=True)
        http_thread.start()
        try:
            try:
                ready = received(output, 240)
                groups = ready["groups"]
            except RuntimeError as error:
                if str(error) != "O WhatsApp Web não respondeu a tempo.":
                    raise
                raise RuntimeError(
                    "O WhatsApp Web passou 4 minutos sem confirmar os grupos. "
                    "No PowerShell, defina $env:ACHADINHOS_WHATSAPP_VISIVEL = '1' "
                    "e rode o bot novamente para ver em qual tela ele parou."
                ) from None
            server.group_names = {group["id"]: group["name"] for group in groups}
            server.group_issue = ready.get("groupIssue")
            server.mode = "enviando" if groups else "sem_destinos"
            status = "Fila ativa para: " + ", ".join(names) if groups else server.group_issue
            print(f"WhatsApp Web conectado. {status}", flush=True)
            publish(worker, output, groups, interval)
        finally:
            if worker.poll() is None:
                worker.stdin.close()
                try:
                    worker.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    worker.kill()
                    worker.wait()
            server.shutdown()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("adicionar")
    add.add_argument("links", nargs="+")
    sub.add_parser("lista")
    sub.add_parser("importar-remotos")
    sub.add_parser("previa").add_argument("id", type=int)
    sub.add_parser("tentar").add_argument("id", type=int)
    run = sub.add_parser("rodar")
    run.add_argument("--enviar", action="store_true")
    run.add_argument("--supabase", action="store_true", help="ativa a importação remota do Supabase")
    run.add_argument("--painel", action="store_true", help="abre o painel no navegador")
    args = parser.parse_args()
    try:
        setup()
        if args.command == "rodar":
            start(not args.enviar, args.painel, args.supabase)
            return
        if args.command == "importar-remotos":
            remote = configured_remote()
            print(f"Supabase: {remote.import_once(save_remote)} registro(s) processado(s).")
            return
        with connect(DB) as db:
            if args.command == "adicionar":
                for offer_id, created in enqueue(db, args.links):
                    print(f"Oferta {offer_id} adicionada." if created else
                          f"Link já está na fila como oferta {offer_id}.")
            elif args.command == "lista":
                for identifier, status, url, error in db.execute("SELECT id, estado, link, erro FROM fila ORDER BY id DESC LIMIT 50"):
                    print(f"{identifier} | {status} | {url}" + (f" | {error}" if error else ""))
            elif args.command == "previa":
                print(prepare(get_offer(db, args.id))[0])
            elif args.command == "tentar":
                changed = retry_read(db, args.id)
                print("Oferta voltou para a fila." if changed else "Esse ID não tem uma leitura em revisão.")
    except KeyboardInterrupt:
        print("\nBot encerrado.")
    except (OSError, ValueError, RuntimeError, KeyError, sqlite3.Error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
