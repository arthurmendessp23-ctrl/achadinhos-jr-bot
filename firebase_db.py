"""Cliente e caminhos do Cloud Firestore compartilhados pelos modos do bot."""
from functools import lru_cache
import hashlib
import json
import os
import re

from google.cloud import firestore
from google.api_core.exceptions import GoogleAPICallError, RetryError
from google.auth.exceptions import GoogleAuthError

STORAGE_ERRORS = (GoogleAPICallError, RetryError, GoogleAuthError)


@lru_cache(maxsize=1)
def client():
    project = os.environ.get("FIREBASE_PROJECT_ID", "").strip()
    if not project:
        raise ValueError("Configure FIREBASE_PROJECT_ID antes de iniciar o bot.")
    return firestore.Client(project=project, database=os.getenv("FIRESTORE_DATABASE", "(default)"))


def database():
    namespace = os.environ.get("FIRESTORE_NAMESPACE", "achadinhos-jr")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", namespace):
        raise ValueError("Use letras, números, hífen ou sublinhado em FIRESTORE_NAMESPACE.")
    return client().collection("instancias").document(namespace)


def document_key(*values):
    data = json.dumps(values, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def transaction(operation, *args):
    return firestore.transactional(operation)(client().transaction(), *args)
