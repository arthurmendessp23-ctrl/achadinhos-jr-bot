"""Preferências por grupo e controle de frequência de envios."""
from datetime import datetime
from zoneinfo import ZoneInfo

from firebase_db import database, document_key


def group_tag(group):
    return "g" + document_key(group)[:15]


def collection():
    return database().collection("regras_grupos")


def ref(group):
    return collection().document(group_tag(group))


def all_rules():
    return {row.id: row.to_dict() for row in collection().stream()}


def save(group, niches, limit, minutes, allowed):
    if (not isinstance(niches, list) or any(not isinstance(n, str) or n not in allowed for n in niches)
            or type(limit) is not int or not 0 <= limit <= 1000
            or type(minutes) is not int or not 0 <= minutes <= 1440):
        raise ValueError("Confira os nichos, o limite diário e o intervalo do grupo.")
    ref(group).set({"nichos": sorted(set(niches)), "limite": limit, "intervalo": minutes}, merge=True)


def matches(rule, niche):
    selected = rule.get("nichos", [])
    return not selected or niche in selected


def default_niche(group):
    rule = ref(group).get().to_dict() or {}
    niches = rule.get("nichos", [])
    return niches[0] if len(niches) == 1 else "geral"


def day_at(now):
    return datetime.fromtimestamp(now, ZoneInfo("America/Sao_Paulo")).date().isoformat()


def can_send(rule, now):
    limit = rule.get("limite", 0)
    reached = limit and day_at(now) == rule.get("dia") and rule.get("enviadas", 0) >= limit
    return not reached and now >= rule.get("ultimo_envio", 0) + rule.get("intervalo", 0) * 60


def record(rule, name, now):
    today = day_at(now)
    count = rule.get("enviadas", 0) if rule.get("dia") == today else 0
    return {"nome": name, "dia": today, "enviadas": count + 1, "ultimo_envio": now}
