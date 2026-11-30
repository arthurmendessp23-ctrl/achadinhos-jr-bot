"use strict";

const path = require("node:path");
const readline = require("node:readline");
const {setTimeout: wait} = require("node:timers/promises");
const {Client, LocalAuth} = require("whatsapp-web.js");
const qrcode = require("qrcode-terminal");
const QRCode = require("qrcode-terminal/vendor/QRCode");
const state = process.env.ACHADINHOS_ESTADO || __dirname;
const chromium = process.env.ACHADINHOS_CHROMIUM;

// stdout é reservado às respostas para o processo Python.
console.log = (...args) => console.error(...args);
const client = new Client({
  authStrategy: new LocalAuth({dataPath: path.join(state, ".sessao-whatsapp")}),
  webVersionCache: {type: "local", path: path.join(state, ".wwebjs_cache")},
  puppeteer: {
    headless: process.env.ACHADINHOS_WHATSAPP_VISIVEL !== "1",
    ...(chromium ? {executablePath: chromium, args: ["--no-sandbox"]} : {}),
  },
});
const reply = data => process.stdout.write(JSON.stringify(data) + "\n");
let stage = "abrindo o navegador do WhatsApp";
let lastProgress = -10;
let readySession = false;
const heartbeat = setInterval(() => console.error(`Aguardando WhatsApp Web: ${stage}…`), 20000);
heartbeat.unref();
console.error("Abrindo o WhatsApp Web…");
client.on("qr", code => {
  if (readySession) {
    console.error("A sessão do WhatsApp voltou a pedir pareamento. Reconecte pelo painel.");
    process.stdin.destroy();
    return;
  }
  stage = "aguardando o QR ser vinculado";
  console.error("No WhatsApp do chip, abra Aparelhos conectados e escaneie este QR.");
  if (process.env.ACHADINHOS_QR_PAINEL === "1") {
    const image = new QRCode(-1, qrcode.error);
    image.addData(code);
    image.make();
    reply({pareamento: "qr", qr: image.modules.map(row => row.map(Number).join(""))});
  } else {
    qrcode.generate(code, {small: true});
  }
});
client.on("authenticated", () => {
  stage = "sessão autenticada, sincronizando conversas";
  reply({pareamento: "sincronizando"});
  console.error("Sessão autenticada. Aguardando o WhatsApp sincronizar as conversas…");
});
client.on("loading_screen", percent => {
  stage = "carregando as conversas";
  if (Number.isFinite(percent) && (percent >= lastProgress + 10 || percent === 100 && lastProgress < 100)) {
    lastProgress = percent;
    console.error(`Sincronização do WhatsApp: ${percent}%.`);
  }
});
client.once("auth_failure", () => {
  reply({error: "Falha ao autenticar o WhatsApp Web."});
  process.exitCode = 1;
  void client.destroy().catch(() => {});
});
client.once("disconnected", reason => {
  reply({error: `WhatsApp Web desconectado (${reason || "motivo indisponível"}).`});
  process.exitCode = 1;
  process.stdin.destroy();
});

async function listChats() {
  for (let attempt = 1; ; attempt++) {
    try {
      return await client.getChats();
    } catch (error) {
      const transient = /reading ['"](?:Chat|getChats)['"]|Execution context was destroyed/i.test(error.message);
      if (!transient || attempt === 5) throw error;
      console.error(`A lista de conversas ainda está carregando. Tentativa ${attempt + 1}/5 em 3 segundos…`);
      await wait(3000);
    }
  }
}

async function inventory() {
  const self = client.info.wid._serialized;
  const account = await client.getContactLidAndPhone([self]).catch(() => []);
  const ids = new Set([self, account[0]?.pn, account[0]?.lid].filter(Boolean));
  const chats = await listChats();
  return chats.filter(chat => chat.isGroup && chat.id._serialized.endsWith("@g.us") &&
    chat.participants?.some(participant => ids.has(participant.id?._serialized || participant.id?.$1 || participant.id)))
    .map(chat => ({name: chat.name || "Grupo sem nome", id: chat.id._serialized}));
}

client.once("ready", async () => {
  let timer;
  try {
    stage = "procurando os grupos configurados";
    console.error("WhatsApp sincronizado. Procurando os grupos configurados…");
    const names = process.argv.slice(2);
    let joined = await inventory();
    const matches = names.map(name => joined.filter(chat => chat.name === name));
    const invalid = names.filter((_, index) => matches[index].length !== 1);
    const groups = invalid.length ? [] : matches.flat();
    const groupIssue = invalid.length ? `Confira os nomes em grupos.json e reinicie o bot: ${invalid.join(", ")}.` :
      groups.length ? null : "Nenhum destino de publicação configurado em grupos.json.";
    clearInterval(heartbeat);
    readySession = true;
    reply({inventario: joined});
    reply({groups, groupIssue});
    let refreshing = false;
    timer = setInterval(async () => {
      if (refreshing) return;
      refreshing = true;
      try {
        joined = await inventory();
        reply({inventario: joined});
      } catch (error) {
        console.error("Falha ao atualizar a lista de grupos:", error.message);
        reply({evento: "grupos_falharam"});
      } finally {
        refreshing = false;
      }
    }, 30000);
    timer.unref();
    try {
      require("./arte-whatsapp.cjs").start(client, evento => reply({evento}));
    } catch (error) {
      console.error("Integração /arte indisponível:", error.message);
    }

    const lines = readline.createInterface({input: process.stdin});
    for await (const line of lines) {
      try {
        const {group, body, invite, requestId} = JSON.parse(line);
        if (invite) {
          try {
            const info = await client.getInviteInfo(invite);
            const wid = info.id || info.gid || info.groupId;
            const id = typeof wid === "string" ? wid : wid?._serialized ||
              (wid?.user && wid?.server ? wid.user + "@" + wid.server : null);
            reply({inviteResult: requestId, id});
          } catch {
            reply({inviteResult: requestId, id: null});
          }
          continue;
        }
        if (!joined.some(item => item.id === group)) {
          throw new Error("Grupo fora da configuração ou a conta saiu do grupo.");
        }
        const sent = await client.sendMessage(group, body, {sendSeen: false, linkPreview: true});
        const id = sent?.id?._serialized;
        reply(id ? {id} : {error: "WhatsApp Web não retornou o ID."});
      } catch (error) {
        reply({error: error.message});
      }
    }
  } catch (error) {
    reply({error: `Falha ao preparar os grupos: ${error.message}`});
    process.exitCode = 1;
  } finally {
    clearInterval(timer);
    clearInterval(heartbeat);
    await client.destroy().catch(() => {});
  }
});
process.once("SIGTERM", async () => {
  await client.destroy().catch(() => {});
  process.exit(0);
});
client.initialize().catch(async error => {
  clearInterval(heartbeat);
  reply({error: `Falha ao iniciar o WhatsApp Web: ${error.message}`});
  process.exitCode = 1;
  if (client.pupBrowser) await client.destroy().catch(() => {});
});
