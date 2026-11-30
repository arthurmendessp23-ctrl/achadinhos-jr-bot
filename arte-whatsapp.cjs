"use strict";

const crypto = require("node:crypto");
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const {MessageMedia} = require("whatsapp-web.js");
const {startPrivate, localRequest, isAllowed, unavailable} = require("./whatsapp-privado.cjs");

const host = process.env.ACHADINHOS_BIND || "127.0.0.1";
const port = 8772;
const maxAttempts = 3;
const genericFailure = "Não consegui concluir o pedido. Tente novamente em instantes.";
const png = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

function localKey(filename) {
  const state = process.env.ACHADINHOS_ESTADO || __dirname;
  fs.mkdirSync(state, {recursive: true});
  const file = path.join(state, filename);
  try {
    fs.writeFileSync(file, crypto.randomBytes(32).toString("base64url"),
      {flag: "wx", mode: 0o600});
  } catch (error) {
    if (error.code !== "EEXIST") throw error;
  }
  const value = fs.readFileSync(file, "utf8").trim();
  if (!/^[A-Za-z0-9_-]{43}$/.test(value)) throw new Error("Chave de integração inválida: " + filename);
  return value;
}

function start(client, emit = () => {}) {
  const key = localKey(".arte-chave");
  const authorizations = new Map([
    ["story", Buffer.from("Bearer " + key)],
    ["modelo", Buffer.from("Bearer " + localKey(".descricao-chave"))],
  ]);
  let job;
  const pending = [];
  const browserSeen = {};
  const backend = process.env.ACHADINHOS_SHOPEE_ATIVA === "1";
  const completedAttempts = new Map();
  const log = text => console.error("[/arte] " + text);
  const browserConnected = (kind = "story") => Date.now() - (browserSeen[kind] || 0) <= 105000;

  const notify = async (current, body) => {
    try {
      if (!await isAllowed(current.phone)) return;
      await client.sendMessage(current.chat, body, {sendSeen: false, linkPreview: false});
    } catch (error) {
      console.error("Falha ao responder /arte:", error.message);
    }
  };

  function arm(current, milliseconds, onTimeout) {
    clearTimeout(current.timer);
    current.timer = setTimeout(() => {
      if (job === current) onTimeout();
    }, milliseconds);
  }

  function nextJob() {
    if (job || !pending.length) return;
    job = pending.shift();
    if (backend) void runBackend(job);
    else waitForExtension(job, 0);
  }

  async function runBackend(current) {
    current.state = "backend";
    let result;
    try {
      result = await localRequest("shopee", {tipo: current.kind, telefone: current.phone, link: current.link});
    } catch {
      if (job !== current) return;
      log("A leitura pela API falhou.");
      if (browserConnected(current.kind)) waitForExtension(current, 0);
      else fail(current, "A API da Shopee não confirmou a oferta.", false);
      return;
    }
    try {
      if (job !== current || !await isAllowed(current.phone) || job !== current) return;
      const story = current.kind === "story";
      const message = story ? new MessageMedia("image/png", result.png, "achadinho-story.png") : result.mensagem;
      arm(current, 40000, () => {
        log("O WhatsApp não confirmou o envio a tempo.");
        finishJob(current);
      });
      const sent = await client.sendMessage(current.chat, message, {
        ...(story ? {caption: result.link} : {}), sendSeen: false, linkPreview: false,
      });
      if (!sent?.id?._serialized) throw new Error("Envio sem confirmação.");
      log("Resposta enviada pela integração da Shopee.");
      emit("arte_enviada");
    } catch {
      emit("arte_falhou");
      if (job === current) void notify(current, genericFailure);
    } finally {
      finishJob(current);
    }
  }

  function waitForExtension(current, delay) {
    current.state = "waiting";
    current.attemptId = null;
    current.readyAt = Date.now() + delay;
    arm(current, 85000, () => fail(current, "A extensão não buscou o pedido a tempo.", false));
  }

  function finishJob(current) {
    if (job !== current) return;
    clearTimeout(current.timer);
    job = undefined;
    nextJob();
  }

  function fail(current, reason, retryable) {
    if (job !== current) return;
    log("Falha na etapa de geração: " + reason);
    emit("arte_falhou");
    if (retryable && current.attempt < maxAttempts) {
      log("Repetindo automaticamente. Próxima tentativa: " + (current.attempt + 1) + "/" + maxAttempts + ".");
      waitForExtension(current, current.attempt * 1500);
      return;
    }
    finishJob(current);
    const message = /login ou verificação/i.test(reason) ?
      "A Shopee pediu login ou verificação. Conclua na aba do anúncio no Chrome e mande o link novamente." : genericFailure;
    void notify(current, message);
  }

  function submit(request) {
    if (job?.phone === request.phone || pending.some(item => item.phone === request.phone)) {
      return {message: "Você já tem um pedido em andamento. Aguarde a resposta."};
    }
    if ((!backend && !browserConnected(request.kind)) || pending.length >= 20) return {message: unavailable};
    const queued = Boolean(job);
    pending.push({...request, attempt: 0});
    nextJob();
    return {accepted: true, message: queued ? "Recebi o link. Seu pedido entrou na fila." :
      request.kind === "story" ? "Vou montar a arte do produto." : "Vou montar o modelo da oferta."};
  }

  async function receive(req, res) {
    const answer = (status, data) => {
      res.writeHead(status, {"Content-Type": "application/json", "Cache-Control": "no-store"});
      res.end(JSON.stringify(data));
    };
    const supplied = Buffer.from(req.headers.authorization || "");
    const kind = [...authorizations].find(([, expected]) =>
      supplied.length === expected.length && crypto.timingSafeEqual(supplied, expected))?.[0];
    if (req.headers.host !== "127.0.0.1:" + port || !kind) {
      answer(403, {erro: "Confira a chave desta integração."});
      return;
    }
    if (req.method === "GET" && req.url === "/tarefa") {
      if (!browserConnected(kind)) log(kind === "story" ? "Extensão de Story conectada." : "Extensão de descrição conectada.");
      browserSeen[kind] = Date.now();
      emit(kind === "story" ? "arte_extensao_ativa" : "descricao_extensao_ativa");
      if (!job || job.kind !== kind || job.state !== "waiting" || Date.now() < job.readyAt) {
        answer(200, {tarefa: null});
        return;
      }
      const current = job;
      current.state = "reading";
      current.attempt++;
      current.attemptId = crypto.randomUUID();
      arm(current, 85000, () => fail(current, "A extensão não entregou a tentativa a tempo.", true));
      log("Tentativa " + current.attempt + "/" + maxAttempts + ". A extensão pegou o pedido.");
      answer(200, {tarefa: {id: current.attemptId, link: current.link, tipo: current.kind,
        tentativa: current.attempt, limite: maxAttempts}});
      return;
    }
    const attemptId = req.url?.match(/^\/resultado\/([a-f0-9-]{36})$/)?.[1];
    const current = job;
    if (req.method === "POST" && completedAttempts.get(attemptId) === kind) {
      req.resume();
      answer(200, {ok: true});
      return;
    }
    if (req.method !== "POST" || !attemptId || !current || current.state !== "reading" ||
        attemptId !== current.attemptId || current.kind !== kind) {
      answer(404, {erro: "Tentativa expirada."});
      return;
    }
    const type = req.headers["content-type"]?.split(";")[0].trim().toLowerCase();
    const detail = type === "application/json" || type === "text/plain";
    const expectsStory = current.kind === "story";
    const max = type === "image/png" && expectsStory ? 8 * 1024 * 1024 : detail ? 8192 : 0;
    const length = req.headers["content-length"];
    if (!max || (length !== undefined && (!/^\d+$/.test(length) || Number(length) < 1 || Number(length) > max))) {
      req.resume();
      answer(400, {erro: expectsStory ? "Envie a arte em PNG." : "Envie a descrição em JSON."});
      fail(current, expectsStory ? "Formato ou tamanho do Story inválido." :
        "A descrição chegou em formato inválido. Confira a versão da extensão.", false);
      return;
    }
    current.state = "uploading";
    const chunks = [];
    let size = 0;
    try {
      for await (const chunk of req) {
        size += chunk.length;
        if (size > max) throw new Error("Resultado excedeu o tamanho permitido.");
        chunks.push(chunk);
      }
      if (job !== current || current.attemptId !== attemptId) {
        answer(404, {erro: "Tentativa expirada."});
        return;
      }
      if (!size) throw new Error("Resultado vazio.");
      const data = Buffer.concat(chunks);
      if (type === "image/png" && (size < 24 || !data.subarray(0, 8).equals(png) ||
          data.toString("ascii", 12, 16) !== "IHDR" || data.readUInt32BE(16) !== 1080 ||
          data.readUInt32BE(20) !== 1920)) throw new Error("PNG de Story inválido.");
      const result = type === "application/json" ? JSON.parse(data.toString("utf8")) :
        detail ? {erro: data.toString("utf8"), repetir: true} : null;
      const issue = typeof result?.erro === "string" ? result : null;
      if (detail && !issue && (expectsStory || !result?.oferta || typeof result.oferta !== "object")) {
        throw new Error("Resultado inválido.");
      }
      completedAttempts.set(attemptId, kind);
      if (completedAttempts.size > 128) completedAttempts.delete(completedAttempts.keys().next().value);
      current.state = "sending";
      clearTimeout(current.timer);
      answer(200, {ok: true});
      if (issue) {
        fail(current, issue.erro.replace(/\s+/g, " ").slice(0, 500), issue.repetir !== false);
      } else {
        try {
          arm(current, 40000, () => {
            log("O WhatsApp não confirmou o envio a tempo. A resposta não será reenviada automaticamente.");
            finishJob(current);
            void notify(current, genericFailure);
          });
          const message = expectsStory ?
            new MessageMedia("image/png", data.toString("base64"), "achadinho-story.png", data.length) :
            (await localRequest("modelo", {telefone: current.phone, link: current.link, oferta: result.oferta})).mensagem;
          if (job !== current || !await isAllowed(current.phone) || job !== current) return;
          const sent = await client.sendMessage(current.chat, message, {
            ...(expectsStory ? {caption: current.link} : {}), sendSeen: false, linkPreview: false,
          });
          if (!sent?.id?._serialized) throw new Error("O WhatsApp não confirmou o envio.");
          log(job === current ? "Resposta enviada." : "O WhatsApp confirmou o envio após o tempo limite.");
          emit("arte_enviada");
        } catch (error) {
          log("Falha ao enviar a resposta no WhatsApp: " + error.message);
          emit("arte_falhou");
          if (job === current) void notify(current, genericFailure);
        }
      }
    } catch (error) {
      if (!res.headersSent && !res.destroyed) answer(400, {erro: error.message});
      if (job === current && current.attemptId === attemptId && current.state === "uploading") {
        fail(current, "Falha na entrega do resultado: " + error.message, true);
      }
    } finally {
      if (current.attemptId === attemptId && current.state === "sending") finishJob(current);
    }
  }

  const server = http.createServer({requestTimeout: 15000, headersTimeout: 10000}, (req, res) => {
    void receive(req, res).catch(error => {
      console.error("Falha na integração de artes:", error.message);
      if (!res.headersSent && !res.destroyed) res.writeHead(500).end();
    });
  });
  const stopPrivate = startPrivate(client, submit, () => backend || browserConnected(), isAllowed, emit);
  server.on("error", error => {
    console.error("Integração /arte indisponível:", error.message);
    emit("arte_indisponivel");
  });
  server.listen(port, host, () => {
    emit("arte_pronta");
    if (process.env.ACHADINHOS_OCULTAR_CHAVES !== "1") {
      console.error("Chave de artes para conectar a extensão: " + key);
    }
    log("Ativo para mensagens privadas. Aguardando extensão.");
  });
  server.unref();
  client.once("disconnected", () => {
    stopPrivate();
    if (job) clearTimeout(job.timer);
    job = undefined;
    pending.length = 0;
    server.close();
  });
}

module.exports = {start};
