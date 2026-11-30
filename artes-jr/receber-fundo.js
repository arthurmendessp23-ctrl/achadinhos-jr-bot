"use strict";

async function browserCall(operation, data) {
  const response = await chrome.runtime.sendMessage({target: "worker", operation, data});
  if (!response?.ok) throw new Error(response?.error || "O Chrome perdeu a aba do anúncio.");
  return response.value;
}

const browserArts = {
  tabs: {get: id => browserCall("aba", id)},
  scripting: {executeScript: ({target}) => browserCall("leitura", target.tabId)},
  permissions: {contains: () => browserCall("permissao-visual")},
  captureProduct: (id, url) => browserCall("captura", {id, url}),
  runtime: chrome.runtime,
};

async function makeOutput(task) {
  shopeeUrl(task.link);
  const story = task.tipo !== "modelo";
  const attempt = task.tentativa || 1;
  const tab = await browserCall("abrir", task.link);
  try {
    if (attempt > 1) {
      await wait(850);
      await browserCall("zoom", {id: tab.id, attempt}).catch(() => {});
    }
    const {offer, photo} = await readTab(tab.id, expectedProducts(task.link), attempt === 1 ? 20000 : 27000,
      attempt > 1, {api: browserArts, requirePhoto: story});
    if (!story) {
      const condition = ["com cupom", "no Pix", "no app"].includes(offer.condition) ? offer.condition : "";
      return jsonResult({oferta: {
        nome: offer.title.slice(0, 500), atual: offer.current, antigo: offer.old,
        semCupom: offer.withoutCoupon, faixa: offer.starting, condicao: condition,
      }});
    }
    const bitmap = await productPhoto(photo);
    let template;
    try {
      const response = await fetch("template.png", {signal: AbortSignal.timeout(5000)});
      template = await createImageBitmap(await response.blob());
      const canvas = new OffscreenCanvas(1080, 1920);
      renderArt(canvas, template, bitmap, offer);
      return await canvas.convertToBlob({type: "image/png"});
    } finally {
      template?.close();
      bitmap.close();
    }
  } catch (error) {
    if (/login ou verificação/i.test(error.message)) await browserCall("verificacao", tab.id).catch(() => {});
    throw error;
  }
}

async function runTask(task, key) {
  let output;
  let issue;
  try {
    output = await makeOutput(task);
  } catch (error) {
    issue = String(error.message || "O anúncio não confirmou os dados.").slice(0, 500);
    const needsAction = /login ou verificação|produto diferente|ative a leitura visual/i.test(issue);
    output = jsonResult({erro: issue, repetir: !needsAction});
  }
  try {
    await deliverResult(task, key, output);
  } catch (error) {
    issue = error.message;
  } finally {
    await browserCall("concluida", {id: task.id, issue});
  }
}

let running = false;
chrome.runtime.onMessage.addListener((message, sender, respond) => {
  if (message.target !== "arts-document" || sender.id !== chrome.runtime.id || running) return false;
  running = true;
  respond({accepted: true});
  void runTask(message.task, message.key).catch(console.error);
  return false;
});
