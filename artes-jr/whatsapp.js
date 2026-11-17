"use strict";

const waForm = el("wa-form");
const waKey = el("wa-key");
const waToggle = el("wa-toggle");
const waStatus = el("wa-status");
let connected = false;
let polling = false;

waKey.value = localStorage.getItem("achadinhos-arte-key") || "";

async function waRequest(route, key, body) {
  const headers = {Authorization: "Bearer " + key};
  if (body !== undefined) headers["Content-Type"] = body instanceof Blob ? body.type : "application/json";
  const response = await fetch("http://127.0.0.1:8772/" + route, {
    method: body === undefined ? "GET" : "POST", headers,
    body: body === undefined || body instanceof Blob ? body : JSON.stringify(body),
    cache: "no-store", redirect: "error", signal: AbortSignal.timeout(10000),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.erro || "O bot não recebeu a arte.");
  return data;
}

async function waOffer(link, type) {
  shopeeUrl(link);
  const tab = await chrome.tabs.create({url: link, active: true});
  let needsLogin = false;
  try {
    const story = type !== "modelo";
    const {offer, photo} = await readTab(tab.id, productId(link), 30000, story);
    if (!story) return {oferta: {nome: offer.title.slice(0, 500), atual: offer.current,
      antigo: offer.old, semCupom: offer.withoutCoupon, faixa: offer.starting, condicao: offer.condition}};
    const template = new Image();
    template.src = "template.png";
    await template.decode();
    const bitmap = await productPhoto(photo);
    try {
      const canvas = document.createElement("canvas");
      canvas.width = 1080;
      canvas.height = 1920;
      renderArt(canvas, template, bitmap, offer);
      return await png(canvas);
    } finally {
      bitmap.close();
    }
  } catch (error) {
    needsLogin = /login ou verificação/i.test(error.message);
    throw error;
  } finally {
    if (!needsLogin) await chrome.tabs.remove(tab.id).catch(() => {});
  }
}

async function pollWhatsApp(key) {
  while (connected) {
    try {
      const {tarefa} = await waRequest("tarefa", key);
      if (tarefa) {
        waStatus.textContent = tarefa.tipo === "modelo" ? "Montando o modelo da oferta…" : "Montando Story solicitado no WhatsApp…";
        let output;
        try {
          output = await waOffer(tarefa.link, tarefa.tipo);
        } catch (error) {
          output = {erro: String(error.message || "O anúncio não confirmou os dados.").slice(0, 350), repetir: true};
        }
        await waRequest("resultado/" + tarefa.id, key, output);
      }
      waStatus.textContent = "Conectado. Aguardando pedidos do WhatsApp.";
      await wait(2000);
    } catch (error) {
      if (error.message === "Confira a chave de artes.") {
        waStatus.textContent = "Confira a chave de artes exibida no terminal.";
        break;
      }
      waStatus.textContent = error.message === "Failed to fetch"
        ? "Aguardando o bot do WhatsApp. Deixe o terminal rodando em modo de envio."
        : error.message;
      await wait(3000);
    }
  }
}

waForm.addEventListener("submit", async event => {
  event.preventDefault();
  if (polling) {
    connected = false;
    waStatus.textContent = "Desconectando…";
    waToggle.disabled = true;
    return;
  }
  const key = waKey.value.trim();
  if (!/^[A-Za-z0-9_-]{43}$/.test(key)) {
    waStatus.textContent = "Cole a chave de artes exibida no terminal.";
    return;
  }
  localStorage.setItem("achadinhos-arte-key", key);
  connected = polling = true;
  waKey.readOnly = true;
  waToggle.textContent = "Desconectar";
  await pollWhatsApp(key);
  polling = connected = false;
  waKey.readOnly = false;
  waToggle.disabled = false;
  waToggle.textContent = "Conectar ao bot";
  if (waStatus.textContent === "Desconectando…") waStatus.textContent = "Desconectado.";
});
