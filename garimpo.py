"""Exporta ofertas elegíveis e links da Open API de Afiliados em JSON."""
import json
import sys
from decimal import Decimal

from bot import shopee_offers


def main():
    config = json.load(sys.stdin)
    minimum = Decimal(str(config["comissao_minima_reais"]))
    minimum_rating = Decimal(str(config["nota_minima"]))
    offers = {}
    for keyword in config["buscas"]:
        for item in shopee_offers(keyword):
            values = (item.price, item.max_price, item.rating, item.commission_rate)
            if not all(value.is_finite() for value in values):
                continue
            estimate = item.price * item.commission_rate
            if (
                not item.affiliate_link or not item.name or item.price <= 0
                or not 0 < item.commission_rate <= 1
                or item.rating < minimum_rating or estimate < minimum
                or item.discount < config["desconto_minimo"]
            ):
                continue
            offers[item.url] = (item, estimate)
    ranked = sorted(offers.values(), key=lambda row: (row[1], row[0].sales, row[0].discount), reverse=True)
    print(json.dumps([
        {"id": item.url, "nome": item.name, "link": item.affiliate_link,
         "por": str(item.price), "a_partir": item.max_price > item.price,
         "desconto": item.discount, "foto": item.image_url}
        for item, _ in ranked
    ], ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, KeyError) as error:
        sys.exit(str(error))
