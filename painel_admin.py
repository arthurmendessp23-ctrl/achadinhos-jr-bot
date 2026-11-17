"""Credencial do administrador mestre e sessões locais do painel."""
from hashlib import scrypt, sha256
from http.cookies import SimpleCookie, CookieError
from hmac import compare_digest
import json
import os
import secrets
from threading import Lock
import time

from settings import STATE

COOKIE = "jr_admin"
DURATION = 4 * 60 * 60


class Admin:
    def __init__(self, directory=STATE):
        self.profile = directory / ".admin-mestre.json"
        self.bootstrap = directory / ".admin-ativacao"
        self.sessions = {}
        self.lock = Lock()
        self.failures = []
        directory.mkdir(parents=True, exist_ok=True)
        if not self.profile.exists() and not self.bootstrap.exists():
            descriptor = os.open(self.bootstrap, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "w", encoding="ascii") as output:
                output.write(secrets.token_urlsafe(32))

    @staticmethod
    def digest(password, salt):
        return scrypt(password.encode(), salt=salt, n=2**17, r=8, p=1, maxmem=192 * 1024**2)

    @staticmethod
    def token(headers):
        cookies = SimpleCookie()
        try:
            cookies.load(headers.get("Cookie", ""))
        except CookieError:
            return ""
        return cookies[COOKIE].value if COOKIE in cookies else ""

    def session_key(self, headers):
        return sha256(self.token(headers).encode()).digest()

    def authorized(self, headers):
        with self.lock:
            return self.sessions.get(self.session_key(headers), 0) > time.monotonic()

    def logout(self, headers):
        with self.lock:
            self.sessions.pop(self.session_key(headers), None)
        return f"{COOKIE}=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0"

    def sign_in(self, data, setup=False):
        password = data.get("senha")
        if not isinstance(password, str) or not 1 <= len(password) <= 256:
            raise ValueError("Informe uma senha válida.")
        with self.lock:
            now = time.monotonic()
            self.failures = [attempt for attempt in self.failures if now - attempt < 60]
            if len(self.failures) >= 5:
                return 429, "Muitas tentativas. Aguarde um minuto.", None
            if setup:
                if self.profile.exists():
                    return 409, "O administrador mestre já está configurado.", None
                code = data.get("codigo")
                if not isinstance(code, str) or not compare_digest(
                        code.encode(), self.bootstrap.read_text(encoding="ascii").strip().encode()):
                    self.failures.append(now)
                    return 401, "Código de ativação inválido.", None
                if len(password) < 14:
                    raise ValueError("Use uma senha com pelo menos 14 caracteres.")
                salt = secrets.token_bytes(16)
                profile = {"salt": salt.hex(), "digest": self.digest(password, salt).hex()}
                temp = self.profile.with_suffix(".tmp")
                descriptor = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(descriptor, "w", encoding="ascii") as output:
                    json.dump(profile, output)
                os.replace(temp, self.profile)
                self.bootstrap.unlink(missing_ok=True)
            else:
                if not self.profile.exists():
                    return 409, "Ative o administrador mestre primeiro.", None
                profile = json.loads(self.profile.read_text(encoding="ascii"))
                result = self.digest(password, bytes.fromhex(profile["salt"]))
                if not compare_digest(result, bytes.fromhex(profile["digest"])):
                    self.failures.append(now)
                    return 401, "Senha incorreta.", None
            self.failures.clear()
            self.sessions = {key: expiry for key, expiry in self.sessions.items() if expiry > now}
            while len(self.sessions) >= 8:
                del self.sessions[next(iter(self.sessions))]
            token = secrets.token_urlsafe(32)
            self.sessions[sha256(token.encode()).digest()] = now + DURATION
            cookie = f"{COOKIE}={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age={DURATION}"
            return 200, None, cookie
