"""Fila no Cloud Firestore para o envio a grupos pelo WhatsApp Web."""
import argparse
from decimal import Decimal
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from queue import Empty, Queue
import secrets
import signal
import socket
import subprocess
from threading import Event, Lock, Thread
import time
import webbrowser

import fila_firestore as storage
import painel_web
from painel_admin import Admin
from painel_eventos import Events

from automatico import legacy_history, prepare
from firebase_db import STORAGE_ERRORS
from links import validate_link
from settings import CONFIG, ROOT, STATE

KEY = STATE / ".fila-chave"
ADDRESS = os.getenv("ACHADINHOS_BIND", "127.0.0.1"), 8768


def key():
    KEY.parent.mkdir(parents=True, exist_ok=True)
    try:
        with KEY.open("x", encoding="ascii") as file:
            file.write(secrets.token_urlsafe(32))
    except FileExistsError:
        pass
    value = KEY.read_text(encoding="ascii").strip()
    if not value:
        raise RuntimeError("A chave da extensão está vazia. Reinicie o bot após corrigir .fila-chave.")
    return value


def finish_read(data):
    identifier = data["id"]
    if type(identifier) is not int or not 0 < identifier < 2**63:
        raise ValueError("Oferta inválida.")

    def transform(link):
        if data.get("erro"):
            return {"estado": "revisao", "erro": str(data["erro"])[:400]}
        offer = data["oferta"]
        product = offer["produto"]
        if (not isinstance(product, str) or product.count("/") != 1 or
                not all(part.isdecimal() for part in product.split("/"))):
            raise ValueError("ID do produto inválido.")
        return {"estado": "pronta", "dados": {**offer_from_read(link, offer), "id": product}, "erro": None}

    storage.finish_read(identifier, data["lease"], transform)
    storage.invalidate_dashboard()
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


def save_remote(origin, remote_id, link):
    return storage.enqueue([link], (origin, remote_id))[0][0]


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.allow_reuse_address = False
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class QueueAPI(BaseHTTPRequestHandler):
    def valid_host(self):
        _, port = self.server.server_address
        return self.headers.get("Host") == f"127.0.0.1:{port}"

    def answer(self, status, data, cookie=None):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.valid_host():
            self.answer(403, {"erro": "Use o endereço local do bot."})
            return
        if self.path == "/saude":
            self.answer(200, {"status": "ok", "modo": self.server.mode})
            return
        try:
            painel_web.get(self, storage)
        except (OSError, ValueError, *STORAGE_ERRORS) as error:
            self.server.events.add("painel", "erro", "leitura_falhou", type(error).__name__)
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
                painel_web.post(self, storage)
            elif self.path == "/ler":
                task = storage.take()
                if task:
                    self.server.events.add("fila", "info", "leitura_iniciada", f"Oferta {task['id']} em leitura.")
                self.answer(200, {"tarefa": task})
            elif self.path in {"/resultado", "/whatsapp/acesso", "/whatsapp/modelo"}:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 16384:
                    raise ValueError("Resultado inválido.")
                data = json.loads(self.rfile.read(size))
                if self.path == "/resultado":
                    result = finish_read(data)
                    failed = bool(data.get("erro"))
                    self.server.events.add("fila", "aviso" if failed else "info",
                                           "leitura_revisar" if failed else "leitura_concluida",
                                           f"Oferta {data['id']} encaminhada para " +
                                           ("revisão." if failed else "publicação."))
                    self.answer(200, result)
                else:
                    allowed = storage.authorized(data["telefone"])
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
        except STORAGE_ERRORS as error:
            self.server.events.add("firestore", "erro", "operacao_falhou", type(error).__name__)
            self.answer(503, {"erro": "O Firestore está indisponível. Tente novamente."})

    def log_message(self, *_args):
        pass


def call_results(process, output, server, controller):
    try:
        for line in process.stdout:
            data = json.loads(line)
            if "inventario" in data:
                server.group_inventory = data["inventario"]
            elif "pareamento" in data:
                controller.set_pairing(data)
            elif "evento" in data:
                code = data["evento"]
                if code in {"arte_falhou", "arte_enviada", "privado_falhou", "grupos_falharam"}:
                    level = "info" if code == "arte_enviada" else "erro"
                    message = {"arte_falhou": "Falha ao processar um pedido de arte ou modelo.",
                               "arte_enviada": "Pedido de arte ou modelo entregue.",
                               "privado_falhou": "Falha no atendimento privado do WhatsApp.",
                               "grupos_falharam": "Falha ao atualizar os grupos do WhatsApp."}[code]
                    server.events.add("whatsapp", level, code, message)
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


