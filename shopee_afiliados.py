"""Consulta de ofertas e geração de Story para o backend do bot."""
import base64
from decimal import Decimal
import os
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

from bot import SHOPEE_APP_ID, SHOPEE_APP_SECRET, shopee_query
from links import NoRedirect, SHORT_HOSTS, from_api, validate_link
from settings import ROOT


def configured():
    return bool(SHOPEE_APP_ID.strip() and SHOPEE_APP_SECRET.strip())


def tracked_link(link, *tags):
    validate_link(link)
    result = shopee_query(
        'mutation Link($url: String!, $tags: [String!]) { generateShortLink(input: {originUrl: $url, subIds: $tags}) { shortLink } }',
        {"url": link, "tags": ["mendes", *tags]},
    )
    short = result["data"]["generateShortLink"]["shortLink"]
    if validate_link(short).hostname not in SHORT_HOSTS:
        raise ValueError("A Shopee não devolveu um link curto de afiliado.")
    return short


def product(link):
    item = from_api(link)
    shop, article = item["id"].split("/")
    item["link"] = tracked_link(f"https://shopee.com.br/product/{shop}/{article}")
    return item


def data_image(url):
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    if (parsed.scheme != "https" or parsed.netloc != host or
            not (host == "cf.shopee.com.br" or host.endswith(".img.susercontent.com"))):
        raise ValueError("A API não forneceu uma imagem da Shopee.")
    with build_opener(NoRedirect()).open(Request(url), timeout=10) as response:
        mime = response.headers.get_content_type()
        image = response.read(8_000_001)
    if mime not in {"image/jpeg", "image/png", "image/webp", "image/avif"} or not 0 < len(image) <= 8_000_000:
        raise ValueError("A imagem da Shopee está fora do formato ou tamanho permitido.")
    return f"data:{mime};base64," + base64.b64encode(image).decode("ascii")


def render_story(item):
    from playwright.sync_api import sync_playwright

    assets = ROOT / "artes-jr"
    photo = data_image(item["foto"])
    template = "data:image/png;base64," + base64.b64encode((assets / "template.png").read_bytes()).decode("ascii")
    options = {}
    if chromium := os.getenv("ACHADINHOS_CHROMIUM"):
        options = {"executable_path": chromium, "args": ["--no-sandbox"]}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**options)
        try:
            page = browser.new_page()
            page.add_script_tag(path=assets / "oferta.js")
            page.add_script_tag(path=assets / "montagem.js")
            return page.evaluate("""async ({photo, template, price, starting}) => {
              const images = await Promise.all([template, photo].map(async src => {
                const image = new Image();
                image.src = src;
                await image.decode();
                return image;
              }));
              const canvas = document.createElement("canvas");
              canvas.width = 1080;
              canvas.height = 1920;
              renderArt(canvas, ...images, {current: price, starting});
              return canvas.toDataURL("image/png").split(",")[1];
            }""", {"photo": photo, "template": template,
                    "price": int(Decimal(item["por"]) * 100), "starting": item["a_partir"]})
        finally:
            browser.close()
