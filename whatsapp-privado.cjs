"use strict";

const menu = "O que você quer fazer com o link da Shopee?\n\n1 - Arte para Story\n2 - Modelo de oferta para o grupo\n\nResponda com 1 ou 2.";
const askLink = "Agora mande o link da Shopee. Pode colar junto com a mensagem.";
const unavailable = "Não consegui concluir o pedido. Confira a extensão no Chrome e tente novamente.";
const sessionTime = 15 * 60 * 1000;
const shopHosts = new Set(["shopee.com.br", "www.shopee.com.br", "m.shopee.com.br",
  "s.shopee.com.br", "shope.ee", "br.shp.ee"]);

async function localRequest(route, data) {
  const timeout = route === "shopee" ? 120000 : route === "modelo" ? 35000 : 4000;
  const response = await fetch("http://127.0.0.1:8768/whatsapp/" + route, {
    method: "POST", redirect: "error", signal: AbortSignal.timeout(timeout),
    headers: {Authorization: "Bearer " + process.env.ACHADINHOS_FILA_CHAVE, "Content-Type": "application/json"},
    body: JSON.stringify(data),
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.erro);
  return result;
}

async function isAllowed(telefone) {
  return (await localRequest("acesso", {telefone})).autorizado === true;
}

function extractLink(text) {
  for (const match of text.matchAll(/https:\/\/[^\s<>"\x60]+/gi)) {
    const link = match[0].replace(/[)>\]}.,!?;]+$/, "");
    try {
      const url = new URL(link);
      if (link.length <= 4000 && /^https:\/\/[^/]+\//i.test(link) && !link.includes("\\") &&
          shopHosts.has(url.hostname) && !url.username && !url.password && !url.port &&
          url.pathname !== "/") return link;
    } catch {
      continue;
    }
  }
  return null;
}

async function senderNumber(client, chat) {
  const direct = /^(\d+)@c\.us$/.exec(chat);
  if (direct) return direct[1];
  if (!/^\d+@lid$/.test(chat)) return null;
  const [resolved] = await client.getContactLidAndPhone([chat]);
  return /^(\d+)@c\.us$/.exec(resolved?.pn || "")?.[1] || null;
}

function startPrivate(client, submit, browserConnected, allowed = isAllowed, emit = () => {}) {
  const sessions = new Map();
  const processing = new Map();
  const seen = new Set();
  const cleanup = setInterval(() => {
    for (const [chat, pending] of sessions) {
      if (pending.expires <= Date.now()) sessions.delete(chat);
    }
  }, sessionTime);
  cleanup.unref();

  async function handle(chat, text) {
    const phone = await senderNumber(client, chat);
    if (!phone || !await allowed(phone)) {
      sessions.delete(chat);
      return;
    }
    const send = body => client.sendMessage(chat, body, {sendSeen: false, linkPreview: false});
    const link = extractLink(text);
    const previous = sessions.get(chat);
    const pending = previous?.expires > Date.now() ? previous : undefined;
    const remember = (url, kind) => sessions.set(chat, {link: url, kind, expires: Date.now() + sessionTime});
    const choice = /^(1|2)[.)]?$/.exec(text)?.[1];
    const artCommand = /^\/arte(?:\s|$)/i.test(text);
    if (artCommand && /^\/arte(?:\s+ping)?$/i.test(text)) {
      await send(browserConnected() ? "Serviço de artes disponível. Envie um link da Shopee para abrir o menu." :
        "A extensão de artes está desconectada. Conecte no Chrome e tente novamente.");
      return;
    }

    let kind;
    let selectedLink;
    if (artCommand) {
      kind = "story";
      selectedLink = link;
    } else if (choice && pending) {
      kind = choice === "1" ? "story" : "modelo";
      selectedLink = pending.link;
    } else if (link && pending?.kind) {
      kind = pending.kind;
      selectedLink = link;
    }
    if (kind) {
      if (!selectedLink) {
        remember(null, kind);
        await send(askLink);
        return;
      }
      const result = submit({kind, chat, phone, link: selectedLink});
      if (result.accepted) sessions.delete(chat);
      await send(result.message);
      return;
    }
    if (pending?.kind) {
      await send(askLink);
      return;
    }
    remember(link || pending?.link, null);
    await send(pending?.link && !link ? "Responda com 1 para Story ou 2 para o modelo de oferta." : menu);
  }

  const listener = message => {
    const chat = message.from;
    const text = message.body?.trim();
    const id = message.id?._serialized;
    if (message.fromMe || message.author || !/^\d+@(?:c\.us|lid)$/.test(chat || "") ||
        !text || !id || seen.has(id)) return;
    seen.add(id);
    if (seen.size > 512) seen.delete(seen.values().next().value);
    const tail = (processing.get(chat) || Promise.resolve()).then(() => handle(chat, text)).catch(error => {
      console.error("Falha no atendimento privado do WhatsApp:", error.message);
      emit("privado_falhou");
    }).finally(() => {
      if (processing.get(chat) === tail) processing.delete(chat);
    });
    processing.set(chat, tail);
    return tail;
  };
  client.on("message", listener);
  return () => {
    clearInterval(cleanup);
    client.off("message", listener);
  };
}

module.exports = {startPrivate, localRequest, isAllowed, unavailable};