def publish(process, output, groups, interval, stopped, events):
    while not stopped.is_set() and process.poll() is None:
        row = storage.next_to_publish() if groups else None
        if row is None:
            stopped.wait(8)
            continue
        offer_id, item = row["id"], row["dados"]
        try:
            identity = item["id"].split("/") if item.get("id") else None
            body, keys = prepare(item, identity)
        except (ValueError, RuntimeError, KeyError, TypeError, ArithmeticError) as error:
            storage.revise(offer_id, "pronta", lambda _: {
                "estado": "revisao", "erro": str(error),
            })
            continue
        for group in groups:
            if stopped.is_set():
                return
            group_id = group["id"]
            reservation = storage.reserve(offer_id, group_id, keys, legacy_history(group_id))
            if reservation in {"pausada", "aguardar", "encerrada"}:
                stopped.wait(8)
                break
            if reservation == "ignorar":
                continue
            try:
                process.stdin.write(json.dumps({"group": group_id, "body": body}) + "\n")
                process.stdin.flush()
                message_id = received(output, 75)["id"]
            except (RuntimeError, OSError, KeyError) as error:
                storage.record_send(offer_id, group_id, error=str(error))
                events.add("fila", "erro", "envio_incerto", f"Envio da oferta {offer_id} precisa de verificação.")
                raise RuntimeError(f"Confira a oferta {offer_id} no grupo “{group['name']}” antes de reenviar. {error}") from None
            storage.record_send(offer_id, group_id, message_id=message_id)
            events.add("fila", "info", "oferta_enviada", f"Oferta {offer_id} enviada.")
            stopped.wait(interval)
        else:
            storage.finish_publish(offer_id, [group["id"] for group in groups])
    if not stopped.is_set():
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


class WhatsAppControl:
    def __init__(self, server, secret, names, interval):
        self.server = server
        self.secret = secret
        self.names = names
        self.interval = interval
        self.lock = Lock()
        self.thread = None
        self.worker = None
        self.stopped = Event()
        self.stage = "parado"
        self.qr = None

    def set_pairing(self, data):
        with self.lock:
            if not self.stopped.is_set():
                self.stage = data["pareamento"]
                self.qr = data.get("qr")
                self.server.events.add("whatsapp", "info", "pareamento_" + self.stage,
                                       {"qr": "QR de pareamento disponível.",
                                        "sincronizando": "Conta autenticada. Sincronizando conversas."}[self.stage])

    def status(self):
        with self.lock:
            return {"estado": self.stage, "qr": self.qr,
                    "destinos": len(self.server.group_names), "aviso": self.server.group_issue}

    def connect(self, pause=True):
        with self.lock:
            if self.thread and self.thread.is_alive():
                raise ValueError("O WhatsApp já está ativo ou está encerrando.")
            if pause:
                storage.save_auto(False)
                storage.invalidate_dashboard()
            self.stopped.clear()
            self.stage = "iniciando"
            self.server.mode = "conectando"
            self.thread = Thread(target=self.run, daemon=True)
            self.thread.start()

    def disconnect(self):
        with self.lock:
            self.stopped.set()
            self.qr = None
            if self.thread and self.thread.is_alive():
                if self.worker and self.worker.poll() is None and self.stage in {"iniciando", "qr", "sincronizando"}:
                    self.worker.terminate()
                self.stage = "encerrando"

    def run(self):
        worker = None
        failed = False
        events = self.server.events
        events.add("whatsapp", "info", "conexao_iniciada", "Inicializando o WhatsApp Web.")
        try:
            env = {**os.environ, "ACHADINHOS_FILA_CHAVE": self.secret,
                   "ACHADINHOS_QR_PAINEL": "1", "ACHADINHOS_OCULTAR_CHAVES": "1"}
            worker = subprocess.Popen(
                ["node", str(ROOT / "grupos-web.cjs"), *self.names], cwd=ROOT,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", env=env,
            )
            with self.lock:
                self.worker = worker
                if self.stopped.is_set():
                    worker.terminate()
            output = Queue()
            Thread(target=call_results, args=(worker, output, self.server, self), daemon=True).start()
            ready = received(output, 240)
            groups = ready["groups"]
            with self.lock:
                if self.stopped.is_set():
                    return
                self.qr = None
                self.stage = "conectado"
                self.server.group_names = {group["id"]: group["name"] for group in groups}
                self.server.group_issue = ready.get("groupIssue")
                self.server.mode = "enviando" if groups else "sem_destinos"
            events.add("whatsapp", "info", "conectado", f"Conta conectada com {len(groups)} destino(s).")
            publish(worker, output, groups, self.interval, self.stopped, events)
        except (OSError, RuntimeError, ValueError, KeyError, *STORAGE_ERRORS) as error:
            if not self.stopped.is_set():
                failed = True
                events.add("whatsapp", "erro", "conexao_interrompida",
                           f"Conexão ou publicação interrompida ({type(error).__name__}).")
        finally:
            if worker and worker.poll() is None:
                worker.stdin.close()
                try:
                    worker.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    worker.terminate()
                    try:
                        worker.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        worker.kill()
                        worker.wait()
            with self.lock:
                self.worker = None
                self.qr = None
                self.stage = "erro" if failed else "parado"
                self.server.mode = "previa"
                self.server.group_names = {}
                self.server.group_inventory = None
                self.server.group_issue = None
            if not failed:
                events.add("whatsapp", "info", "conexao_encerrada", "Conexão com o WhatsApp encerrada.")


