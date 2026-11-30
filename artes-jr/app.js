"use strict";

const el = id => document.getElementById(id);
let sourceTab;
let original;
let files = [];

function clearResult() {
  for (const file of files) URL.revokeObjectURL(file);
  files = [];
  el("result").hidden = true;
}

async function generate(retry) {
  clearResult();
  el("retry").hidden = true;
  el("generate").disabled = true;
  el("link").readOnly = true;
  el("status").textContent = "Lendo o anúncio da Shopee…";
  try {
    if (!retry) {
      sourceTab = undefined;
      original = el("link").value.trim();
      shopeeUrl(original);
      sourceTab = await chrome.tabs.create({url: original, active: true});
    }
    const {offer, photo} = await readTab(sourceTab.id, expectedProducts(original), 30000);
    el("status").textContent = "Montando Story e feed…";
    const template = new Image();
    template.src = "template.png";
    await template.decode();
    const bitmap = await productPhoto(photo);
    try {
      const formats = ["story", "feed"];
      for (const format of formats) renderArt(el(format), template, bitmap, offer);
      const images = await Promise.all(formats.map(format => png(el(format))));
      files = images.map(image => URL.createObjectURL(image));
      formats.forEach((format, index) => { el(format + "-download").href = files[index]; });
    } finally {
      bitmap.close();
    }
    el("title").textContent = offer.title;
    el("result").hidden = false;
    el("status").textContent = "Artes prontas. Adicione o link do produto ao publicar.";
    await chrome.tabs.getCurrent().then(tab => chrome.tabs.update(tab.id, {active: true})).catch(() => {});
  } catch (error) {
    const tabAvailable = sourceTab && await chrome.tabs.get(sourceTab.id).catch(() => null);
    el("retry").hidden = !tabAvailable;
    el("status").textContent = error.message;
  } finally {
    el("generate").disabled = false;
    el("link").readOnly = false;
  }
}

el("form").addEventListener("submit", event => {
  event.preventDefault();
  void generate(false);
});
el("retry").addEventListener("click", () => { void generate(true); });
el("link").addEventListener("input", () => {
  clearResult();
  el("retry").hidden = true;
  el("status").textContent = "";
});
el("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(original);
    el("status").textContent = "Link copiado.";
  } catch {
    el("link").select();
    el("status").textContent = "Pressione Ctrl+C para copiar o link selecionado.";
  }
});
