"use strict";

const form = document.querySelector("#form");
const field = document.querySelector("#key");
const button = document.querySelector("#toggle");
const status = document.querySelector("#status");
let connected = false;
let running = false;

async function call(path, key, data) {
  const response = await fetch("http://127.0.0.1:8768/" + path, {
    method: "POST",
    headers: {Authorization: "Bearer " + key, "Content-Type": "application/json"},
    body: JSON.stringify(data ?? {}),
    signal: AbortSignal.timeout(7000),
    redirect: "error",
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.erro || "A fila local não respondeu.");
  return result;
}

async function readTask(tarefa) {
  let tab;
  try {
    shopeeUrl(tarefa.link);
    // Alguns anúncios só renderizam o preço se a aba já estiver ativa ao carregar.
    tab = await chrome.tabs.create({url: tarefa.link, active: true});
    const expectedProduct = productId(tarefa.link);
    let reading;
    try {
      reading = await readTab(tab.id, expectedProduct, 30000);
    } catch (error) {
      if (!(error instanceof PriceReadTimeout)) throw error;
      const openTabs = await chrome.tabs.query({url: [...productHosts].map(host => `https://${host}/*`)});
      const loaded = openTabs.find(candidate => candidate.id !== tab.id &&
        candidate.status === "complete" && candidate.url && productId(candidate.url) === error.product);
      if (!loaded) throw error;
      status.textContent = "Lendo a oferta " + tarefa.id + " na aba já aberta do mesmo produto…";
      await chrome.tabs.update(loaded.id, {active: true});
      reading = await readTab(loaded.id, error.product, 10000);
    }
    const {offer, product} = reading;
    return {oferta: {produto: product, nome: offer.title, atual: offer.current,
      antigo: offer.old, semCupom: offer.withoutCoupon, faixa: offer.starting,
      condicao: offer.condition}};
  } catch (error) {
    return {erro: error.message};
  } finally {
    if (tab) await chrome.tabs.remove(tab.id).catch(() => {});
  }
}

async function run(key) {
  if (running) return;
  running = true;
  try {
    while (connected) {
      try {
        const {tarefa} = await call("ler", key);
        if (tarefa) {
          status.textContent = "Lendo oferta " + tarefa.id + " na Shopee…";
          const result = await readTask(tarefa);
          try {
            await call("resultado", key, {...result, id: tarefa.id, lease: tarefa.lease});
          } catch (error) {
            throw new Error("Falha ao entregar o resultado da oferta " + tarefa.id + " ao bot: " + error.message);
          }
          status.textContent = result.erro ?
            "Oferta " + tarefa.id + " em revisão. " + result.erro :
            "Oferta " + tarefa.id + " lida e devolvida à fila.";
          await wait(2000);
        } else {
          status.textContent = "Conectado. Aguardando links na fila.";
          await wait(3000);
        }
      } catch (error) {
        status.textContent = error.message === "Failed to fetch" ?
          "Aguardando o bot local. Confira se o terminal continua aberto." : error.message;
        await wait(5000);
      }
    }
  } finally {
    running = false;
    button.disabled = false;
    field.readOnly = false;
    button.textContent = "Conectar";
    status.textContent = "Desconectado.";
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  if (running) {
    connected = false;
    button.disabled = true;
    return;
  }
  connected = true;
  field.readOnly = true;
  button.textContent = "Desconectar";
  void run(field.value.trim());
});
