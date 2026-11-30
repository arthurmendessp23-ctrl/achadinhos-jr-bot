"""Leitura paginada das ofertas e dos feeds completos de afiliados da Shopee."""
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import json
import re
from unicodedata import normalize

from bot import QUERY, ShopeeQueryError, offer_nodes, shopee_query
from links import direct_product_ids

GENERAL_NICHES = {"tudo", "aleatorio", "variedades"}
FEED_LIMIT = 100
DETAIL_LIMIT = 20
CATALOG_CATEGORIES = {
    "pet": ("pets", "pet supplies"),
    "beleza": ("beauty",),
    "bebe": ("baby kids", "mom baby"),
    "eletronicos": ("mobile gadgets", "computers accessories", "audio"),
    "moda": ("women clothes", "men clothes", "fashion accessories", "women bags", "men bags"),
    "esporte": ("sports outdoors",),
    "cozinha": ("kitchenware", "cookware", "dinnerware", "kitchen appliances"),
}
COMMON_WORDS = {"a", "o", "e", "de", "da", "do", "em", "para", "com", "kit", "itens",
                "artigos", "acessorio", "acessorios"}


@lru_cache(maxsize=4)
def feeds(bucket):
    result = shopee_query("{listItemFeeds(feedMode:FULL){feeds{datafeedId referenceId totalCount}}}")
    return result["data"]["listItemFeeds"]["feeds"]


def tokens(value):
    return re.findall(r"[a-z0-9]+", normalize("NFKD", value).encode("ascii", "ignore").decode().lower())


def offer_page(source):
    page = source["pagina"]
    term = source["termo"]
    limit = 20 if term else 50
    sort = source.get("ordem", 2)
    variants = [(term, sort)]
    if page == 1:
        variants.append((term, 5))
        if term:
            ascii_term = normalize("NFKD", term).encode("ascii", "ignore").decode()
            if ascii_term != term:
                variants.append((ascii_term, 5))
    variants = list(dict.fromkeys(variants))
    for index, (word, order) in enumerate(variants):
        query = QUERY.replace("sortType: 2", f"sortType: {order}").replace("limit: 20", f"limit: {limit}")
        try:
            result = shopee_query(query, {"keyword": word, "page": page})["data"]["productOfferV2"]
        except ShopeeQueryError as error:
            if error.code == "10000" and index < len(variants) - 1:
                continue
            raise
        items = offer_nodes(result)
        more = bool((result.get("pageInfo") or {}).get("hasNextPage"))
        return items, {"termo": word, "ordem": order, "pagina": page + 1 if more else 0}


def feed_theme(row, filters):
    categories = [" ".join(tokens(row.get(f"global_category{i}") or "")) for i in (1, 2, 3)]
    if filters.get("nicho") in GENERAL_NICHES or not filters["buscas"]:
        return categories[0] or "catálogo"
    if set(categories) & set(CATALOG_CATEGORIES.get(filters.get("nicho"), ())):
        return categories[0]
    title = set(tokens(row.get("title") or ""))
    for term in filters["buscas"]:
        words = set(tokens(term)) - COMMON_WORDS
        if words and words <= title:
            return term
    return None


def feed_page(feed, offset, filters):
    query = """
    query Feed($id: String!, $offset: Int!, $limit: Int!) {
      getItemFeedData(datafeedId: $id, offset: $offset, limit: $limit) {
        rows { columns } pageInfo { offset limit hasMore }
      }
    }
    """
    data = shopee_query(query, {"id": feed["datafeedId"], "offset": offset, "limit": FEED_LIMIT})["data"]["getItemFeedData"]
    refs = {}
    low_rating = Decimal(filters.get("nota", "4.3"))
    for raw in data.get("rows") or []:
        try:
            row = json.loads(raw["columns"])
            rating = Decimal(row.get("item_rating") or 0)
            if not rating.is_finite() or rating < low_rating:
                continue
            theme = feed_theme(row, filters)
            if theme is None:
                continue
            ids = direct_product_ids(row["product_link"])
            if ids:
                refs.setdefault(f"https://shopee.com.br/product/{ids[0]}/{ids[1]}", theme)
        except (ValueError, TypeError, KeyError, InvalidOperation):
            continue
    page = data["pageInfo"]
    next_offset = int(page["offset"]) + int(page["limit"]) if page["hasMore"] else None
    return refs, next_offset


def verify_feed(refs):
    fields = """productName productLink shopId itemId priceMin priceMax sales ratingStar
                priceDiscountRate offerLink commissionRate imageUrl"""
    products = []
    checked = set()
    for offset in range(0, len(refs), 10):
        batch = refs[offset:offset + 10]
        fragments = []
        for index, link in enumerate(batch):
            shop, item = direct_product_ids(link)
            fragments.append(f"p{index}:productOfferV2(shopId:{shop},itemId:{item},limit:1){{nodes{{{fields}}}}}")
        try:
            data = shopee_query("{" + " ".join(fragments) + "}")["data"]
        except RuntimeError:
            continue
        checked.update(batch)
        for result in data.values():
            products.extend(offer_nodes(result or {}))
    return products, checked
