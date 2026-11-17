"use strict";

const form = document.querySelector("#form");
const link = document.querySelector("#link");
const generate = document.querySelector("#generate");
const result = document.querySelector("#result");
const preview = document.querySelector("#preview");
const status = document.querySelector("#status");
const show = document.querySelector("#show");
let openedTab;

async function build() {
  const original = link.value.trim();
  result.hidden = true;
  generate.disabled = true;
  link.readOnly = true;
  status.textContent = "Abrindo o anúncio da Shopee…";
  show.hidden = true;
  openedTab = undefined;
  try {
    shopeeUrl(original);
    const expectedProduct = productId(original);
    const tab = await chrome.tabs.create({url: original, active: false});
    openedTab = tab.id;
    show.hidden = false;
    status.textContent = "Lendo os preços do anúncio…";
    const {offer} = await readTab(tab.id, expectedProduct);
    preview.value = message(offer, original);
    result.hidden = false;
    status.textContent = "Confira a oferta e clique em Copiar oferta.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    generate.disabled = false;
    link.readOnly = false;
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  if (!generate.disabled) void build();
});
link.addEventListener("paste", event => {
  if (generate.disabled) return;
  const pasted = event.clipboardData.getData("text").trim();
  if (!pasted) return;
  event.preventDefault();
  link.value = pasted;
  form.requestSubmit();
});
link.addEventListener("input", () => { result.hidden = true; });
show.addEventListener("click", async () => {
  try {
    await chrome.tabs.update(openedTab, {active: true});
  } catch {
    show.hidden = true;
    status.textContent = "A aba do anúncio foi fechada.";
  }
});
document.querySelector("#copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(preview.value);
    status.textContent = "Oferta copiada. Já pode colar no WhatsApp.";
  } catch {
    preview.select();
    status.textContent = "Mensagem selecionada. Pressione Ctrl+C para copiar.";
  }
});
