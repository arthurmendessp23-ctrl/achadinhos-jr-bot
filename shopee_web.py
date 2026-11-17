"""Lê os dados visíveis do anúncio em um perfil local dedicado à Shopee."""
from decimal import Decimal
import re
import time
from sys import stderr
from urllib.parse import urlsplit

from links import SHOP_HOSTS, direct_product_ids
import os

from settings import STATE

MONEY = r"R[ \t]*\$\s*(\d+(?:[ \t]*\.[ \t]*\d{3})*\s*,\s*\d{2})(?!\d)"
PRICE = re.compile(MONEY)
RANGE = re.compile(MONEY + r"\s*(?:a|até|[-–—~])\s*" + MONEY, re.IGNORECASE)
# Limita a leitura ao bloco entre o título e as seções que têm preços próprios.
END = re.compile(r"(?:^|\n)[ \t]*(?:cup(?:om|ons)\s+de\s+loja|cartão\s+de\s+crédito|opções\s+de\s+parcelamento|enviado\s+de|frete\b|variaç(?:ão|ões)\b|tamanho\b|quantidade\b)",
                 re.IGNORECASE)

SNAPSHOT = r"""() => {
  const visible = node => Boolean(node.getClientRects().length) &&
    getComputedStyle(node).visibility === 'visible';
  const selector = 'h1, [role="heading"][aria-level="1"]';
  const candidates = [];
  const path = location.pathname;
  const verify = /^\/verify(?:\/|$)/.test(path);
  const login = /^\/buyer\/login(?:\/|$)/.test(path);
  if (verify || login) {
    const text = document.body?.innerText ?? '';
    const access = verify
      ? (/login necessário|faça login para continuar/i.test(text) ? 'verify-login' : 'verify')
      : 'login';
    return {access, candidates};
  }
  for (const heading of document.querySelectorAll(selector)) {
    if (!visible(heading) || !heading.innerText.trim()) continue;
    for (let section = heading.parentElement; section && section !== document.body;
         section = section.parentElement) {
      const text = section.innerText;
      const titleAt = text.indexOf(heading.innerText);
      if (titleAt < 0) continue;
      const block = text.slice(titleAt + heading.innerText.length);
      if (!/R\s*\$\s*\d/.test(block)) continue;
      const struck = [...section.querySelectorAll('del, s, strike, [class], [style]')]
        .filter(node => visible(node) && !node.contains(heading) &&
          (heading.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING) &&
          /line-through/.test(getComputedStyle(node).textDecorationLine) &&
          /^\s*R\s*\$\s*[\d.,\s]+\s*$/.test(node.innerText ?? ''))
        .filter(node => {
          const before = document.createRange();
          before.setStartAfter(heading);
          before.setEndBefore(node);
          return before.toString().length < 1500;
        })
        .map(node => node.innerText.trim());
      candidates.push({title: heading.innerText.trim(), block: block.slice(0, 1500), struck});
      if (/\n\s*(?:cup(?:om|ons)\s+de\s+loja|cartão\s+de\s+crédito|enviado\s+de|frete\b|tamanho\b)/i.test(block))
        break;
    }
  }
  return {access: "", candidates};
}"""


def normalize(text):
    text = text.replace("\r\n", "\n").replace("\xa0", " ").replace("\u202f", " ")
    text = re.sub(r"(?<!\w)R\s*\$\s*", "R$", text)
    return re.sub(r"(?<=\d)\s*,\s*(?=\d{2}(?!\d))", ",", text)


def amount(match, group=1):
    return Decimal(re.sub(r"\s|\.", "", match.group(group)).replace(",", "."))


def read_offer(snapshot):
    block = END.split(normalize(snapshot["block"]), maxsplit=1)[0]
    struck = {amount(match) for label in snapshot["struck"] for match in PRICE.finditer(normalize(label))
              if normalize(label).strip() in block}
    block = re.sub(r"(?im)^.*(?:\b\d+\s*x\s*(?:de\s*)?R\$|\bfrete\s*:).*?$", "", block)
    # Um valor riscado que também aparece como preço da oferta seria ambíguo.
    matches = [match for match in PRICE.finditer(block) if amount(match) not in struck]
    if not matches or amount(matches[0]) <= 0:
        raise RuntimeError("A página não confirmou o preço atual do produto.")
    first = matches[0]
    current = amount(first)
    tail = block[first.start():]
    span = RANGE.match(tail)
    is_range = bool(span and amount(span, 2) > current and amount(span, 2) not in struck)
    after = block[first.start() + (span.end() if is_range else len(first.group())):]
    condition = re.match(r"^\s*(com\s+cupom|no\s+pix)\b", after, re.IGNORECASE)
    condition = {"com cupom": "com cupom", "no pix": "no Pix"}.get(
        " ".join(condition.group(1).lower().split()) if condition else "", "")
    alternative = re.search(r"^\s*(?:com\s+cupom\s*[›>❯»]?\s*)?(?:ou\s*|sem\s+cupom\s*:?\s*)" + MONEY,
                            after, re.IGNORECASE)
    alternate = amount(alternative) if condition == "com cupom" and alternative else None
    if len(matches) > 1 + int(is_range) + int(alternate is not None):
        raise RuntimeError("A página exibiu vários preços sem uma condição ou faixa clara.")
    old = {value for value in struck if value > current}
    alternative_valid = alternate is not None and alternate > current
    return {"nome": snapshot["title"], "por": str(current), "a_partir": is_range,
            "de": str(old.pop()) if len(old) == 1 else None, "condicao": condition,
            "sem_cupom": str(alternate) if alternative_valid else None}