def run_bot(preview, open_panel, remote, stop):
    secret = key()
    with Server(ADDRESS, QueueAPI) as server:
        server.authorization = ("Bearer " + secret).encode()
        server.admin = Admin()
        server.events = Events()
        server.mode = "previa"
        server.group_names = {}
        server.group_inventory = None
        server.configured_groups = []
        server.group_issue = None
        names, interval = [], 60
        try:
            config_path = os.getenv("ACHADINHOS_GRUPOS", str(CONFIG / "grupos.json"))
            with open(config_path, encoding="utf-8-sig") as config_file:
                config = json.load(config_file)
            candidates = config["grupos"]
            seconds = config.get("intervalo_segundos", 60)
            if (not isinstance(candidates, list) or
                    not all(isinstance(name, str) and name.strip() for name in candidates) or
                    len(set(candidates)) != len(candidates) or type(seconds) is not int or seconds < 0):
                raise ValueError("Confira a lista de grupos e o intervalo em grupos.json.")
            names, interval = candidates, seconds
            server.configured_groups = names
        except (OSError, ValueError, KeyError, AttributeError) as error:
            if not preview:
                raise
            server.group_issue = str(error)
        server.whatsapp = WhatsAppControl(server, secret, names, interval)
        server.events.add("painel", "info", "painel_iniciado", "Painel local iniciado.")
        print(f"Painel: {painel_web.ORIGIN}", flush=True)
        if open_panel:
            webbrowser.open(painel_web.ORIGIN)
        if os.getenv("ACHADINHOS_OCULTAR_CHAVES") != "1":
            print("Chave local para ligar a extensão: " + secret, flush=True)
        if remote:
            remote.start(save_remote, stop)
        if not preview:
            server.whatsapp.connect(pause=False)
        try:
            server.serve_forever()
        finally:
            server.whatsapp.disconnect()
            if server.whatsapp.thread:
                server.whatsapp.thread.join(timeout=15)
            server.events.close()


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
        storage.setup()
        if args.command == "rodar":
            start(not args.enviar, args.painel, args.supabase)
            return
        if args.command == "importar-remotos":
            remote = configured_remote()
            print(f"Supabase: {remote.import_once(save_remote)} registro(s) processado(s).")
            return
        if args.command == "adicionar":
            for offer_id, created in storage.enqueue(args.links):
                print(f"Oferta {offer_id} adicionada." if created else
                      f"Link já está na fila como oferta {offer_id}.")
        elif args.command == "lista":
            for row in storage.recent(50):
                print(f"{row['id']} | {row['estado']} | {row['link']}" + (f" | {row['erro']}" if row["erro"] else ""))
        elif args.command == "previa":
            print(prepare(storage.read_offer(args.id))[0])
        elif args.command == "tentar":
            changed = storage.revise(args.id, "revisao", lambda _: {"estado": "pendente", "erro": None})
            print("Oferta voltou para a fila." if changed else "Esse ID não tem uma leitura em revisão.")
    except KeyboardInterrupt:
        print("\nBot encerrado.")
    except (OSError, ValueError, RuntimeError, KeyError, *STORAGE_ERRORS) as error:
        parser.exit(1, f"{error}\n")


def stop_on_sigterm(_signum, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop_on_sigterm)
    main()
