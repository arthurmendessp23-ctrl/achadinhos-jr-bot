"use strict";

const whatsappStates = {
  parado: "Parado", iniciando: "Abrindo WhatsApp Web", qr: "Aguardando leitura do QR",
  sincronizando: "Sincronizando conversas", conectado: "Conectado",
  encerrando: "Encerrando", erro: "Conexão interrompida",
};
const levelLabels = {info: "Informação", aviso: "Aviso", erro: "Erro"};
const sourceLabels = {painel: "Painel", whatsapp: "WhatsApp", fila: "Fila", firestore: "Firestore"};
const eventTime = new Intl.DateTimeFormat("pt-BR", {dateStyle: "short", timeStyle: "medium"});
let needsActivation = false;
let runningAction = false;
let infoRequest = 0;
let logsRequest = 0;
let eventSignature;
let qrSignature;

function sessionUI(authorized) {
  painelAutenticado = authorized;
  el("admin-login").hidden = authorized;
  for (const id of ["panel-skip", "panel-sidebar", "panel-workspace"]) el(id).hidden = !authorized;
  if (authorized) {
    activeView = undefined;
    openView();
    void refresh();
  } else {
    ++infoRequest;
    ++logsRequest;
    eventSignature = undefined;
    el("events-export").disabled = true;
    drawQR(null);
    el("events-list").replaceChildren();
    for (const dialog of document.querySelectorAll("dialog[open]")) dialog.close();
  }
}

async function loadSession() {
  try {
    const status = await request("sessao");
    needsActivation = !status.ativado;
    el("admin-form").hidden = false;
    el("admin-activation").hidden = !needsActivation;
    el("admin-code").required = needsActivation;
    el("admin-password").autocomplete = needsActivation ? "new-password" : "current-password";
    el("admin-password").minLength = needsActivation ? 14 : 1;
    el("login-button").textContent = needsActivation ? "Ativar administrador" : "Entrar";
    el("login-help").textContent = needsActivation ?
      "Use o código de ativação local e crie uma senha com pelo menos 14 caracteres." :
      "Entre com a senha do administrador mestre.";
    sessionUI(status.autenticado);
  } catch {
    el("login-help").textContent = "Painel indisponível. Atualize a página para tentar novamente.";
  }
}

el("admin-form").addEventListener("submit", async event => {
  event.preventDefault();
  const button = event.submitter;
  button.disabled = true;
  el("login-feedback").textContent = "";
  try {
    await request("sessao/" + (needsActivation ? "ativar" : "entrar"),
      {senha: el("admin-password").value, codigo: el("admin-code").value.trim()});
    el("admin-form").reset();
    await loadSession();
  } catch (error) {
    el("login-feedback").textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

el("admin-logout").addEventListener("click", async () => {
  try {
    await request("sessao/sair", {});
    sessionUI(false);
    el("login-feedback").textContent = "Sessão encerrada.";
    el("admin-password").focus();
  } catch (error) {
    el("section-name").textContent = error.message;
  }
});
window.addEventListener("sessao-expirada", () => {
  sessionUI(false);
  el("login-feedback").textContent = "Sua sessão expirou. Entre novamente.";
});

function drawQR(matrix) {
  const signature = matrix?.join("") || "";
  if (signature === qrSignature) return;
  qrSignature = signature;
  const canvas = el("wa-qr");
  const context = canvas.getContext("2d");
  el("wa-pairing").hidden = !matrix;
  context.clearRect(0, 0, canvas.width, canvas.height);
  if (!matrix) return;
  const size = Math.floor(canvas.width / (matrix.length + 8));
  const inset = Math.floor((canvas.width - size * matrix.length) / 2);
  context.fillStyle = "#fff";
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.fillStyle = "#000";
  matrix.forEach((row, y) => [...row].forEach((value, x) => {
    if (value === "1") context.fillRect(inset + x * size, inset + y * size, size, size);
  }));
}

async function refreshWhatsApp() {
  const version = ++infoRequest;
  try {
    const state = await request("administracao/whatsapp");
    if (version !== infoRequest || activeView !== "administracao") return;
    const idle = state.estado === "parado" || state.estado === "erro";
    el("wa-state").textContent = whatsappStates[state.estado] || state.estado;
    el("wa-start").disabled = runningAction || !idle;
    el("wa-stop").disabled = runningAction || idle || state.estado === "encerrando";
    el("wa-help").textContent = state.estado === "conectado" ?
      (state.aviso || state.destinos + " destino(s) configurado(s). Gerencie o envio na Visão geral.") :
      "Ao conectar pelo painel, os envios automáticos ficam pausados.";
    drawQR(state.qr);
  } catch (error) {
    if (version === infoRequest) el("wa-feedback").textContent = error.message;
  }
}

async function refreshEvents() {
  const version = ++logsRequest;
  const filters = new URLSearchParams();
  if (el("events-level").value) filters.set("nivel", el("events-level").value);
  if (el("events-source").value) filters.set("origem", el("events-source").value);
  try {
    const {eventos} = await request("administracao/logs?" + filters);
    if (version !== logsRequest || activeView !== "administracao") return;
    const signature = JSON.stringify(eventos);
    if (signature === eventSignature) return;
    eventSignature = signature;
    el("events-export").disabled = !eventos.length;
    el("events-status").textContent = eventos.length ? `${eventos.length} evento(s) recente(s)` : "Nenhum evento com este filtro.";
    el("events-list").replaceChildren(...eventos.map(item => {
      const row = node("li", null, "directory-row");
      const content = node("div", null, "directory-details");
      const header = node("div", null, "event-head");
      const when = node("time", eventTime.format(new Date(item.hora)), "muted");
      when.dateTime = item.hora;
      header.append(node("span", levelLabels[item.nivel], "badge event-level " + item.nivel),
        node("strong", sourceLabels[item.origem] || item.origem), when);
      content.append(header, node("p", item.mensagem));
      row.append(content);
      return row;
    }));
  } catch (error) {
    if (version === logsRequest) {
      eventSignature = undefined;
      el("events-export").disabled = true;
      el("events-status").textContent = error.message;
    }
  }
}

async function changeConnection(actionName) {
  runningAction = true;
  el("wa-start").disabled = true;
  el("wa-stop").disabled = true;
  el("wa-feedback").textContent = "";
  try {
    await request("administracao/whatsapp/" + actionName, {});
  } catch (error) {
    el("wa-feedback").textContent = error.message;
  } finally {
    runningAction = false;
    await refreshWhatsApp();
  }
}

el("wa-start").addEventListener("click", () => void changeConnection("iniciar"));
el("wa-stop").addEventListener("click", () => void changeConnection("parar"));
el("events-export").addEventListener("click", () => {
  if (!eventSignature) return;
  const url = URL.createObjectURL(new Blob([eventSignature], {type: "application/json"}));
  const link = node("a");
  link.href = url;
  link.download = "achadinhos-eventos.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
el("events-level").addEventListener("change", () => void refreshEvents());
el("events-source").addEventListener("change", () => void refreshEvents());
function refreshAdmin() {
  if (painelAutenticado && activeView === "administracao") {
    void refreshWhatsApp();
    void refreshEvents();
  } else {
    drawQR(null);
  }
}
window.addEventListener("secao-alterada", refreshAdmin);
setInterval(refreshAdmin, 5000);
void loadSession();
