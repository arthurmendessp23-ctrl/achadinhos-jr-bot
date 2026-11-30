"use strict";

const productHosts = new Set(["shopee.com.br", "www.shopee.com.br", "m.shopee.com.br"]);
const shortHosts = new Set(["s.shopee.com.br", "shope.ee", "br.shp.ee"]);
const amountPattern = String.raw`(\d+(?:\.\d{3})*(?:,\d{2})?)(?![\d.,])`;
const moneyPattern = String.raw`R\$\s*${amountPattern}`;
const sectionEnd = /(?:^|\s)(?:cup(?:om|ons)\s+de\s+loja|cartão\s+de\s+crédito|opções\s+de\s+parcelamento|enviado\s+de|frete\b|variaç(?:ão|ões)\b|tamanho\b|quantidade\b)/i;

function shopeeUrl(value) {
  let url;
  try {
    url = new URL(value);
  } catch {
    throw new Error("Cole o link HTTPS completo da Shopee.");
  }
  if (url.protocol !== "https:" || url.username || url.password || url.port ||
      /\s/.test(value) || url.pathname === "/" ||
      !(productHosts.has(url.hostname) || shortHosts.has(url.hostname))) {
    throw new Error("Cole o link HTTPS completo da Shopee.");
  }
  return url;
}

function productId(value) {
  const url = shopeeUrl(value);
  if (!productHosts.has(url.hostname)) return "";
  const match = url.pathname.match(/^\/(?:product|opaanlp)\/(\d+)\/(\d+)\/?$/) ||
    url.pathname.match(/-i\.(\d+)\.(\d+)\/?$/);
  return match ? match.slice(1).join("/") : "";
}

function normalizePrice(text) {
  return text.normalize("NFKC")
    .replace(/[\u00ad\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]/g, "")
    .replace(/[\u2010-\u2015\u2212]/g, "-")
    .replace(/R\s*\$\s*/g, "R$")
    .replace(/(\d)\s*,\s*(\d{2})(?!\d)/g, "$1,$2");
}

function cents(value) {
  const [reais, centavos = "00"] = value.split(",");
  return Number(reais.replace(/\./g, "")) * 100 + Number(centavos);
}

function readOffer(snapshot) {
  const block = normalizePrice(snapshot.block).split(sectionEnd, 1)[0]
    .replace(new RegExp(String.raw`\b\d+\s*[x×]\s*(?:de\s*)?${moneyPattern}`, "gi"), " ");
  const struck = new Set(snapshot.struck.map(normalizePrice)
    .filter(label => block.includes(label))
    .flatMap(label => [...label.matchAll(new RegExp(moneyPattern, "g"))].map(match => cents(match[1]))));
  const isCurrent = match => !struck.has(cents(match[1]));
  const prominent = normalizePrice(snapshot.firstPriceBlock || "");
  // O bloco destacado pode estar separado do texto que contém as condições da oferta.
  const productText = prominent ? prominent : block;
  const matches = [...productText.matchAll(new RegExp(moneyPattern, "g"))].filter(isCurrent);
  if (!matches.length || cents(matches[0][1]) <= 0) {
    throw new Error("O preço do produto ficou pendente. Confira se ele aparece no anúncio.");
  }
  const first = matches[0];
  const current = cents(first[1]);
  const tail = productText.slice(first.index);
  const range = tail.match(new RegExp(`^${moneyPattern}\\s*(?:a|até|[-–—~])\\s*(?:R\\$\\s*)?${amountPattern}`, "i"));
  const priceText = range ? range[0] : first[0];
  const positionInBlock = block.indexOf(priceText);
  const after = positionInBlock < 0 ? tail.slice(priceText.length) :
    block.slice(positionInBlock + priceText.length);
  const conditionMatch = after.match(/^\s*(com\s+cupom|no\s+pix)\b/i);
  const condition = conditionMatch && /^com/i.test(conditionMatch[1]) ? "com cupom" :
    conditionMatch ? "no Pix" : "";
  const alternative = after.match(new RegExp(
    `^\\s*com\\s+cupom\\s*[›>❯»]?\\s*(?:ou\\s*|sem\\s+cupom\\s*:?\\s*)${moneyPattern}`, "i",
  ));
  const withoutCoupon = alternative ? cents(alternative[1]) : 0;
  const oldPrices = [...struck].filter(value => value > current && value !== withoutCoupon);
  const title = snapshot.title.replace(/[*~_`]/g, "").replace(/\s+/g, " ").trim();
  if (!title) throw new Error("O nome do produto ficou pendente.");
  return {title, current, starting: true, condition, withoutCoupon,
    old: oldPrices.length === 1 ? oldPrices[0] : 0};
}


function readCapturedOffer(state) {
  const primary = state.candidates.at(-1);
  if (primary) {
    try {
      return readOffer(primary);
    } catch (error) {
      if (!state.visual) throw error;
    }
  }
  if (state.visual) return readOffer(state.visual);
  throw new Error("O anúncio ainda está sem preço legível.");
}

const formatMoney = new Intl.NumberFormat("pt-BR", {style: "currency", currency: "BRL"});
const money = value => formatMoney.format(value / 100).replace(/\u00a0/g, " ");

function message(offer, link) {
  const headline = /\b(bermudas?|shorts?)\b/i.test(offer.title)
    ? "Bermuda leve pro dia a dia" : "Olha esse achado da Shopee!";
  return [
    `🔥 *${headline}*`,
    `🛍️ *${offer.title}*`,
    "",
    ...(offer.old ? [`De ~${money(offer.old)}~`] : []),
    `Por ${offer.starting ? "a partir de " : ""}*${money(offer.current)}*${offer.condition ? " " + offer.condition : ""}`,
    ...(offer.withoutCoupon > offer.current ? [`Sem cupom: ${money(offer.withoutCoupon)}`] : []),
    "",
    "🛒 *COMPRE AQUI*",
    link,
    "",
    "⚠️ Preço e disponibilidade podem mudar a qualquer momento.",
  ].join("\n");
}
