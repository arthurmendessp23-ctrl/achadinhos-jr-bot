"""Contratos de persistência executados apenas contra o emulador do Firestore."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import os
import time
import unittest
from uuid import uuid4

import fila_firestore as queue
from historico_firestore import cache, finish_cloud, publish_post, recent_posts, reserve_cloud
from migrar_firestore import import_snapshot

LINK = "https://s.shopee.com.br/teste"
GROUPS = ("1@g.us", "2@g.us")
KEYS = {(LINK, Decimal("12.90")), ("123/456", Decimal("12.90"))}


@unittest.skipUnless(os.getenv("FIRESTORE_EMULATOR_HOST"), "Execute com o emulador do Firestore.")
class FirestoreTest(unittest.TestCase):
    def setUp(self):
        project = os.environ["FIREBASE_PROJECT_ID"]
        self.assertTrue(project.startswith("demo-"), "Os testes exigem um projeto demo.")
        os.environ["FIRESTORE_NAMESPACE"] = "teste-" + uuid4().hex
        queue.overview.cache_clear()
        queue.invalidate_dashboard()

    def test_fila_whitelist_e_reserva_atomicas(self):
        queue.setup()
        self.assertFalse(queue.config()["envio_automatico"])
        with ThreadPoolExecutor(3) as pool:
            results = list(pool.map(lambda _: queue.enqueue([LINK])[0], range(3)))
        self.assertEqual({identifier for identifier, _ in results}, {1})
        self.assertEqual(sum(created for _, created in results), 1)

        reading = queue.take()
        self.assertIsNone(queue.take())
        queue.offer_ref(1).update({"desde": int(time.time()) - queue.LEASE_SECONDS - 1})
        recovered = queue.take()
        with self.assertRaises(ValueError):
            queue.finish_read(1, reading["lease"], lambda _: {})
        queue.finish_read(1, recovered["lease"], lambda _: {"estado": "pronta", "dados": {"link": LINK}})
        self.assertIsNone(queue.take())

        queue.save_contact("5511990001234", "Contato teste")
        self.assertTrue(queue.authorized("5511990001234"))
        self.assertEqual(queue.contacts()[0]["nome"], "Contato teste")
        queue.remove_contact("5511990001234")
        self.assertFalse(queue.authorized("5511990001234"))

        queue.save_limit(1)
        queue.save_auto(True)
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda _: queue.reserve(1, GROUPS[0], KEYS, set()), range(2)))
        self.assertCountEqual(results, ["reservada", "aguardar"])
        queue.finish_publish(1, GROUPS)
        self.assertEqual(queue.next_to_publish()["id"], 1)
        queue.record_send(1, GROUPS[0], message_id="mensagem-teste")
        queue.revise(1, "pronta", lambda _: {"estado": "revisao"})
        self.assertIsNone(queue.next_to_publish())
        queue.revise(1, "revisao", lambda _: {"estado": "pronta"})
        self.assertEqual(queue.next_to_publish()["id"], 1)
        self.assertEqual(queue.reserve(1, GROUPS[1], KEYS, set()), "reservada")
        queue.record_send(1, GROUPS[1], error="envio sem confirmação")
        queue.finish_publish(1, GROUPS)
        self.assertEqual(queue.config()["restantes"], 0)
        self.assertEqual(queue.recent(1)[0]["estado"], "verificar")
        self.assertEqual(queue.enqueue([LINK]), [(2, True)])
        queue.invalidate_dashboard()
        _, counts, rows = queue.dashboard()
        self.assertEqual(counts["verificar"], 1)
        self.assertEqual(len(rows), 2)

    def test_migracao_pode_repetir_sem_sobrescrever(self):
        snapshot = [("acessos", "5511990001234", {"telefone": "5511990001234", "nome": "Importado"})]
        self.assertTrue(import_snapshot(snapshot))
        queue.setup()
        queue.remove_contact("5511990001234")
        self.assertFalse(import_snapshot(snapshot))
        self.assertFalse(queue.authorized("5511990001234"))
        with self.assertRaises(ValueError):
            import_snapshot(snapshot + [("ofertas", "1", {"id": 1})])

    def test_historico_e_cache_protegem_duplicatas(self):
        cache("exemplo", ["123", "456"])
        self.assertEqual(cache("exemplo"), ["123", "456"])
        identifier = reserve_cloud("5511990001234", KEYS, "texto")
        self.assertIsNone(reserve_cloud("5511990001234", KEYS, "texto"))
        finish_cloud(identifier, "rejeitado")
        self.assertIsNotNone(reserve_cloud("5511990001234", KEYS, "texto"))
        self.assertTrue(publish_post("mural", "amostra", LINK, "12.9", "texto", None))
        self.assertFalse(publish_post("mural", "amostra", LINK, "12.9", "texto", None))
        self.assertEqual(recent_posts()[0]["url"], LINK)


if __name__ == "__main__":
    unittest.main()
