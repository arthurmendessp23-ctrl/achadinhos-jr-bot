"use strict";

function wait(milliseconds) {
  return new Promise(resolve => setTimeout(resolve, milliseconds));
}

async function readTab(tabId, expectedProduct) {
  const deadline = Date.now() + 25000;
  let previous = "";
  let triesWithoutChange = 0;
  let pending = "O anúncio ainda está sem preço legível.";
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
      const snapshot = actualProduct && state.candidates.at(-1);
      if (snapshot) {
        try {
          const offer = readOffer(snapshot);
          const current = JSON.stringify([actualProduct, offer]);
          triesWithoutChange = current === previous ? triesWithoutChange + 1 : 0;
          previous = current;
          if (triesWithoutChange >= 2) return {offer, product: actualProduct};
        } catch (error) {
          pending = error.message;
          previous = "";
        }
      } else {
        previous = "";
      }
    }
    await wait(500);
  }
  throw new Error(pending);
}

