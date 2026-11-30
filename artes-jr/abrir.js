"use strict";

importScripts("oferta.js", "transporte.js");

const alarmName = "receber-artes";
const configurationPage = chrome.runtime.getURL("index.html");
const offscreenPage = chrome.runtime.getURL("fundo.html");
const visualPermissionRequest = {origins: ["<all_urls>"]};
let polling;

chrome.action.onClicked.addListener(() => {
  chrome.tabs.create({url: configurationPage});
});

const channels = {
  story: {key: "chaveArtes", status: "statusArtes"},
  modelo: {key: "chaveDescricao", status: "statusDescricao"},
};

async function report(channel, state, message) {
  await chrome.storage.local.set({[channel.status]: {state, message}});
}

async function offscreenExists() {
  return (await chrome.runtime.getContexts({contextTypes: ["OFFSCREEN_DOCUMENT"],
    documentUrls: [offscreenPage]})).length > 0;
}

async function closeJob(job) {
  if (job.tab) await chrome.tabs.remove(job.tab).catch(() => {});
  if (await offscreenExists()) await chrome.offscreen.closeDocument();
  await chrome.storage.session.remove("arteEmAndamento");
}

async function poll() {
  const {arteEmAndamento: current} = await chrome.storage.session.get("arteEmAndamento");
  if (current) {
    if (Date.now() - current.started < 95000 && await offscreenExists()) return;
    await closeJob(current);
  }

  for (const channel of Object.values(channels)) {
    const key = (await chrome.storage.local.get(channel.key))[channel.key];
    if (key && await pollChannel(channel, key)) return;
  }
}

async function pollChannel(channel, chaveArtes) {
  let task;
  let job;
  try {
    ({tarefa: task} = await waRequest("tarefa", chaveArtes));
    if (!task) {
      const statusArtes = (await chrome.storage.local.get(channel.status))[channel.status];
      if (!statusArtes || ["aguardando", "invalida", "desconectada"].includes(statusArtes.state)) {
        await report(channel, "online", "Conectado em segundo plano. Aguardando pedidos do WhatsApp.");
      }
      return;
    }

    job = {id: task.id, kind: task.tipo, started: Date.now()};
    await chrome.storage.session.set({arteEmAndamento: job});
    if (!await offscreenExists()) {
      await chrome.offscreen.createDocument({url: "fundo.html", reasons: ["BLOBS", "WORKERS"],
        justification: "Montar a arte em canvas e fazer leitura visual com os workers da extensão."});
    }
    await report(channel, "processando", task.tipo === "modelo" ? "Montando o modelo de oferta…" : "Montando o Story…");
    const reply = await chrome.runtime.sendMessage({target: "arts-document", task, key: chaveArtes});
    if (!reply?.accepted) throw new Error("O documento de artes não recebeu o pedido.");
    return true;
  } catch (error) {
    if (task) {
      await deliverResult(task, chaveArtes, jsonResult({erro: "O Chrome não conseguiu iniciar a montagem.", repetir: true}))
        .catch(() => {});
    }
    if (job) await closeJob(job);
    if (error.status === 403) {
      await report(channel, "invalida", "Chave inválida. Copie a chave em Administração e conecte novamente.");
    } else {
      await report(channel, "aguardando", "Aguardando o bot local e a conexão com o WhatsApp.");
    }
  }
}

function checkIn() {
  if (!polling) polling = poll().finally(() => { polling = undefined; });
  return polling;
}

async function schedule(immediate) {
  const {chaveArtes, chaveDescricao} = await chrome.storage.local.get(["chaveArtes", "chaveDescricao"]);
  if (!chaveArtes && !chaveDescricao) {
    await chrome.alarms.clear(alarmName);
    return;
  }
  if (!await chrome.alarms.get(alarmName)) {
    await chrome.alarms.create(alarmName, {periodInMinutes: 0.5});
  }
  if (immediate) await checkIn();
}

