"use strict";
const el = id => document.getElementById(id);
const labels = {
  pendente: "Pendente", lendo: "Lendo anúncio", pronta: "Pronta",
  revisao: "Revisar leitura", concluida: "Processada", verificar: "Verificar envio",
  enviada: "Enviada", duplicada: "Já enviada",
};
const modes = {previa: "Modo prévia", conectando: "Conectando ao WhatsApp", enviando: "Envio automático ativo",
  sem_destinos: "WhatsApp conectado"};
const money = new Intl.NumberFormat("pt-BR", {style: "currency", currency: "BRL"});
let offers = [];
let signature = "";
let manualId;
let savingAuto = false;
let refreshVersion = 0;
let editingLimit = false;
let savingLimit = false;

function updateLimitInput() {
  const limited = el("limit-mode").value === "count";
  el("quantity-label").hidden = !limited;
  const quantity = el("limit-quantity");
  quantity.hidden = !limited;
  quantity.disabled = !limited;
  quantity.required = limited;
}

function showLimit(limit) {
  if (!savingLimit) el("limit-fields").disabled = false;
  if (!editingLimit && !savingLimit) {
    el("limit-mode").value = limit.quantidade === null ? "all" : "count";
    if (limit.quantidade !== null) el("limit-quantity").value = limit.quantidade;
    updateLimitInput();
  }
  el("limit-status").textContent = limit.restantes === null ? "" :
    limit.restantes === 0 ? "Limite atingido. Salve outra quantidade para continuar." :
    `${limit.restantes} de ${limit.quantidade} oferta(s) ainda podem iniciar neste lote.`;
}

function showAutoStatus(enabled, mode, remaining) {
  el("auto-send").checked = enabled;
  el("auto-send").disabled = false;
  el("mode").textContent = mode === "enviando" && !enabled ? "Envio pausado" :
    mode === "enviando" && remaining === 0 ? "Limite atingido" : modes[mode] || mode;
  el("mode").dataset.state = mode === "enviando" && (!enabled || remaining === 0) ? "pausado" : mode;
  el("auto-status").textContent = !enabled ? "Ofertas prontas ficam na fila. Um envio já iniciado pode terminar." :
    mode === "previa" ? "Configuração salva. Para enviar, inicie o bot com --enviar." :
    mode === "conectando" ? "Os envios começam quando o WhatsApp conectar." :
    mode === "sem_destinos" ? "Confira os destinos na seção Grupos." :
    remaining === 0 ? "As próximas ofertas ficam na fila." :
      "Ofertas prontas seguem automaticamente para os grupos.";
}

function node(tag, text, css) {
  const element = document.createElement(tag);
  if (text != null) element.textContent = text;
  if (css) element.className = css;
  return element;
}

async function request(path, data) {
  const response = await fetch("/painel/" + path, data === undefined ? {cache: "no-store"} : {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data),
  });
  const result = await response.json();
  if (response.status === 401 && painelAutenticado) window.dispatchEvent(new Event("sessao-expirada"));
  if (!response.ok) throw new Error(result.erro);
  return result;
}

