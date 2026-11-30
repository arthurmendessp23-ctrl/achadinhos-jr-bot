"""Resumo dos pedidos atribuídos aos links do bot pela Shopee."""
from datetime import datetime, time as midnight, timedelta
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import re
import time
from urllib.parse import unquote_plus
from zoneinfo import ZoneInfo

from bot import shopee_query
from garimpo_painel import GROUP_NICHES
from regras_grupos import all_rules

QUERY = """
query Conversoes($inicio: Int64!, $fim: Int64!, $cursor: String) {
  conversionReport(purchaseTimeStart: $inicio, purchaseTimeEnd: $fim, limit: 100, scrollId: $cursor) {
    nodes { purchaseTime utmContent orders { orderId orderStatus items { actualAmount itemTotalCommission displayItemStatus } } }
    pageInfo { hasNextPage scrollId }
  }
}
"""


def amount(value):
    try:
        parsed = Decimal(value or "0")
        return parsed if parsed.is_finite() else Decimal(0)
    except (InvalidOperation, TypeError):
        return Decimal(0)


def summarize(nodes, groups, dates=()):
    def add(table, key, sales, commission):
        entry = table.setdefault(key, {"pedidos": 0, "vendas": Decimal(0), "comissao": Decimal(0)})
        entry["pedidos"] += 1
        entry["vendas"] += sales
        entry["comissao"] += commission

    by_group, by_niche, orders_status = {}, {}, {}
    by_day = {day: {"pedidos": 0, "vendas": Decimal(0), "comissao": Decimal(0)} for day in dates}
    timezone = ZoneInfo("America/Sao_Paulo")
    seen = set()
    for node in nodes:
        utm = unquote_plus(node.get("utmContent") or "")
        tags = set(re.findall(r"[a-z0-9]+", utm.lower()))
        if "mendes" not in tags:
            continue
        group = next((tag for tag in sorted(tags) if re.fullmatch(r"g[0-9a-f]{15}", tag)), "")
        niche = next((name for name in GROUP_NICHES if "n" + name in tags), "")
        for order in node.get("orders") or []:
            identifier = order.get("orderId")
            status = order.get("orderStatus")
            if not identifier or identifier in seen or status not in {"PENDING", "COMPLETED"}:
                continue
            items = [item for item in order.get("items") or []
                     if (item.get("displayItemStatus") or "").upper() not in {"CANCELLED", "UNPAID"}]
            if not items:
                continue
            seen.add(identifier)
            sales = sum((amount(item.get("actualAmount")) for item in items), Decimal(0))
            commission = sum((amount(item.get("itemTotalCommission")) for item in items), Decimal(0))
            add(by_group, group, sales, commission)
            add(by_niche, niche, sales, commission)
            add(orders_status, status, sales, commission)
            if purchased := node.get("purchaseTime"):
                day = datetime.fromtimestamp(int(purchased), timezone).date().isoformat()
                if day in by_day:
                    add(by_day, day, sales, commission)

    def values(data):
        return {"pedidos": data["pedidos"], "vendas": str(data["vendas"]), "comissao": str(data["comissao"])}

    def rows(table, names, missing):
        return [{"nome": names.get(key, key or missing), **values(data)}
                for key, data in sorted(table.items(), key=lambda row: (-row[1]["comissao"], row[0]))]

    totals = {key: sum(row[key] for row in by_group.values()) for key in ("pedidos", "vendas", "comissao")}
    return {"grupos": rows(by_group, groups, "Sem grupo identificado"),
            "nichos": rows(by_niche, GROUP_NICHES, "Sem nicho identificado"),
            "situacoes": rows(orders_status, {"PENDING": "Pendentes", "COMPLETED": "Concluídos"}, ""),
            "diario": [{"dia": day, **values(data)} for day, data in by_day.items()],
            "totais": values(totals)}


@lru_cache(maxsize=9)
def fetch(days, bucket):
    now = int(time.time())
    timezone = ZoneInfo("America/Sao_Paulo")
    today = datetime.fromtimestamp(now, timezone).date()
    first = today - timedelta(days=days - 1)
    start = int(datetime.combine(first, midnight(), tzinfo=timezone).timestamp())
    dates = [(first + timedelta(days=offset)).isoformat() for offset in range(days)]
    cursor = ""
    nodes = []
    partial = False
    for _ in range(30):
        variables = {"inicio": str(start), "fim": str(now), "cursor": cursor}
        report = shopee_query(QUERY, variables)["data"]["conversionReport"]
        nodes.extend(report["nodes"] or [])
        page = report["pageInfo"]
        partial = page["hasNextPage"]
        if not partial or not page["scrollId"] or page["scrollId"] == cursor:
            break
        cursor = page["scrollId"]
    names = {key: value["nome"] for key, value in all_rules().items() if value.get("nome")}
    return {**summarize(nodes, names, dates), "atualizado": now, "parcial": partial}


def report(days):
    if days not in {"7", "14", "30"}:
        raise ValueError("Escolha um período de 7, 14 ou 30 dias.")
    return fetch(int(days), int(time.time()) // 600)
