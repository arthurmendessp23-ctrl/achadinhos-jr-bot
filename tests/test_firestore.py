"""Contratos de persistência executados apenas contra o emulador do Firestore."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import os
import time
import unittest
from unittest.mock import patch
from uuid import uuid4

import fila_firestore as queue
import garimpo_painel as scout
import regras_grupos
import relatorio_shopee
from bot import Offer, ShopeeQueryError, shopee_offers
from historico_firestore import cache, finish_cloud, publish_post, recent_posts, reserve_cloud
from migrar_firestore import import_snapshot

LINK = "https://s.shopee.com.br/teste"
GROUPS = ("1@g.us", "2@g.us")
KEYS = {(LINK, Decimal("12.90")), ("123/456", Decimal("12.90"))}


class ReportTest(unittest.TestCase):
    def test_atribui_relatorio_sem_duplicar_pedidos(self):
        group = regras_grupos.group_tag(GROUPS[0])
        data = {"utmContent": f"mendes%2D{group}%2Dnpet", "purchaseTime": 1794950000,
                "orders": [{"orderId": "p1", "orderStatus": "PENDING", "items": [
                    {"actualAmount": "39.80", "itemTotalCommission": "3.98", "displayItemStatus": "PENDING"},
                    {"actualAmount": "40.00", "itemTotalCommission": "4.00", "displayItemStatus": "CANCELLED"},
                ]}]}
        day = regras_grupos.day_at(data["purchaseTime"])
        report = relatorio_shopee.summarize([data, data, {**data, "utmContent": "outra-origem"}],
                                          {group: "Grupo Pet"}, (day,))
        self.assertEqual(report["grupos"], [
            {"nome": "Grupo Pet", "pedidos": 1, "vendas": "39.80", "comissao": "3.98"}])
        self.assertEqual(report["nichos"][0]["nome"], "Pet")
        self.assertEqual(report["diario"][0]["pedidos"], 1)
        self.assertEqual(report["situacoes"][0]["nome"], "Pendentes")
        self.assertEqual(report["totais"]["comissao"], "3.98")


class DiscoveryTest(unittest.TestCase):
    def test_falha_de_um_termo_nao_descarta_resultados_dos_outros(self):
        offer = Offer("Pote", "https://shopee.com.br/product/1/2", Decimal("39"), Decimal("39"),
                      100, Decimal("4.8"), 10, commission_rate=Decimal("0.15"))
        with patch.object(scout.catalog, "offer_page", side_effect=[
            RuntimeError("erro Shopee"), ([offer], {"termo": "pote", "pagina": 2}),
        ]), patch.object(scout.catalog, "feeds", return_value=[]):
            results, error, details, cursor = scout.search({"buscas": ["falha", "pote"], "minimo": "", "maximo": ""})
        self.assertIsNone(error)
        self.assertEqual([item["nome"] for item in results], ["Pote"])
        self.assertEqual(details["falhas"], 1)
        self.assertEqual([source["pagina"] for source in cursor["fontes"]], [1, 2])

    def test_catalogo_avanca_pagina_e_offset_alem_do_limite_antigo(self):
        filters = {"buscas": [], "nicho": "tudo", "minimo": "", "maximo": ""}
        source = {"termo": None, "pagina": 25}
        next_source = {"termo": None, "pagina": 26}
        feed = {"datafeedId": "id", "referenceId": "br", "totalCount": 10000}
        saved = {"fontes": [source], "feeds": {"br": {"id": "id", "offset": 900}}}
        with patch.object(scout.catalog, "offer_page", return_value=([], next_source)) as paged, \
                patch.object(scout.catalog, "feeds", return_value=[feed]), \
                patch.object(scout.catalog, "feed_page", return_value=({}, 1000)) as page:
            _, error, details, cursor = scout.search(filters, saved)
        self.assertIsNone(error)
        paged.assert_called_once_with(source)
        page.assert_called_once_with(feed, 900, filters)
        self.assertEqual(cursor["fontes"], [next_source])
        self.assertEqual(cursor["feeds"]["br"]["offset"], 1000)
        self.assertFalse(details["catalogo_esgotado"])

    def test_erro_interno_tenta_outra_ordenacao_da_api(self):
        with patch("bot.shopee_query", side_effect=[ShopeeQueryError("10000"),
                  {"data": {"productOfferV2": {"nodes": [], "pageInfo": {"hasNextPage": False}}}}]) as query:
            self.assertEqual(shopee_offers("bebê"), [])
        self.assertIn("sortType: 5", query.call_args.args[0])


@unittest.skipUnless(os.getenv("FIRESTORE_EMULATOR_HOST"), "Execute com o emulador do Firestore.")
class FirestoreTest(unittest.TestCase):
    def setUp(self):
        project = os.environ["FIREBASE_PROJECT_ID"]
        self.assertTrue(project.startswith("demo-"), "Os testes exigem um projeto demo.")
        os.environ["FIRESTORE_NAMESPACE"] = "teste-" + uuid4().hex
        queue.overview.cache_clear()
        queue.invalidate_dashboard()

    def test_garimpo_exige_aprovacao_e_preserva_preco(self):
        queue.setup()
        scout.save_filters({"buscas": "organizador", "minimo": "10", "maximo": "100"})
        link = "https://shopee.com.br/product/123/456"
        product = Offer("Organizador", link, Decimal("45"), Decimal("45"), 2000,
                        Decimal("4.8"), 10, commission_rate=Decimal("0.12"))
        state = scout.ref().get().to_dict()
        suggestions = scout.rank([product], state["filtros"])
        self.assertEqual(suggestions[0]["comissao"], "5.40")
        scout.transaction(scout.finish_scan, state["solicitado"], suggestions, None)
        snapshot = scout.status()["atualizado"]
        self.assertIsNone(queue.take())
        with self.assertRaises(ValueError):
            scout.approve([link], snapshot - 1)
        self.assertEqual(scout.approve([link, link], snapshot), {"adicionadas": 1, "existentes": 0})
        self.assertEqual(queue.take()["preco_aprovado"], "45")
        self.assertEqual(scout.status()["sugestoes"], [])
        scout.transaction(scout.finish_scan, state["solicitado"], suggestions, None)
        self.assertEqual(scout.status()["sugestoes"], [])

    def test_garimpo_aleatorio_sem_buscas_respeita_filtros(self):
        scout.save_filters({"buscas": "", "ordem": "aleatorio", "vendas": "500", "comissao": "5",
                            "nota": "4.5", "limite": "12", "intervalo": "3"})
        filters = scout.status()["filtros"]
        self.assertEqual(filters["buscas"], [])
        self.assertEqual(filters["intervalo"], 3)
        products = [
            Offer("Elegível", "https://shopee.com.br/product/1/1", Decimal("45"), Decimal("45"),
                  1200, Decimal("4.8"), 10, commission_rate=Decimal("0.12")),
            Offer("Vendas insuficientes", "https://shopee.com.br/product/1/2", Decimal("50"), Decimal("50"),
                  20, Decimal("4.9"), 10, commission_rate=Decimal("0.15")),
        ]
        self.assertEqual([item["nome"] for item in scout.rank(products, filters)], ["Elegível"])

    def test_garimpo_usa_buscas_prontas_do_nicho(self):
        scout.save_filters({"nicho": "cozinha", "buscas": "não usar", "ordem": "vendas"})
        filters = scout.status()["filtros"]
        self.assertEqual(filters["buscas"], list(scout.NICHES["cozinha"][1]))
        self.assertEqual(filters["ordem"], "vendas")
        scout.save_filters({"nicho": "tudo", "ordem": "comissao"})
        self.assertEqual(scout.status()["filtros"]["buscas"], [])
        scout.save_filters({"nicho": "aleatorio", "ordem": "equilibrado"})
        self.assertEqual(scout.status()["filtros"]["ordem"], "aleatorio")

    def test_perfil_e_recarga_excluem_todas_as_ofertas_exibidas(self):
        scout.save_filters({"nome": "Grupo de variedades", "nicho": "variedades", "ordem": "comissao"},
                           profile=True)
        self.assertEqual(scout.status()["perfil"], {"nome": "Grupo de variedades"})
        link1 = "https://shopee.com.br/product/1/1"
        link2 = "https://shopee.com.br/product/1/2"
        state = scout.ref().get().to_dict()
        scout.transaction(scout.finish_scan, state["solicitado"], [{"link": link1, "preco": "10"}], None)
        scout.request_scan()
        state = scout.ref().get().to_dict()
        scout.transaction(scout.finish_scan, state["solicitado"],
                          [{"link": link1, "preco": "8"}, {"link": link2, "preco": "11"}], None)
        self.assertEqual([offer["link"] for offer in scout.status()["sugestoes"]], [link2])

    def test_catalogo_guarda_candidatos_que_ainda_nao_apareceram(self):
        scout.save_filters({"nicho": "tudo", "limite": "6"})
        state = scout.ref().get().to_dict()
        products = [{"link": f"https://shopee.com.br/product/1/{i}", "preco": "12"} for i in range(8)]
        scan = {"buffer": [], "fontes": [{"termo": None, "pagina": 26}], "esgotado": False}
        details = {"avancou": True}
        scout.transaction(scout.finish_scan, state["solicitado"], products, None, details, scan)
        state = scout.ref().get().to_dict()
        self.assertEqual(state["sugestoes"], products[:6])
        self.assertEqual(state["catalogo"]["buffer"], products[6:])
        self.assertEqual(state["catalogo"]["fontes"][0]["pagina"], 26)

    def test_filas_manual_e_automatica_tem_controles_independentes(self):
        queue.setup()
        queue.save_limit(2)
        queue.enqueue([LINK])
        queue.offer_ref(1).update({"fila": queue.DELETE_FIELD})
        task = queue.take()
        queue.finish_read(task["id"], task["lease"], lambda _: {"estado": "pronta", "dados": {"link": LINK}})
        scout.save_automatic({"nicho": "pet", "ordem": "comissao", "ativo": True})
        candidate = "https://shopee.com.br/product/123/456"
        settings = queue.automatic_settings_ref().get().to_dict()
        self.assertEqual(scout.transaction(scout.finish_automatic, settings["solicitado"],
                         [{"link": candidate, "preco": "12.90"}], None, {}, None), 1)
        self.assertEqual(scout.transaction(scout.finish_automatic, settings["solicitado"],
                         [{"link": candidate, "preco": "12.90"}], None, {}, None), 0)
        task = queue.take()
        queue.finish_read(task["id"], task["lease"], lambda _: {"estado": "pronta", "dados": {"link": candidate}})
        self.assertEqual(queue.next_to_publish()["fila"], "automatica")
        self.assertEqual(queue.reserve(1, GROUPS[0], KEYS, set()), "pausada")
        self.assertEqual(queue.reserve(task["id"], GROUPS[0], KEYS, set()), "reservada")
        self.assertEqual(queue.config()["restantes"], 2)
        _, _, rows = queue.dashboard()
        self.assertEqual({row.get("fila", "manual") for row in rows}, {"manual", "automatica"})
        scout.save_automatic({"nicho": "pet", "ordem": "comissao", "ativo": False})
        queue.save_auto(True)
        self.assertEqual(queue.next_to_publish().get("fila", "manual"), "manual")
        self.assertEqual(queue.reserve(task["id"], GROUPS[1], KEYS, set()), "pausada")

    def test_grupos_tem_filas_nichos_e_intervalos_isolados(self):
        queue.setup()
        a, b = GROUPS
        regras_grupos.save(a, ["cozinha"], 0, 0, scout.GROUP_NICHES)
        regras_grupos.save(b, ["pet"], 0, 0, scout.GROUP_NICHES)
        self.assertEqual(regras_grupos.default_niche(a), "cozinha")
        queue.enqueue([LINK], group=a)
        queue.enqueue([LINK], niche="pet", group=b)
        for group in (a, b):
            task = queue.take()
            queue.finish_read(task["id"], task["lease"], lambda _: {"estado": "pronta", "dados": {"link": LINK}})
            row = queue.offer_ref(task["id"]).get().to_dict()
            self.assertEqual(row["grupo"], group)
        with self.assertRaises(ValueError):
            queue.request_immediate(1, [b], scope=b)
        with self.assertRaises(ValueError):
            queue.request_immediate(1, [a], scope=a)
        queue.change_offer_niche(1, a, "cozinha")
        regras_grupos.ref(a).set({"proximo_envio": time.time() + 600}, merge=True)
        queue.request_immediate(1, [a], scope=a)
        self.assertEqual(queue.next_immediate(a)["nicho"], "cozinha")
        self.assertIsNone(queue.next_immediate(b))
        self.assertEqual(queue.reserve(1, b, KEYS, set(), immediate=True), "fora_do_nicho")
        self.assertEqual(queue.reserve(1, a, KEYS, set(), immediate=True), "reservada")
        queue.record_send(1, a, message_id="teste", interval=600)
        queue.finish_publish(1, [a])
        queue.save_auto(True)
        self.assertEqual(queue.next_to_publish(group=b)["id"], 2)
        _, visible = queue.group_overview(queue.config()["revisao"], b)
        self.assertEqual([item["id"] for item in visible], [2])
        scout.save_automatic({"nicho": "cozinha", "ativo": True}, a)
        self.assertTrue(scout.automatic_status(a)["ativo"])
        self.assertFalse(scout.automatic_status(b)["ativo"])
        with self.assertRaises(ValueError):
            scout.save_automatic({"nicho": "cozinha", "ativo": True}, b)
        self.assertNotEqual(scout.seen_ref(LINK, a).id, scout.seen_ref(LINK, b).id)

    def test_envio_imediato_respeita_destinos_e_reinicia_intervalo(self):
        queue.setup()
        queue.save_limit(1)
        queue.enqueue([LINK])
        task = queue.take()
        queue.finish_read(task["id"], task["lease"], lambda _: {"estado": "pronta", "dados": {"link": LINK}})
        with self.assertRaises(ValueError):
            queue.request_immediate(task["id"], [])
        queue.request_immediate(task["id"], [GROUPS[0]])
        self.assertIsNone(queue.next_to_publish())
        self.assertEqual(queue.next_immediate()["id"], task["id"])
        self.assertEqual(queue.reserve(task["id"], GROUPS[0], KEYS, set(), immediate=True), "reservada")
        queue.record_send(task["id"], GROUPS[0], message_id="teste", interval=600)
        settings = queue.config()
        self.assertGreater(settings["proximo_envio"] - time.time(), 590)
        self.assertEqual(settings["restantes"], 1)
        self.assertFalse(queue.automatic_available({**settings, "envio_automatico": True}))
        queue.finish_publish(task["id"], [GROUPS[0]])
        self.assertIsNone(queue.next_immediate())

    def test_regras_reserva_e_cursor_por_grupo(self):
        queue.setup()
        queue.save_auto(True)
        regras_grupos.save(GROUPS[0], ["pet"], 1, 10, scout.GROUP_NICHES)
        links = [f"https://shopee.com.br/product/1/{index}" for index in (1, 2, 3)]
        for link, niche in zip(links, ("geral", "pet", "pet")):
            queue.transaction(queue._enqueue, [link], None, {link: "12.90"}, niche)
            task = queue.take()
            queue.finish_read(task["id"], task["lease"], lambda _: {"estado": "pronta", "dados": {"link": link}})
        self.assertEqual(queue.next_to_publish()["id"], 1)
        self.assertEqual(queue.next_to_publish(after=1)["id"], 2)
        self.assertEqual(queue.reserve(1, GROUPS[0], KEYS, set()), "fora_do_nicho")
        self.assertEqual(queue.reserve(2, GROUPS[0], KEYS, set(), "Ofertas Pet"), "reservada")
        self.assertEqual(queue.reserve(3, GROUPS[0], {("3", Decimal("12.90"))}, set()), "limite_grupo")
        group = regras_grupos.ref(GROUPS[0]).get().to_dict()
        self.assertEqual(group["enviadas"], 1)
        self.assertEqual(group["nome"], "Ofertas Pet")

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
