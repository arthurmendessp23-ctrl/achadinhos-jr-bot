"""Lê configurações locais sem dependências externas."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_env():
    path = ROOT / ".env"
    if not path.is_file():
        return
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        name, separator, value = line.partition("=")
        if not separator or not name.strip().isidentifier():
            raise ValueError(f"Linha {number} inválida no .env. Use NOME=valor.")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(name.strip(), value)


load_env()
STATE = Path(os.getenv("ACHADINHOS_ESTADO", str(ROOT))).resolve()
CONFIG = Path(os.getenv("ACHADINHOS_CONFIG", str(ROOT))).resolve()
