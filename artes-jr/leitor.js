"use strict";

function wait(milliseconds) {
  return new Promise(resolve => setTimeout(resolve, milliseconds));
}

class PriceReadTimeout extends Error {
  constructor(message, product) {
    super(message);
    this.product = product;
  }
}

async function readTab(tabId, expected, timeout = 25000, widenVisual = false, {api = chrome, requirePhoto = true} = {}) {
  const deadline = Date.now() + timeout;
  let previous = "";
  let triesWithoutChange = 0;
  let pending = "O anúncio ainda está sem preço legível.";
  let openedProduct = "";
  let visualFallback;
  let visualSince = 0;
  let visualUrl;
  let attemptedVisual;
  let visualError = "";
  async function readVisual({state, url}) {
    try {
      const region = state.region;
      const offer = await readVisiblePrice(tabId, url,
        widenVisual ? {...region, width: region.wideWidth} : region, api);
      if (offer && (!requirePhoto || state.photo)) return {offer, photo: state.photo};
      visualError = offer ? "preço encontrado, mas a foto principal não apareceu." : "preço atual sem confirmação.";
    } catch (error) {
      visualError = error.message;
    }
  }
  const expectedIds = Array.isArray(expected) ? expected : expected ? [expected] : [];
  while (Date.now() < deadline) {
    const tab = await api.tabs.get(tabId);
    const address = tab.url && new URL(tab.url);
    if (tab.status === "complete" && address?.protocol === "https:" &&
        productHosts.has(address.hostname)) {
      const [frame] = await api.scripting.executeScript({
        target: {tabId}, files: ["pagina.js"],
      });
      const state = frame?.result;
      if (state?.access) {
        throw new Error("A Shopee pediu login ou verificação. Conclua essa etapa na aba da Shopee e retome a leitura.");
      }
      let actualProduct = state && productId(state.url);
      if (!actualProduct && state?.canonical) {
        try { actualProduct = productId(state.canonical); } catch { /* ignore invalid page metadata */ }
      }
      if (expectedIds.length && actualProduct && !expectedIds.includes(actualProduct)) {
        throw new Error("O link abriu um produto diferente. Confira o endereço.");
      }
      openedProduct = actualProduct || "";
      visualFallback = undefined;
      if (actualProduct) {
        try {
          const offer = readCapturedOffer(state);
          const current = JSON.stringify([actualProduct, offer, state.photo]);
          triesWithoutChange = current === previous ? triesWithoutChange + 1 : 0;
          previous = current;
          if (triesWithoutChange >= 2) {
            if (!requirePhoto || state.photo) return {offer, photo: state.photo};
            pending = "A Shopee não disponibilizou a foto principal deste produto.";
          }
        } catch (error) {
          if (state.region) visualFallback = {state, url: state.url};
          const amounts = normalizePrice(state.diagnostic || state.visual?.block || "").match(
            /R\$\s*\d[\d.,]*(?:\s+\(riscado\))?/g
          ) ?? [];
          const captured = amounts.slice(0, 6).join(" / ") || "nenhum valor em reais";
          const version = api.runtime.getManifest?.()?.version;
          pending = `${error.message}${version ? " Leitor " + version + "." : ""} Valores próximos ao título: ${captured}.`;
          previous = "";
        }
      } else {
        previous = "";
      }
    }
    if (api.captureProduct && visualFallback?.url !== visualUrl) {
      visualUrl = visualFallback?.url;
      visualSince = Date.now();
    }
    if (api.captureProduct && visualFallback && attemptedVisual !== visualUrl &&
        (!requirePhoto || visualFallback.state.photo) && Date.now() - visualSince >= 6000) {
      attemptedVisual = visualUrl;
      const result = await readVisual(visualFallback);
      if (result) return result;
    }
    await wait(500);
  }
  if (visualFallback && typeof readVisiblePrice === "function" && attemptedVisual !== visualFallback.url) {
    const result = await readVisual(visualFallback);
    if (result) return result;
  }
  if (visualError) pending += " Leitura visual: " + visualError;
  if (openedProduct) throw new PriceReadTimeout(pending, openedProduct);
  throw new Error("O link não abriu um anúncio da Shopee dentro do tempo de leitura.");
}

