"""Fila no Cloud Firestore para o envio a grupos pelo WhatsApp Web."""
import argparse
from decimal import Decimal
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import re
from queue import Empty, Queue
import secrets
import signal
import socket
import subprocess
from threading import Event, Lock, Thread
import time
import webbrowser

import fila_firestore as storage
import garimpo_painel
import regras_grupos
import painel_web
import shopee_afiliados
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


def selected_from(saved):
    groups = saved.get("destinos", saved)
    paused = set(saved.get("pausados", []))
    return next((group for group in groups if group not in paused), None)


def saved_group():
    path = STATE / "destinos-wa.json"
    return selected_from(json.loads(path.read_text(encoding="utf-8"))) if path.is_file() else None


def save_remote(origin, remote_id, link, group=None):
    group = group or saved_group()
    if not group:
        raise ValueError("Selecione um grupo ativo antes de importar ofertas.")
    return storage.enqueue([link], (origin, remote_id), niche=regras_grupos.default_niche(group), group=group)[0][0]


def read_queue_backend(stop, events):
    while not stop.is_set():
        try:
            task = storage.take()
            if not task:
                stop.wait(5)
                continue
            try:
                item = shopee_afiliados.product(task["link"])
                result = {"estado": "pronta", "dados": item, "erro": None}
                approved = task.get("preco_aprovado")
                if approved and Decimal(item["por"]) > Decimal(approved):
                    result.update(estado="revisao", erro="O preço subiu desde a aprovação do garimpo.")
            except (RuntimeError, ValueError, KeyError, TypeError, OSError, ArithmeticError):
                result = {"estado": "revisao", "erro": "A API da Shopee não confirmou a oferta. Confira o link."}
            storage.finish_read(task["id"], task["lease"], lambda _: result)
            storage.invalidate_dashboard()
            events.add("fila", "info" if result["estado"] == "pronta" else "aviso", "shopee_leitura",
                       f"Leitura Shopee da oferta {task['id']}: {result['estado']}.")
        except (ValueError, *STORAGE_ERRORS):
            stop.wait(5)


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
                task = None if shopee_afiliados.configured() else storage.take()
                if task:
                    self.server.events.add("fila", "info", "leitura_iniciada", f"Oferta {task['id']} em leitura.")
                self.answer(200, {"tarefa": task})
            elif self.path in {"/resultado", "/whatsapp/acesso", "/whatsapp/modelo", "/whatsapp/shopee"}:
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
                    elif self.path == "/whatsapp/shopee":
                        self.shopee_private(data)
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

    def shopee_private(self, data):
        kind = data["tipo"]
        if kind not in {"story", "modelo"}:
            raise ValueError("Tipo de oferta inválido.")
        if not shopee_afiliados.configured():
            self.answer(503, {"erro": "API da Shopee não configurada."})
            return
        try:
            item = shopee_afiliados.product(data["link"])
            result = {"link": item["link"]}
            if kind == "story":
                result["png"] = shopee_afiliados.render_story(item)
            else:
                result["mensagem"] = prepare(item)[0]
        except Exception as error:
            self.server.events.add("whatsapp", "aviso", "shopee_falhou", type(error).__name__)
            self.answer(503, {"erro": "A Shopee não conseguiu gerar essa oferta."})
        else:
            self.answer(200, result)


def call_results(process, output, server, controller):
    try:
        for line in process.stdout:
            data = json.loads(line)
            if "inventario" in data:
                controller.update_inventory(data["inventario"])
            elif "inviteResult" in data:
                controller.invite_response(data)
            elif "pareamento" in data:
                controller.set_pairing(data)
            elif "evento" in data:
                code = data["evento"]
                if code in {"arte_pronta", "arte_indisponivel", "arte_extensao_ativa", "descricao_extensao_ativa"}:
                    controller.set_arts_status(code)
                    if code == "arte_indisponivel":
                        server.events.add("whatsapp", "erro", code, "O serviço de artes não conseguiu abrir a porta local.")
                    continue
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