function action(text, callback) {
  const button = node("button", text, "secondary");
  button.type = "button";
  button.addEventListener("click", async () => {
    button.disabled = true;
    try {
      await callback();
    } catch (error) {
      el("feedback").textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
  return button;
}

function render() {
  const filtered = offers.filter(item => !el("filter").value || el("filter").value === item.estado);
  const container = el("rows");
  container.replaceChildren();
  if (!filtered.length) container.append(node("p", "Nenhuma oferta nesta lista.", "empty"));
  for (const item of filtered) {
    const row = node("article", null, "offer");
    const head = node("div", null, "offer-head");
    head.append(node("h3", "#" + item.id + " · " + (item.nome || "Link da Shopee")),
      node("span", labels[item.estado] || item.estado, "badge " + item.estado));
    const anchor = node("a", item.link);
    if (/^https:\/\//i.test(item.link)) {
      anchor.href = item.link;
      anchor.target = "_blank";
      anchor.rel = "noopener noreferrer";
    }
    row.append(head, anchor);
    if (item.preco) row.append(node("p", money.format(Number(item.preco))));
    if (item.erro) row.append(node("p", item.erro, "muted"));
    if (item.envios.length) {
      const list = node("ul");
      for (const send of item.envios) {
        list.append(node("li", send.grupo + " · " + (labels[send.estado] || send.estado) +
          (send.erro ? " — " + send.erro : "")));
      }
      row.append(list);
    }
    const buttons = node("div", null, "actions");
    if (item.tem_previa) buttons.append(action("Ver prévia", async () => {
      const data = await request("previa", {id: item.id});
      el("message").textContent = data.mensagem;
      if (!el("preview").open) el("preview").showModal();
    }));
    if (item.estado === "revisao") buttons.append(action("Tentar leitura novamente", async () => {
      await request("tentar", {id: item.id});
      await refresh();
    }));
    if (item.estado === "revisao") buttons.append(action("Informar preço", () => {
      manualId = item.id;
      el("manual-form").reset();
      el("manual-name").value = item.nome || "";
      el("manual-feedback").textContent = "";
      el("manual").showModal();
    }));
    row.append(buttons);
    container.append(row);
  }
}

async function refresh() {
  const version = ++refreshVersion;
  try {
    const data = await request("fila");
    if (version !== refreshVersion) return;
    const counts = data.contagens;
    if (!savingAuto) showAutoStatus(data.envio_automatico, data.modo, data.limite_envio.restantes);
    showLimit(data.limite_envio);
    el("waiting").textContent = (counts.pendente || 0) + (counts.lendo || 0);
    el("ready").textContent = counts.pronta || 0;
    el("done").textContent = counts.concluida || 0;
    el("review").textContent = (counts.revisao || 0) + (counts.verificar || 0);
    const next = JSON.stringify(data.ofertas);
    if (signature !== next) {
      signature = next;
      offers = data.ofertas;
      render();
    }
  } catch {
    if (version !== refreshVersion || savingAuto) return;
    el("mode").textContent = "Bot indisponível";
    el("mode").dataset.state = "offline";
    el("auto-send").disabled = true;
    el("limit-fields").disabled = true;
    el("auto-status").textContent = "Aguardando o bot local.";
  }
}

el("auto-send").addEventListener("change", async event => {
  const checkbox = event.currentTarget;
  const enabled = checkbox.checked;
  checkbox.disabled = true;
  savingAuto = true;
  el("auto-status").textContent = "Salvando…";
  let errorMessage = "";
  try {
    await request("envio-automatico", {ativo: enabled});
  } catch (error) {
    checkbox.checked = !enabled;
    errorMessage = error.message;
  } finally {
    savingAuto = false;
    await refresh();
    if (errorMessage) el("auto-status").textContent = errorMessage;
  }
});

el("send-limit").addEventListener("input", () => { editingLimit = true; });
el("limit-mode").addEventListener("change", updateLimitInput);
el("send-limit").addEventListener("submit", async event => {
  event.preventDefault();
  savingLimit = true;
  el("limit-fields").disabled = true;
  el("limit-feedback").textContent = "Salvando…";
  try {
    await request("limite-envio", {quantidade: el("limit-mode").value === "all" ?
      null : el("limit-quantity").valueAsNumber});
    editingLimit = false;
    el("limit-feedback").textContent = "Quantidade salva.";
  } catch (error) {
    el("limit-feedback").textContent = error.message;
  } finally {
    savingLimit = false;
    await refresh();
  }
});

el("filter").append(new Option("Todos os estados", ""));
for (const state of ["pendente", "lendo", "pronta", "revisao", "concluida", "verificar"]) {
  el("filter").append(new Option(labels[state], state));
}
el("filter").addEventListener("change", render);
el("add").addEventListener("submit", async event => {
  event.preventDefault();
  const field = el("links");
  const input = field.value;
  const links = input.split(/\r?\n/).map(link => link.trim()).filter(Boolean);
  const button = event.submitter;
  button.disabled = true;
  try {
    const data = await request("adicionar", {links});
    if (field.value === input) field.value = "";
    el("feedback").textContent = data.adicionadas + " adicionada(s) · " + data.existentes + " já na fila";
    await refresh();
  } catch (error) {
    el("feedback").textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
el("manual-form").addEventListener("submit", async event => {
  event.preventDefault();
  const button = event.submitter;
  button.disabled = true;
  try {
    await request("manual", {id: manualId, nome: el("manual-name").value,
      preco: el("manual-price").value, a_partir: el("manual-range").checked});
    el("manual").close();
    el("feedback").textContent = "Oferta pronta para envio.";
    await refresh();
  } catch (error) {
    el("manual-feedback").textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

async function poll() {
  if (painelAutenticado) await Promise.all([refresh(), activeView === "grupos" ? refreshGroups() : undefined]);
  setTimeout(poll, 3000);
}
let painelAutenticado = false;
let activeView;
let groupSignature;
let groupRequest = 0;
let contactRequest = 0;

function directoryRow(title, detail) {
  const row = node("li", null, "directory-row");
  const avatar = node("span", [...title.trim()][0]?.toLocaleUpperCase("pt-BR") || "•", "directory-avatar");
  avatar.setAttribute("aria-hidden", "true");
  const text = node("div", null, "directory-details");
  text.append(node("strong", title));
  if (detail) text.append(node("small", detail));
  row.append(avatar, text);
  return row;
}

async function refreshGroups() {
  const version = ++groupRequest;
  try {
    const data = await request("grupos");
    if (version !== groupRequest) return;
    const next = JSON.stringify(data);
    if (next === groupSignature) return;
    groupSignature = next;
    const live = Array.isArray(data.grupos);
    const groups = live ? data.grupos : data.configurados.map(name => ({name}));
    el("group-status").textContent = live ? (groups.length ?
      "A lista é atualizada enquanto o WhatsApp estiver conectado." : "Nenhum grupo encontrado nesta conta.") :
      data.modo === "previa" ? "Modo prévia. Inicie com --enviar para consultar os grupos da conta." :
        "Aguardando o WhatsApp conectar. A lista abaixo vem de grupos.json.";
    el("group-count").hidden = !live;
    el("group-count").textContent = groups.length === 1 ? "1 grupo" : groups.length + " grupos";
    el("group-alert").textContent = data.aviso || "";
    el("group-alert").hidden = !data.aviso;
    const destinations = new Set(data.destinos);
    const rows = [...groups].sort((a, b) => a.name.localeCompare(b.name, "pt-BR")).map(group => {
      const row = directoryRow(group.name);
      if (destinations.has(group.id)) row.append(node("span", "Destino de publicação", "badge destination"));
      else if (!live) row.append(node("span", "Configurado", "badge"));
      return row;
    });
    el("group-list").replaceChildren(...rows);
  } catch {
    if (version !== groupRequest) return;
    groupSignature = undefined;
    el("group-status").textContent = "Não foi possível atualizar os grupos agora.";
  }
}

function displayContacts(contacts) {
  el("contact-count").hidden = false;
  el("contact-count").textContent = contacts.length;
  const rows = contacts.map(contact => {
    const phone = "+" + contact.telefone;
    const display = contact.nome || phone;
    const row = directoryRow(display, contact.nome ? phone : "");
    const remove = node("button", "Remover", "secondary");
    remove.type = "button";
    remove.setAttribute("aria-label", "Remover acesso de " + display);
    remove.addEventListener("click", () => saveContact("whitelist/remover", {telefone: contact.telefone}, remove));
    row.append(remove);
    return row;
  });
  if (!rows.length) rows.push(node("li", "Nenhum contato autorizado. O bot fica em silêncio no privado.", "empty"));
  el("contact-list").replaceChildren(...rows);
}

async function refreshContacts() {
  const version = ++contactRequest;
  try {
    const data = await request("whitelist");
    if (version === contactRequest) displayContacts(data.contatos);
  } catch {
    if (version === contactRequest) el("access-feedback").textContent = "Não foi possível consultar os acessos agora.";
  }
}

async function saveContact(route, info, button) {
  const feedback = el("access-feedback");
  button.disabled = true;
  ++contactRequest;
  try {
    await request(route, info);
    const adding = route === "whitelist";
    if (adding) el("whitelist-form").reset();
    feedback.textContent = adding ? "Contato autorizado." : "Acesso removido.";
    await refreshContacts();
  } catch (error) {
    feedback.textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

function openView() {
  if (!painelAutenticado) return;
  const links = [...document.querySelectorAll("[data-view]")];
  const selected = links.find(link => link.hash === location.hash) || links[0];
  if (selected.dataset.view === activeView) return;
  activeView = selected.dataset.view;
  for (const link of links) {
    el(link.dataset.view).hidden = link !== selected;
    if (link === selected) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  el("section-name").textContent = selected.textContent.trim();
  if (activeView === "grupos") void refreshGroups();
  if (activeView === "whitelist") void refreshContacts();
  window.dispatchEvent(new Event("secao-alterada"));
}

el("whitelist-form").addEventListener("submit", event => {
  event.preventDefault();
  void saveContact("whitelist", {nome: el("contact-name").value, telefone: el("contact-phone").value}, event.submitter);
});
window.addEventListener("hashchange", openView);
openView();
void poll();
