"""Envio individual pela API oficial da Meta."""
import json
import mimetypes
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from uuid import uuid4

from settings import CONFIG


class Rejected(RuntimeError):
    """A Meta respondeu com uma rejeição explícita."""


class Uncertain(RuntimeError):
    """A solicitação pode ter sido aceita mesmo sem um ID retornado."""


def config():
    token = os.getenv("WHATSAPP_TOKEN", "").strip()
    phone_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "").strip()
    recipient = re.sub(r"[+()\s-]", "", os.getenv("WHATSAPP_TO", ""))
    version = os.getenv("WHATSAPP_GRAPH_VERSION", "v27.0").strip()
    if not token or not re.fullmatch(r"[0-9]+", phone_id):
        raise ValueError("Preencha WHATSAPP_TOKEN e WHATSAPP_PHONE_NUMBER_ID no .env.")
    if not re.fullmatch(r"[1-9][0-9]{7,14}", recipient):
        raise ValueError("Preencha WHATSAPP_TO com o telefone individual de teste, incluindo 55 e DDD.")
    if not re.fullmatch(r"v[0-9]+\.[0-9]+", version):
        raise ValueError("Confira WHATSAPP_GRAPH_VERSION no .env.")
    return token, phone_id, recipient, version


def request(config, endpoint, body, content_type="application/json"):
    token, phone_id, _, version = config
    req = Request(
        f"https://graph.facebook.com/{version}/{phone_id}/{endpoint}", body,
        {"Content-Type": content_type, "Authorization": f"Bearer {token}"},
    )
    try:
        with urlopen(req, timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        with error:
            if error.code >= 500 or error.code == 408:
                raise Uncertain(f"Meta: HTTP {error.code}. Confira a conversa antes de reenviar.") from None
            try:
                code = (json.load(error).get("error") or {}).get("code")
            except (ValueError, OSError, AttributeError):
                code = None
        tips = {
            190: "Gere um token novo no painel da Meta.",
            131030: "Adicione e verifique o celular no campo Para (To) da Meta.",
            131047: "Responda ao remetente no WhatsApp para abrir a janela de 24 horas.",
            132001: "Para hello_world, escolha o número de teste da Meta e copie seu Phone Number ID.",
        }
        suffix = f", código {code}" if isinstance(code, int) else ""
        hint = tips.get(code, "Confira o token, o remetente e o número de destino.") if isinstance(code, int) else ""
        raise Rejected(f"Meta: HTTP {error.code}{suffix}. {hint}".rstrip()) from None
    except (URLError, OSError, ValueError):
        raise Uncertain("Sem confirmação da Meta. Confira a conversa antes de reenviar.") from None


def upload_photo(config, filename):
    path = (CONFIG / filename).resolve()
    mime = mimetypes.guess_type(path)[0]
    if (not path.is_relative_to(CONFIG) or not path.is_file()
            or mime not in {"image/jpeg", "image/png"} or path.stat().st_size > 5_000_000):
        return None
    boundary = uuid4().hex
    prefix = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="messaging_product"\r\n\r\nwhatsapp\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="produto{path.suffix}"\r\n'
        f'Content-Type: {mime}\r\n\r\n'
    )
    body = prefix.encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    result = request(config, "media", body, f"multipart/form-data; boundary={boundary}")
    return result.get("id") if isinstance(result, dict) else None


def image_argument(config, filename, remote):
    if remote:
        try:
            url = urlsplit(filename)
        except ValueError:
            return None
        if url.scheme == "https" and url.netloc in {
            "down-br.img.susercontent.com", "cf.img.susercontent.com",
            "mms.img.susercontent.com", "down-br.shopee.com.br", "cf.shopee.com.br",
        }:
            return {"link": filename}
    else:
        try:
            media_id = upload_photo(config, filename)
        except (Rejected, Uncertain, OSError):
            media_id = None
        if media_id:
            return {"id": media_id}
    print("Foto indisponível. Vou pedir a prévia clicável do link.")


def send(config, message=None, photo="", remote=False):
    payload = {"messaging_product": "whatsapp", "recipient_type": "individual", "to": config[2]}
    if message is None:
        payload.update(type="template", template={
            "name": "hello_world", "language": {"code": "en_US"},
        })
    else:
        image = image_argument(config, photo, remote) if photo and len(message) <= 1024 else None
        if image:
            payload.update(type="image", image={**image, "caption": message})
        else:
            payload.update(type="text", text={"body": message, "preview_url": True})
    result = request(config, "messages", json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    try:
        message_id = result["messages"][0]["id"]
        if isinstance(message_id, str) and message_id:
            return message_id
    except (KeyError, TypeError, IndexError):
        pass
    raise Uncertain("A Meta não devolveu o ID da mensagem. Confira a conversa antes de reenviar.")
