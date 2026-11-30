"use strict";

const visualPermission = {origins: ["<all_urls>"]};

async function updateVisualButton() {
  const enabled = await chrome.permissions.contains(visualPermission);
  const button = document.getElementById("visual-permission");
  button.textContent = enabled ? "Desativar leitura visual" : "Ativar leitura visual";
  button.setAttribute("aria-pressed", String(enabled));
}

const visualButton = document.getElementById("visual-permission");

if (visualButton) {
  visualButton.addEventListener("click", async event => {
    const button = event.currentTarget;
    if (button.getAttribute("aria-pressed") === "true") {
      await chrome.permissions.remove(visualPermission);
    } else {
      await chrome.permissions.request(visualPermission);
    }
    await updateVisualButton();
  });
  void updateVisualButton();
}

function visualOffer(text, region) {
  const normalized = normalizePrice(text.replace(/\s+/g, " ").trim())
    .replace(/\s+-\s*\d{1,2}%$/, "");
  const value = String.raw`R\$\d+(?:\.\d{3})*,\d{2}`;
  if (!new RegExp(`^${value}(?:\\s*-\\s*${value})?$`).test(normalized)) return null;
  const offer = readOffer({
    title: region.title, block: [normalized, ...region.struck].join("\n"),
    firstPriceBlock: normalized, trustedCurrent: true, struck: region.struck,
  });
  const oldPrices = region.struck.map(old => Number(old.replace(/\D/g, "")));
  if (oldPrices.length && !oldPrices.some(old => old > offer.current)) return null;
  offer.condition = "Confira as condições no anúncio";
  return offer;
}

function priceMask(bitmap, region, magnification) {
  const scaleX = bitmap.width / region.viewportWidth;
  const scaleY = bitmap.height / region.viewportHeight;
  const cropWidth = Math.min(region.width, region.viewportWidth - region.x);
  const cropHeight = Math.min(region.height, region.viewportHeight - region.y);
  if (!Number.isFinite(scaleX + scaleY) || cropWidth < 50 || cropHeight < 20) return null;

  const canvas = document.createElement("canvas");
  canvas.width = Math.ceil(cropWidth * magnification) + 48;
  canvas.height = Math.ceil(cropHeight * magnification) + 48;
  const ctx = canvas.getContext("2d", {willReadFrequently: true});
  ctx.fillStyle = "white";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(bitmap, region.x * scaleX, region.y * scaleY, cropWidth * scaleX,
    cropHeight * scaleY, 24, 24, cropWidth * magnification, cropHeight * magnification);
  const image = ctx.getImageData(0, 0, canvas.width, canvas.height);
  let ink = 0;
  for (let i = 0; i < image.data.length; i += 4) {
    const r = image.data[i], g = image.data[i + 1], b = image.data[i + 2];
    const isPriceColor = r > 105 && r - g >= 36 && r - b >= 36;
    if (isPriceColor) ink++;
    image.data[i] = image.data[i + 1] = image.data[i + 2] = isPriceColor ? 0 : 255;
  }
  if (ink < 60) return null;
  ctx.putImageData(image, 0, 0);
  return canvas;
}

async function readVisiblePrice(tabId, url, region, api = chrome) {
  if (!await api.permissions.contains(visualPermission)) {
    throw new Error("Ative a leitura visual na aba da extensão para tentar pelo preço que aparece na tela.");
  }
  const dataUrl = api.captureProduct
    ? await api.captureProduct(tabId, url) : await captureVisibleProduct(api, tabId, url);
  if (!dataUrl) return null;
  const bitmap = await createImageBitmap(await (await fetch(dataUrl)).blob());
  let masks;
  try {
    masks = [3, 2].map(scale => priceMask(bitmap, region, scale));
  } finally {
    bitmap.close();
  }
  if (masks.some(mask => !mask)) return null;

  const runtimeUrl = file => new URL("ocr/" + file, location.href).href;
  const worker = await Tesseract.createWorker("eng", 1, {
    workerPath: runtimeUrl("worker.min.js"), corePath: runtimeUrl("tesseract-core-lstm.wasm.js"),
    langPath: runtimeUrl(""), workerBlobURL: false, cacheMethod: "none", gzip: false,
  });
  try {
    await worker.setParameters({tessedit_pageseg_mode: "7",
      tessedit_char_whitelist: "R$0123456789,.-% "});
    const readings = [];
    for (const mask of masks) {
      const {data} = await worker.recognize(mask);
      // Currency symbols lower OCR confidence even when both readings agree.
      // Acceptance below requires a complete amount and agreement at two scales.
      readings.push(visualOffer(data.text, region));
    }
    const [first, second] = readings;
    if (!first || !second || first.current !== second.current ||
        first.starting !== second.starting) return null;
    return first;
  } finally {
    await worker.terminate();
  }
}

async function captureVisibleProduct(api, tabId, url) {
  const before = await api.tabs.get(tabId);
  if (!before.active || before.url !== url || !productHosts.has(new URL(url).hostname)) {
    throw new Error("Deixe a aba do anúncio ativa durante a leitura.");
  }
  const data = await api.tabs.captureVisibleTab(before.windowId, {format: "png"});
  const after = await api.tabs.get(tabId);
  return after.active && after.url === url ? data : null;
}
