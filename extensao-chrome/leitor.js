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

async function readTab(tabId, expectedProduct, timeout = 25000) {
  const deadline = Date.now() + timeout;
  let previous = "";
  let triesWithoutChange = 0;
  let pending = "O anúncio ainda está sem preço legível.";
  let openedProduct = "";
  while (Date.now() < deadline) {
    const tab = await chrome.tabs.get(tabId);
    const address = tab.url && new URL(tab.url);
    if (tab.status === "complete" && address?.protocol === "https:" &&
        productHosts.has(address.hostname)) {
      const [frame] = await chrome.scripting.executeScript({
        target: {tabId}, files: ["pagina.js"],
      });
      const state = frame?.result;
      if (state?.access) {
        throw new Error("A Shopee pediu login ou verificação. Abra o anúncio no Chrome e use o botão manual se o preço aparecer.");
      }
      const actualProduct = state && productId(state.url);
      if (expectedProduct && actualProduct && actualProduct !== expectedProduct) {
        throw new Error("O link abriu um produto diferente. Confira o endereço.");
      }
      openedProduct = actualProduct || "";
      if (actualProduct) {
        try {
          const offer = readCapturedOffer(state);
          const current = JSON.stringify([actualProduct, offer]);
          triesWithoutChange = current === previous ? triesWithoutChange + 1 : 0;
          previous = current;
          if (triesWithoutChange >= 2) return {offer, product: actualProduct};
        } catch (error) {
          const snapshot = state.visual || state.candidates.at(-1);
          const amounts = normalizePrice(snapshot?.firstPriceBlock || snapshot?.block || "").match(
            /R\$\s*\d[\d.,]*/g
          ) ?? [];
          const captured = amounts.slice(0, 6).join(" / ") || "nenhum valor em reais";
          pending = `${error.message} Leitor ${chrome.runtime.getManifest().version}. Valores capturados: ${captured}.`;
          previous = "";
        }
      } else {
        previous = "";
      }
    }
    await wait(500);
  }
  if (openedProduct) throw new PriceReadTimeout(pending, openedProduct);
  throw new Error("O link não abriu um anúncio da Shopee dentro do tempo de leitura.");
}