async function configure(message) {
  const channel = channels[message.kind];
  if (!channel) throw new Error("Integração desconhecida.");
  if (!message.key) {
    await chrome.storage.local.remove([channel.key, channel.status]);
    await schedule(false);
    return;
  }
  if (!artsKeyPattern.test(message.key)) throw new Error("Cole a chave de artes do painel.");
  await chrome.storage.local.set({[channel.key]: message.key});
  await report(channel, "aguardando", "Verificando a conexão com o bot…");
  await schedule(false);
  void checkIn().catch(console.error);
}

async function captureProduct(id, url) {
  const tab = await chrome.tabs.get(id);
  if (tab.url !== url || !productHosts.has(new URL(url).hostname)) return null;
  const target = {tabId: id};
  await chrome.debugger.attach(target, "1.3");
  try {
    if ((await chrome.tabs.get(id)).url !== url) return null;
    const {data} = await chrome.debugger.sendCommand(target, "Page.captureScreenshot", {
      format: "png", fromSurface: true,
    });
    const after = await chrome.tabs.get(id);
    return after.url === url && data ? "data:image/png;base64," + data : null;
  } finally {
    await chrome.debugger.detach(target).catch(() => {});
  }
}

async function forJob(operation, data) {
  const {arteEmAndamento: job} = await chrome.storage.session.get("arteEmAndamento");
  if (!job) throw new Error("O pedido de arte expirou.");
  if (operation === "permissao-visual") return chrome.permissions.contains(visualPermissionRequest);
  if (operation === "abrir") {
    if (job.tab) throw new Error("Este pedido já tem uma aba.");
    shopeeUrl(data);
    const tab = await chrome.tabs.create({url: data, active: false});
    await chrome.storage.session.set({arteEmAndamento: {...job, tab: tab.id}});
    return {id: tab.id};
  }
  if (operation === "concluida") {
    if (job.id !== data.id) return;
    const channel = channels[job.kind];
    const chaveArtes = channel && (await chrome.storage.local.get(channel.key))[channel.key];
    if (chaveArtes) await report(channel, data.issue ? "erro" : "online",
      data.issue || "Resposta entregue ao bot. Aguardando novos pedidos.");
    await closeJob(job);
    if (chaveArtes) void checkIn().catch(console.error);
    return;
  }
  const id = typeof data === "number" ? data : data?.id;
  if (id !== job.tab) throw new Error("A aba não pertence a este pedido.");
  switch (operation) {
    case "aba":
      return chrome.tabs.get(id);
    case "leitura":
      return chrome.scripting.executeScript({target: {tabId: id}, files: ["pagina.js"]});
    case "zoom":
      await chrome.tabs.setZoomSettings(id, {mode: "automatic", scope: "per-tab"});
      return chrome.tabs.setZoom(id, data.attempt === 2 ? 0.9 : 1.1);
    case "captura":
      return captureProduct(id, data.url);
    case "verificacao":
      await chrome.tabs.update(id, {active: true});
      await chrome.storage.session.set({arteEmAndamento: {...job, tab: null}});
      return;
    default:
      throw new Error("Operação de artes desconhecida.");
  }
}

chrome.runtime.onMessage.addListener((message, sender, respond) => {
  if (message?.target !== "worker" || sender.id !== chrome.runtime.id) return false;
  let operation;
  if (sender.url === configurationPage && message.operation === "configurar") {
    operation = configure(message);
  } else if (sender.url === offscreenPage) {
    operation = forJob(message.operation, message.data);
  } else {
    return false;
  }
  operation.then(value => respond({ok: true, value}), error => respond({ok: false, error: error.message}));
  return true;
});

chrome.alarms.onAlarm.addListener(alarm => {
  if (alarm.name === alarmName) void checkIn().catch(console.error);
});
chrome.runtime.onStartup.addListener(() => { void schedule(true).catch(console.error); });
chrome.runtime.onInstalled.addListener(() => { void schedule(true).catch(console.error); });

void chrome.storage.local.setAccessLevel({accessLevel: "TRUSTED_CONTEXTS"}).catch(console.error);
void schedule(false).catch(console.error);
