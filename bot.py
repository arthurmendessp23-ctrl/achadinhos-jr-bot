"""Bot de ofertas da Joyce. Python 3.10+, sem dependências externas."""

import argparse
import hashlib
import html
import json
import logging
import os
import re
import sqlite3
import time
from contextlib import closing, contextmanager
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from settings import ROOT, load_env

load_env()

SHOPEE_APP_ID = os.getenv("SHOPEE_APP_ID", "")
SHOPEE_APP_SECRET = os.getenv("SHOPEE_APP_SECRET", "")

SHOPEE_API = "https://open-api.affiliate.shopee.com.br/graphql"
QUERY = """
query Ofertas($keyword: String, $page: Int) {
  productOfferV2(keyword: $keyword, sortType: 2, page: $page, limit: 20) {
    nodes {
      productName productLink shopId itemId priceMin priceMax
      sales ratingStar priceDiscountRate offerLink commissionRate imageUrl
    }
    pageInfo { hasNextPage }
  }
}
"""

# Links públicos de produtos. Os números são uma amostra histórica das vitrines.
# Uma contagem ausente fica de fora da nota de popularidade.
AMOSTRA = [
    ("Descascador elétrico de frutas", 21898277219, "41.38", 50000, "4.8", 77),
    ("Escova elétrica de limpeza 12 em 1", 20599839417, "71.36", 60000, "4.8", 58),
    ("Organizador giratório de maquiagem", 56705202996, "28.99", 0, "4.8", 71),
    ("Pipoqueira elétrica sem óleo", 22594469549, "69.53", 0, "4.9", 42),
    ("Varal dobrável de três andares", 19099664173, "68.40", 0, "4.8", 53),
]


@dataclass(frozen=True)
class Offer:
    name: str
    url: str
    price: Decimal
    max_price: Decimal
    sales: int
    rating: Decimal
    discount: int
    affiliate_link: str = ""
    commission_rate: Decimal = Decimal(0)
    image_url: str = ""

    @property
    def rank(self):
        return self.sales, self.discount, self.rating, -self.price

    def message(self, demo):
        status = "TESTE • dados de vitrine arquivados" if demo else "ACHADINHOS JR"
        prefix = "A partir de " if self.max_price > self.price else ""
        price = f"{self.price:.2f}".replace(".", ",")
        discount = f" • {self.discount}% de desconto informado" if self.discount else ""
        lower_bound = " ou mais" if demo else ""
        sales = (
            f"Vendas exibidas: {self.sales}{lower_bound}"
            if self.sales else "Vendas: quantidade indisponível"
        )
        return (
            f"{status}\n\n{self.name}\n{prefix}R$ {price}{discount}\n"
            f"{sales} • Nota {self.rating}/5\n\n"
            f"{self.url}\nConfira o preço e o estoque na Shopee."
        )


def post(url, body, service, headers=None):
    request = Request(
        url, body, {"Content-Type": "application/json", **(headers or {})}
    )
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"{service}: HTTP {error.code}. Confira os acessos.") from None
    except (URLError, TimeoutError, ValueError):
        raise RuntimeError(f"{service}: sem resposta válida.") from None


