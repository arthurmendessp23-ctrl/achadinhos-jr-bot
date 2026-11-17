"""Eventos operacionais estruturados, com retenção local limitada."""
from datetime import datetime, timezone
import json
import logging
from logging.handlers import RotatingFileHandler
from threading import Lock

from settings import STATE


class Events:
    def __init__(self, directory=STATE):
        self.file = directory / "eventos.jsonl"
        self.lock = Lock()
        directory.mkdir(parents=True, exist_ok=True)
        self.handler = RotatingFileHandler(self.file, maxBytes=256_000, backupCount=2,
                                           encoding="utf-8", delay=True)

    def close(self):
        with self.lock:
            self.handler.close()

    def add(self, source, level, event, message):
        row = {"hora": datetime.now(timezone.utc).isoformat(), "origem": source,
               "nivel": level, "evento": event, "mensagem": message}
        record = logging.LogRecord("achadinhos", logging.INFO, "", 0,
                                   json.dumps(row, ensure_ascii=False), (), None)
        with self.lock:
            self.handler.handle(record)

    def recent(self, level=None, source=None):
        with self.lock:
            rows = []
            for path in (self.file.with_suffix(".jsonl.2"), self.file.with_suffix(".jsonl.1"), self.file):
                if path.exists():
                    for line in path.read_text(encoding="utf-8").splitlines():
                        try:
                            row = json.loads(line)
                        except ValueError:
                            continue
                        if (not level or row["nivel"] == level) and (not source or row["origem"] == source):
                            rows.append(row)
        return rows[-100:][::-1]