class ShopeeBrowser:
    def __init__(self):
        self.manager = None
        self.context = None
        self.page = None

    def open(self):
        if self.context:
            return
        try:
            from playwright.sync_api import Error, sync_playwright
        except ImportError:
            raise RuntimeError("Instale o navegador do bot com py -m pip install playwright e py -m playwright install chromium.") from None
        self.error = Error
        self.manager = sync_playwright().start()
        try:
            chromium = os.getenv("ACHADINHOS_CHROMIUM")
            browser = {"executable_path": chromium, "args": ["--no-sandbox"]} if chromium else {}
            self.context = self.manager.chromium.launch_persistent_context(
                STATE / ".sessao-shopee", headless=not os.getenv("DISPLAY") if chromium else False,
                viewport={"width": 1360, "height": 900}, **browser,
            )
            self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        except Error:
            self.close()
            raise RuntimeError("Não consegui abrir o Chromium. Rode py -m playwright install chromium e feche outra janela do bot, se estiver aberta.") from None

    def close(self):
        try:
            if self.context:
                self.context.close()
        finally:
            if self.manager:
                self.manager.stop()
            self.context = self.manager = self.page = None

    def login(self):
        if os.getenv("ACHADINHOS_CHROMIUM") and not os.getenv("DISPLAY"):
            raise RuntimeError("Para autenticar a Shopee, use as extensões no Chrome do computador.")
        self.open()
        try:
            self.page.goto("https://shopee.com.br/buyer/login", wait_until="domcontentloaded", timeout=30000)
            print("Entre na Shopee na janela aberta. Com o login concluído, volte aqui e aperte Enter.", file=stderr)
            input()
        except (self.error, EOFError):
            raise RuntimeError("Não consegui carregar o login da Shopee neste navegador.") from None

    def read(self, link):
        self.open()
        failure = "Nenhum preço de produto apareceu depois do título."
        last_offer = None
        ids = None
        stable_since = 0
        access = ""
        try:
            self.page.goto(link, wait_until="domcontentloaded", timeout=30000)
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                try:
                    state = self.page.evaluate(SNAPSHOT)
                except self.error as error:
                    if "Execution context was destroyed" not in str(error):
                        raise
                    time.sleep(0.25)
                    continue
                access = state["access"]
                url = urlsplit(self.page.url)
                ids = direct_product_ids(self.page.url) if url.scheme == "https" and url.netloc in SHOP_HOSTS else None
                offer = None
                if ids and not access and state["candidates"]:
                    try:
                        offer = read_offer(state["candidates"][-1])
                    except RuntimeError as error:
                        failure = str(error)
                if offer is not None:
                    result = {"id": f"{ids[0]}/{ids[1]}", **offer}
                    if result != last_offer:
                        last_offer, stable_since = result, time.monotonic()
                    elif time.monotonic() - stable_since >= 1.5:
                        return result
                else:
                    last_offer = None
                time.sleep(0.25)
        except self.error:
            raise RuntimeError("A janela do bot fechou ou a navegação da Shopee falhou.") from None
        if access == "verify-login":
            raise RuntimeError(
                "A Shopee reteve a abertura do anúncio em /verify e mostrou “Login Necessário”. "
                "Isso pode acontecer mesmo com sua conta aparecendo no cabeçalho. A oferta ficou pendente."
            )
        if access == "verify":
            raise RuntimeError("A Shopee manteve o anúncio na tela /verify. A oferta ficou pendente.")
        if access == "login":
            raise RuntimeError("O link terminou na página de login (/buyer/login). A oferta ficou pendente.")
        if not ids:
            raise RuntimeError("O link não abriu uma página de produto reconhecida da Shopee.")
        raise RuntimeError(f"Preço pendente após aguardar o anúncio. {failure}")