def shopee_query(query, variables=None):
    app_id = SHOPEE_APP_ID.strip()
    secret = SHOPEE_APP_SECRET.strip()
    if not app_id or not secret:
        raise RuntimeError("Configure SHOPEE_APP_ID e SHOPEE_APP_SECRET para consultar a Shopee.")
    body = json.dumps(
        {"query": query, "variables": variables or {}},
        ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    timestamp = str(int(time.time()))
    signature = hashlib.sha256(
        f"{app_id}{timestamp}".encode() + body + secret.encode()
    ).hexdigest()
    headers = {
        "Authorization": f"SHA256 Credential={app_id}, Timestamp={timestamp}, Signature={signature}"
    }
    payload = post(SHOPEE_API, body, "Shopee", headers)
    if payload.get("errors"):
        code = payload["errors"][0].get("extensions", {}).get("code", "")
        hint = f" Código {code}." if str(code).isdigit() else ""
        raise RuntimeError(f"Shopee rejeitou a consulta.{hint} Confira a Open API.")
    return payload


def shopee_offers(keyword):
    offers = []
    for page in (1, 2):
        payload = shopee_query(QUERY, {"keyword": keyword, "page": page})
        result = (payload.get("data") or {}).get("productOfferV2")
        if not result:
            raise RuntimeError("A Shopee não retornou a lista de produtos.")
        for node in result["nodes"]:
            try:
                url = urlsplit(node["productLink"])
                product_path = re.fullmatch(
                    r"/(?:product/[0-9]+/[0-9]+|[^/]+-i\.[0-9]+\.[0-9]+)/?", url.path
                )
                if url.scheme != "https" or url.netloc not in {
                    "shopee.com.br", "www.shopee.com.br", "m.shopee.com.br"
                } or not product_path:
                    continue
                offers.append(Offer(
                    " ".join(node["productName"].split())[:500],
                    f"https://shopee.com.br/product/{int(node['shopId'])}/{int(node['itemId'])}",
                    Decimal(node["priceMin"]), Decimal(node.get("priceMax") or node["priceMin"]),
                    int(node.get("sales") or 0), Decimal(node.get("ratingStar") or 0),
                    int(node.get("priceDiscountRate") or 0),
                    node.get("offerLink") or "", Decimal(node.get("commissionRate") or 0),
                    node.get("imageUrl") or "",
                ))
            except (KeyError, InvalidOperation, TypeError, ValueError):
                logging.warning("A Shopee retornou um item incompleto. Item ignorado.")
        if not result.get("pageInfo", {}).get("hasNextPage"):
            break
    return offers


def demo_offers():
    return [
        Offer(name, f"https://shopee.com.br/product/1243683750/{item}",
              Decimal(price), Decimal(price), sales, Decimal(rating), discount)
        for name, item, price, sales, rating, discount in AMOSTRA
    ]


def send_telegram(message, token, chat_id):
    body = json.dumps({"chat_id": chat_id, "text": message}, ensure_ascii=False)
    result = post(f"https://api.telegram.org/bot{token}/sendMessage",
                  body.encode(), "Telegram")
    if result.get("ok") is not True:
        raise RuntimeError("O Telegram recusou a postagem.")


@contextmanager
def connect(path):
    with closing(sqlite3.connect(path)) as db, db:
        yield db


def publish(args, path, destination, sender):
    offers = shopee_offers(args.busca) if args.shopee else demo_offers()
    ordered = sorted(
        (offer for offer in offers
         if offer.name and offer.price.is_finite() and offer.price > 0
         and offer.max_price.is_finite() and offer.rating.is_finite()
         and offer.rating >= args.nota and offer.discount >= args.desconto
         and (args.preco is None or offer.price <= args.preco)),
        key=lambda offer: offer.rank, reverse=True
    )
    if args.previa:
        if not ordered:
            print("Nenhuma oferta passou pelos filtros.")
        for offer in ordered[:args.limite]:
            print(offer.message(demo=not args.shopee), end="\n\n")
        return
    source = "shopee" if args.shopee else "amostra"
    count = 0
    for offer in ordered:
        if count >= args.limite:
            break
        with connect(path) as db:
            # Evita que dois processos publiquem a mesma oferta ao mesmo tempo.
            db.execute("BEGIN IMMEDIATE")
            key = (destination, source, offer.url, str(offer.price.normalize()))
            if db.execute("SELECT 1 FROM posts WHERE destino=? AND fonte=? AND url=? "
                          "AND preco=?", key).fetchone():
                continue
            message = offer.message(demo=not args.shopee)
            if sender:
                sender(message)
            db.execute("INSERT INTO posts VALUES (?, ?, ?, ?, ?, ?)",
                       (*key, message, int(time.time())))
        count += 1
    if sender:
        logging.info("%d oferta(s) aceita(s) pela API nesta rodada.", count)
    else:
        logging.info("%d oferta(s) publicada(s) no mural nesta rodada.", count)


class Feed(BaseHTTPRequestHandler):
    def __init__(self, *args, path, **kwargs):
        self.path_db = path
        super().__init__(*args, **kwargs)

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        with connect(self.path_db) as db:
            rows = db.execute(
                "SELECT texto, url, criado FROM posts WHERE destino='mural' "
                "ORDER BY criado DESC, rowid ASC LIMIT 50"
            ).fetchall()
        cards = []
        for message, url, created in rows:
            timestamp = time.strftime("%d/%m/%Y %H:%M", time.localtime(created))
            details = message.replace(url + "\n", "", 1)
            cards.append(f'<article><small>{timestamp}</small><p>{html.escape(details)}</p>'
                         f'<a href="{html.escape(url, quote=True)}" target="_blank" '
                         'rel="noopener noreferrer">Ver produto na Shopee ↗</a></article>')
        content = "".join(cards) or "<p>Aguardando a primeira rodada do bot.</p>"
        page = f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="12"><title>Achadinhos da Joyce</title>
<style>
* {{box-sizing:border-box}} body {{margin:0;background:#fff7ef;color:#2e241c;
font:16px system-ui,sans-serif}} main {{width:min(720px,92%);margin:36px auto}}
h1 {{font-size:clamp(28px,6vw,42px);margin:0}} header {{margin-bottom:24px}}
article {{background:#fff;border:1px solid #efdbc9;border-radius:14px;padding:19px;
margin:12px 0}} article p {{white-space:pre-line;line-height:1.45;margin:9px 0 14px}}
small {{color:#755f50}} a {{color:#953c15;font-weight:650}}
</style><main><header><h1>Achadinhos da Joyce</h1>
<p>As novas ofertas aparecem automaticamente neste mural.</p></header>
{content}</main></html>""".encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def log_message(self, *_args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shopee", action="store_true", help="consulta a Open API")
    parser.add_argument("--busca", default="organizador")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--telegram", action="store_true", help="publica no chat configurado")
    mode.add_argument("--whatsapp", action="store_true", help="envia uma oferta da fila ao celular de teste")
    mode.add_argument("--teste-whatsapp", action="store_true", help="envia apenas o modelo hello_world")
    mode.add_argument("--previa", action="store_true", help="mostra as ofertas no terminal sem publicar")
    parser.add_argument("--uma-vez", action="store_true", help="executa uma rodada e encerra")
    parser.add_argument("--intervalo", type=int, default=30, help="minutos entre rodadas")
    parser.add_argument("--limite", type=int, default=3, help="ofertas por rodada")
    parser.add_argument("--nota", type=Decimal, default=Decimal("4.5"))
    parser.add_argument("--desconto", type=int, default=10, help="percentual mínimo")
    parser.add_argument("--preco", type=Decimal, help="preço inicial máximo, use ponto decimal")
    parser.add_argument("--porta", type=int, default=8765)
    parser.add_argument("--banco", type=Path, default=ROOT / "ofertas.sqlite3")
    args = parser.parse_args()
    if args.intervalo < 1 or not 1 <= args.limite <= 10:
        parser.error("Use intervalo de pelo menos 1 minuto e limite de 1 a 10 ofertas.")
    if (not args.nota.is_finite() or not 0 <= args.nota <= 5
            or not 0 <= args.desconto <= 100
            or (args.preco is not None and (not args.preco.is_finite() or args.preco <= 0))
            or not 1 <= args.porta <= 65535):
        parser.error("Revise os valores de nota, desconto, preço e porta.")
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip() if args.telegram else ""
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if args.telegram and (not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token)
                          or not re.fullmatch(r"(?:-?[0-9]+|@[A-Za-z0-9_]+)", chat_id)):
        parser.error("Configure TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID.")
    sender = None
    destination = "mural"
    if args.telegram:
        destination = f"telegram:{chat_id}"
        sender = partial(send_telegram, token=token, chat_id=chat_id)
    if args.whatsapp or args.teste_whatsapp:
        from automatico import main as cloud_main

        return cloud_main(["--teste-whatsapp"] if args.teste_whatsapp else ["--fila", "--enviar"])
    if args.shopee and not (SHOPEE_APP_ID.strip() and SHOPEE_APP_SECRET.strip()):
        parser.error("Configure SHOPEE_APP_ID e SHOPEE_APP_SECRET para usar a API.")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if args.previa:
        try:
            publish(args, args.banco, destination, sender)
        except RuntimeError as error:
            parser.exit(1, f"{error}\n")
        return
    with connect(args.banco) as db:
        db.execute("CREATE TABLE IF NOT EXISTS posts (destino TEXT, fonte TEXT, url TEXT, "
                   "preco TEXT, texto TEXT, criado INTEGER, "
                   "UNIQUE(destino, fonte, url, preco))")
    if args.uma_vez:
        try:
            publish(args, args.banco, destination, sender)
        except (RuntimeError, sqlite3.Error) as error:
            parser.exit(1, f"{error}\n")
        return

    if sender:
        server = None
    else:
        try:
            server = ThreadingHTTPServer(("127.0.0.1", args.porta),
                                         partial(Feed, path=args.banco))
        except OSError:
            parser.exit(1, "Não foi possível abrir o mural. Tente outra --porta.\n")
        server.timeout = 1
        print(f"Mural de ofertas: http://127.0.0.1:{args.porta}", flush=True)
    try:
        while True:
            try:
                publish(args, args.banco, destination, sender)
            except (RuntimeError, sqlite3.Error) as error:
                logging.error("%s", error)
            end = time.monotonic() + args.intervalo * 60
            if server is None:
                time.sleep(args.intervalo * 60)
            else:
                while time.monotonic() < end:
                    server.handle_request()
    except KeyboardInterrupt:
        print("\nBot encerrado.")
    finally:
        if server:
            server.server_close()


if __name__ == "__main__":
    main()
