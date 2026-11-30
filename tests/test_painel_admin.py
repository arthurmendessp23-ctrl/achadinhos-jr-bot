"""Verifica as fronteiras HTTP da administração e a conexão em prévia."""
from http.client import HTTPConnection
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import Mock, patch

from fila_grupos import QueueAPI, Server, WhatsAppControl
from painel_admin import Admin
from painel_eventos import Events


class AdminTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.server = Server(("127.0.0.1", 0), QueueAPI)
        self.addCleanup(self.server.server_close)
        self.server.admin = Admin(Path(directory.name))
        self.server.events = Events(Path(directory.name))
        self.addCleanup(self.server.events.close)
        self.server.authorization = b"Bearer extensao-teste"
        self.server.group_issue = None
        self.server.group_names = {}
        self.server.whatsapp = Mock()
        self.server.whatsapp.status.return_value = {"estado": "qr", "qr": ["101"]}
        self.server.whatsapp.arts_key.return_value = "chave-teste"
        thread = Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.shutdown)

    def call(self, path, payload=None, cookie=None, same_origin=True):
        host, port = self.server.server_address
        headers = {"Host": f"{host}:{port}"}
        if payload is not None:
            headers["Content-Type"] = "application/json"
            headers["Origin"] = f"http://{host}:{port}" if same_origin else "http://externo.invalid"
        if cookie:
            headers["Cookie"] = cookie
        connection = HTTPConnection(host, port, timeout=4)
        try:
            connection.request("GET" if payload is None else "POST", path,
                               None if payload is None else json.dumps(payload), headers)
            response = connection.getresponse()
            return response.status, json.loads(response.read()), response.getheader("Set-Cookie")
        finally:
            connection.close()

    def test_protege_qr_logs_e_fila_com_sessao_mestre(self):
        for path in ("/painel/fila", "/painel/whitelist", "/painel/administracao/whatsapp",
                     "/painel/administracao/logs", "/painel/administracao/artes/chave"):
            self.assertEqual(self.call(path)[0], 401)
        action = "/painel/administracao/whatsapp/iniciar"
        self.assertEqual(self.call(action, {})[0], 401)
        self.server.whatsapp.connect.assert_not_called()

        code = self.server.admin.bootstrap.read_text()
        password = "senha de teste aleatória"
        activation = "/painel/sessao/ativar"
        self.assertEqual(self.call(activation, {"codigo": "errado", "senha": password})[0], 401)
        status, _, cookie = self.call(activation, {"codigo": code, "senha": password})
        self.assertEqual(status, 200)
        self.assertIn("HttpOnly", cookie)
        self.assertIn("SameSite=Strict", cookie)
        self.assertFalse(self.server.admin.bootstrap.exists())
        self.assertNotIn(password, self.server.admin.profile.read_text())
        self.assertEqual(self.call(activation, {"codigo": code, "senha": password})[0], 409)

        session = cookie.split(";", 1)[0]
        self.assertEqual(self.call(action, {}, session, same_origin=False)[0], 403)
        self.assertEqual(self.call(action, {}, session)[0], 202)
        self.server.whatsapp.connect.assert_called_once()
        self.assertEqual(self.call("/painel/administracao/whatsapp", cookie=session)[1]["qr"], ["101"])
        self.assertEqual(self.call("/painel/administracao/artes/chave", cookie=session)[1]["chave"], "chave-teste")
        events = self.call("/painel/administracao/logs?nivel=aviso", cookie=session)[1]["eventos"]
        self.assertEqual([event["evento"] for event in events], ["admin_acesso_recusado"])
        self.assertNotIn(code, json.dumps(events))
        self.assertEqual(self.call("/painel/sessao/sair", {}, session)[0], 200)
        self.assertEqual(self.call(action, {}, session)[0], 401)

    def test_iniciar_pelo_painel_pausa_o_envio_antes_do_worker(self):
        control = WhatsAppControl(self.server, "fake", [], 0)
        recording = []
        with patch("fila_grupos.storage.save_auto", side_effect=lambda active: recording.append(active)),                 patch("fila_grupos.storage.invalidate_dashboard"),                 patch.object(control, "run", side_effect=lambda: recording.append("iniciou")):
            control.connect()
            control.thread.join(timeout=3)
        self.assertEqual(recording, [False, "iniciou"])
