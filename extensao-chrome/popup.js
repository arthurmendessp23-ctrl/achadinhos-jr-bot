"use strict";

const form = document.querySelector("#form");
const link = document.querySelector("#link");
const generate = document.querySelector("#generate");
const result = document.querySelector("#result");
const preview = document.querySelector("#preview");
const status = document.querySelector("#status");
let activeTab;

async function captureOffer() {
  const [frame] = await chrome.scripting.executeScript({
    target: {tabId: activeTab.id},
    files: ["pagina.js"],
  });
  const state = frame?.result;
  if (!state || state.access || !productId(state.url)) {
    throw new Error("Abra o anúncio do produto na Shopee e aguarde o preço aparecer.");
  }
  const snapshot = state.candidates.at(-1);
  if (!snapshot) throw new Error("O anúncio ainda está sem preço legível. Aguarde carregar e clique em Ler anúncio.");
  return {offer: readOffer(snapshot), id: productId(state.url)};
}

async function initialize() {
  try {
    [activeTab] = await chrome.tabs.query({active: true, currentWindow: true});
    if (!activeTab?.url || !productId(activeTab.url)) {
      throw new Error("Abra uma aba com o anúncio da Shopee antes de usar o botão.");
    }
    generate.disabled = false;
    status.textContent = "Cole o link de afiliado deste anúncio e clique em Ler anúncio.";
  } catch {
    status.textContent = "Abra o anúncio no Chrome e depois clique no ícone do Achadinhos JR.";
  }
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  result.hidden = true;
  const original = link.value.trim();
  try {
    shopeeUrl(original);
    const linkedProduct = productId(original);
    generate.disabled = true;
    const {offer, id} = await captureOffer();
    if (linkedProduct && linkedProduct !== id) {
      throw new Error("O link colado é de um produto diferente do anúncio aberto.");
    }
    if (original !== link.value.trim()) return;
    preview.value = message(offer, original);
    result.hidden = false;
    status.textContent = linkedProduct ? "Confira o preço e copie a oferta." :
      "Confira se o link curto é deste anúncio antes de copiar.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    generate.disabled = false;
  }
});

link.addEventListener("input", () => { result.hidden = true; });
document.querySelector("#copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(preview.value);
    status.textContent = "Oferta copiada. Já pode colar no WhatsApp.";
  } catch {
    preview.select();
    status.textContent = "Mensagem selecionada. Pressione Ctrl+C para copiar.";
  }
});
initialize();