def publish(process, output, controller, interval, stopped, events):
    after = previous_group = None
    while not stopped.is_set() and process.poll() is None:
        groups = controller.destinations()
        group = groups[0] if groups else None
        group_id = group["id"] if group else None
        if group_id != previous_group:
            after, previous_group = None, group_id
        row = storage.next_immediate(group_id) if group else None
        immediate = bool(row)
        if row is None and group:
            row = storage.next_to_publish(after, group_id)
        if row is None:
            after = None
            controller.publish_wake.wait(12)
            controller.publish_wake.clear()
            continue
        offer_id, item = row["id"], row["dados"]
        if not immediate:
            after = offer_id
        job = row.get("envios", {}).get(group_id)
        if job:
            storage.finish_publish(offer_id, [group_id])
            if immediate:
                storage.clear_immediate(offer_id)
            continue
        rule = regras_grupos.ref(group_id).get().to_dict() or {}
        niche = row.get("nicho", "geral")
        if not regras_grupos.matches(rule, niche) or not regras_grupos.can_send(rule, time.time()):
            if immediate:
                storage.clear_immediate(offer_id)
            continue
        try:
            if approved := row.get("preco_aprovado"):
                fresh = shopee_afiliados.from_api(row["link"])
                if Decimal(fresh["por"]) > Decimal(approved):
                    raise ValueError("O preço subiu desde a seleção da oferta.")
                item = {**item, "por": fresh["por"], "a_partir": fresh["a_partir"], "id": fresh["id"]}
            identity = item["id"].split("/") if item.get("id") else None
            body, keys = prepare(item, identity)
            if shopee_afiliados.configured():
                canonical = "https://shopee.com.br/product/" + "/".join(identity) if identity else row["link"]
                link = shopee_afiliados.tracked_link(canonical, regras_grupos.group_tag(group_id), "n" + niche)
                body = body.replace("\n" + item["link"] + "\n", "\n" + link + "\n", 1)
        except (ValueError, RuntimeError, KeyError, TypeError, OSError, ArithmeticError) as error:
            storage.revise(offer_id, "pronta", lambda _: {"estado": "revisao", "erro": str(error)})
            continue
        reservation = None
        try:
            with controller.destination_lock:
                if stopped.is_set():
                    return
                if group_id not in controller.server.group_names:
                    if immediate:
                        storage.clear_immediate(offer_id)
                    continue
                reservation = storage.reserve(offer_id, group_id, keys, legacy_history(group_id),
                                              group["name"], immediate=immediate, niche=niche)
                if reservation == "reservada":
                    controller.write_command({"group": group_id, "body": body})
            if reservation == "reservada":
                message_id = received(output, 75)["id"]
                storage.record_send(offer_id, group_id, message_id=message_id, interval=interval)
                events.add("fila", "info", "oferta_enviada", f"Oferta {offer_id} enviada.")
                after = None
            if reservation in {"reservada", "ignorar"}:
                storage.finish_publish(offer_id, [group_id])
        except (RuntimeError, OSError, KeyError) as error:
            if reservation != "reservada":
                raise
            storage.record_send(offer_id, group_id, error=str(error), interval=interval)
            storage.finish_publish(offer_id, [group_id])
            events.add("fila", "erro", "envio_incerto", f"Envio da oferta {offer_id} precisa de verificação.")
            raise RuntimeError(f"Confira a oferta {offer_id} no grupo “{group['name']}” antes de reenviar. {error}") from None
        finally:
            if immediate:
                storage.clear_immediate(offer_id)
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
        self.publish_wake = Event()
        self.stage = "parado"
        self.qr = None
        self.arts_ready = False
        self.extension_seen = {}

        self.destination_lock = Lock()
        self.command_lock = Lock()
        self.invite_lock = Lock()
        self.invite_waiter = None
        self.destination_file = STATE / "destinos-wa.json"
        saved = (json.loads(self.destination_file.read_text(encoding="utf-8"))
                 if self.destination_file.is_file() else {})
        self.panel_groups = saved.get("destinos", saved) if self.destination_file.is_file() else None
        self.paused_groups = set(saved.get("pausados", []))

    def write_command(self, command):
        with self.command_lock:
            if not self.worker or self.worker.poll() is not None:
                raise RuntimeError("Conecte o WhatsApp para continuar.")
            self.worker.stdin.write(json.dumps(command) + "\n")
            self.worker.stdin.flush()

    def update_inventory(self, groups):
        with self.destination_lock:
            self.server.group_inventory = groups
            if self.panel_groups is not None:
                self.sync_destinations()

    def sync_destinations(self):
        eligible = {group["id"]: group["name"] for group in self.server.group_inventory or []}
        selected = self.group_scope()
        self.server.group_names = {selected: eligible[selected]} if selected in eligible else {}
        if self.stage == "conectado":
            self.server.mode = "enviando" if self.server.group_names else "sem_destinos"
        if self.server.group_names:
            self.server.group_issue = None
        elif self.panel_groups:
            self.server.group_issue = "Selecione um grupo salvo e conectado para enviar ofertas."
        else:
            self.server.group_issue = "Adicione um destino pelo link do grupo."

    def saved_destinations(self):
        with self.destination_lock:
            saved = self.panel_groups if self.panel_groups is not None else self.server.group_names
            selected = self.group_scope()
            return list(saved), [selected] if selected else []

    def group_scope(self):
        groups = self.panel_groups if self.panel_groups is not None else self.server.group_names
        return next((group for group in groups if group not in self.paused_groups), None)

    def save_destinations(self, saved, paused):
        temporary = self.destination_file.with_suffix(".tmp")
        payload = {"destinos": saved, "pausados": sorted(paused)}
        temporary.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        temporary.replace(self.destination_file)
        self.panel_groups = saved
        self.paused_groups = paused
        self.sync_destinations()

    def select_destination(self, group_id, active):
        with self.destination_lock:
            saved = self.panel_groups if self.panel_groups is not None else {
                key: None for key in self.server.group_names}
            if not isinstance(group_id, str) or group_id not in saved or type(active) is not bool:
                raise ValueError("Selecione um grupo salvo.")
            paused = set(saved) - {group_id} if active else self.paused_groups | {group_id}
            self.save_destinations(saved, paused)
            self.publish_wake.set()
            garimpo_painel.SCAN_WAKE.set()
            garimpo_painel.AUTO_WAKE.set()

    def destinations(self):
        with self.destination_lock:
            return [{"id": key, "name": name} for key, name in self.server.group_names.items()]

    def invite_response(self, data):
        with self.invite_lock:
            if self.invite_waiter and self.invite_waiter[0] == data["inviteResult"]:
                self.invite_waiter[1].put(data.get("id"))

    def change_destinations(self, link, remove):
        match = re.fullmatch(r"https://chat\.whatsapp\.com/([A-Za-z0-9_-]{10,64})/?(?:\?[^\s#]*)?",
                             link.strip() if isinstance(link, str) else "")
        if not match:
            raise ValueError("Cole um link de convite válido de chat.whatsapp.com.")
        code = match.group(1)
        canonical = "https://chat.whatsapp.com/" + code
        worker = self.worker
        with self.destination_lock:
            if self.stage != "conectado":
                raise ValueError("Conecte o WhatsApp para editar os destinos.")
            combined = self.panel_groups if self.panel_groups is not None else {
                key: None for key in self.server.group_names}
            group_id = next((key for key, stored in combined.items() if stored == canonical), None)
        if group_id is None:
            request_id, response = secrets.token_hex(12), Queue()
            with self.invite_lock:
                if self.invite_waiter:
                    raise ValueError("Outro link está em análise. Tente novamente.")
                self.invite_waiter = request_id, response
            try:
                self.write_command({"invite": code, "requestId": request_id})
                group_id = response.get(timeout=25)
            except (Empty, OSError, RuntimeError):
                raise ValueError("O WhatsApp não confirmou o link. Tente novamente.") from None
            finally:
                with self.invite_lock:
                    self.invite_waiter = None
            if not isinstance(group_id, str) or not group_id.endswith("@g.us"):
                raise ValueError("O convite expirou ou o grupo não foi encontrado.")
        with self.destination_lock:
            if self.worker is not worker or self.stage != "conectado" or self.stopped.is_set():
                raise ValueError("A conexão do WhatsApp mudou. Tente novamente.")
            currently_joined = {group["id"] for group in self.server.group_inventory or []}
            saved = dict(self.panel_groups) if self.panel_groups is not None else {
                key: None for key in self.server.group_names}
            if remove:
                if group_id not in saved:
                    raise ValueError("Esse grupo já está fora dos destinos.")
                saved.pop(group_id)
            else:
                if group_id not in currently_joined:
                    raise ValueError("Entre no grupo com a conta do bot antes de adicioná-lo aos destinos.")
                saved[group_id] = canonical
            selected = self.group_scope()
            if selected is None and len(saved) == 1:
                selected = next(iter(saved))
            self.save_destinations(saved, set(saved) - {selected})

    def set_arts_status(self, event):
        with self.lock:
            if self.stopped.is_set():
                return
            if event.endswith("_extensao_ativa"):
                kind = "modelo" if event.startswith("descricao") else "story"
                self.extension_seen[kind] = time.monotonic()
            else:
                self.arts_ready = event == "arte_pronta"

    def arts_key(self, description=False):
        with self.lock:
            if not self.arts_ready or self.stopped.is_set():
                return None
            return (STATE / (".descricao-chave" if description else ".arte-chave")).read_text(encoding="ascii").strip()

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
                    "destinos": len(self.server.group_names), "aviso": self.server.group_issue,
                    "artes": {"pronto": self.arts_ready and not self.stopped.is_set(),
                              "chrome": self.arts_ready and not self.stopped.is_set() and
                              time.monotonic() - self.extension_seen.get("story", float("-inf")) <= 105,
                              "descricao": self.arts_ready and not self.stopped.is_set() and
                              time.monotonic() - self.extension_seen.get("modelo", float("-inf")) <= 105}}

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
            env["ACHADINHOS_SHOPEE_ATIVA"] = "1" if shopee_afiliados.configured() else "0"
            env.pop("SHOPEE_APP_SECRET", None)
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
            with self.destination_lock:
                if self.panel_groups is None and groups:
                    saved = {group["id"]: None for group in groups}
                    self.save_destinations(saved, set(saved) - {next(iter(saved))})
                elif self.panel_groups is not None:
                    self.sync_destinations()
            events.add("whatsapp", "info", "conectado", f"Conta conectada com {len(groups)} destino(s).")
            publish(worker, output, self, self.interval, self.stopped, events)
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
                self.arts_ready = False
                self.extension_seen = {}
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
            remote.start(lambda origin, identifier, link: save_remote(
                origin, identifier, link, server.whatsapp.group_scope()), stop)
        if shopee_afiliados.configured():
            Thread(target=read_queue_backend, args=(stop, server.events), daemon=True).start()
            Thread(target=garimpo_painel.run, args=(stop, server.events, server.whatsapp.group_scope), daemon=True).start()
            Thread(target=garimpo_painel.run_automatic, args=(stop, server), daemon=True).start()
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
            group = saved_group()
            if not group:
                raise ValueError("Selecione um grupo ativo no painel antes de adicionar ofertas.")
            for offer_id, created in storage.enqueue(args.links, niche=regras_grupos.default_niche(group), group=group):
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
