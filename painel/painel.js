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
let nextAutomatic = 0;
let queueGroup;
let discoveryGroup;
let editingSchedule = false;
let savingSchedule = false;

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

function showAutoStatus(enabled, mode, remaining, withinSchedule, discovery) {
  el("auto-send").checked = enabled;
  el("auto-send").disabled = false;
  const active = discovery || (enabled && remaining !== 0);
  el("mode").textContent = mode === "enviando" && !withinSchedule ? "Fora do horário" :
    mode === "enviando" && !active ? (enabled ? "Limite atingido" : "Envio pausado") : modes[mode] || mode;
  el("mode").dataset.state = mode === "enviando" && (!active || !withinSchedule) ? "pausado" : mode;
  el("auto-status").textContent = !enabled ? "Ofertas prontas ficam na fila. Um envio já iniciado pode terminar." :
    mode === "previa" ? "Configuração salva. Para enviar, inicie o bot com --enviar." :
    mode === "conectando" ? "Os envios começam quando o WhatsApp conectar." :
    mode === "sem_destinos" ? "Confira os destinos na seção Grupos." :
    remaining === 0 ? "As próximas ofertas ficam na fila." :
    !withinSchedule ? "As ofertas ficam na fila até o próximo horário de publicação." :
      "Ofertas prontas seguem automaticamente para os grupos.";
}

function node(tag, text, css) {
  const element = document.createElement(tag);
  if (text != null) element.textContent = text;
  if (css) element.className = css;
  return element;
}

function showCountdown() {
  const seconds = Math.max(0, Math.ceil(nextAutomatic - Date.now() / 1000));
  const countdown = el("send-countdown");
  countdown.hidden = !seconds;
  if (seconds) countdown.textContent = "Intervalo automático · " +
    Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
}

setInterval(showCountdown, 1000);

async function request(path, data) {
  if (data !== undefined) {
    const group = path === "garimpo-automatico" ? discoveryGroup :
      path.startsWith("garimpo/") ? scoutProfileData?.grupo :
      ["adicionar", "enviar-agora", "previa", "tentar", "manual", "oferta-nicho"].includes(path) ? queueGroup : undefined;
    if (group) data = {...data, grupo: group.id};
  }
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

function render(lane = "manual") {
  const discovery = lane === "automatica";
  const filter = el(discovery ? "discovery-filter" : "filter").value;
  const filtered = offers.filter(item => (item.fila || "manual") === lane && (!filter || filter === item.estado));
  const container = el(discovery ? "discovery-rows" : "rows");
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
    if (item.nicho) row.append(node("p", "Nicho · " + item.nicho, "muted"));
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
    const niches = queueGroup?.nichos || [];
    const mismatch = item.nicho_id && niches.length && !niches.some(niche => niche.id === item.nicho_id);
    if (mismatch && item.estado === "pronta") {
      row.append(node("p", "Este nicho está fora das regras do grupo ativo.", "notice"));
      if (!discovery && !item.envios.length && !item.envio_imediato) {
        const picker = node("select");
        picker.setAttribute("aria-label", "Corrigir nicho da oferta " + item.id);
        picker.append(...niches.map(niche => new Option(niche.nome, niche.id)));
        buttons.append(picker, action("Corrigir nicho", async () => {
          const status = el("queue-feedback");
          try {
            await request("oferta-nicho", {id: item.id, nicho: picker.value});
            status.textContent = "Nicho atualizado.";
            await refresh();
          } catch (error) {
            status.textContent = error.message;
          }
        }));
      }
    }
    if (!discovery && item.estado === "pronta") {
      const send = action(item.envio_imediato ? "Envio solicitado" : "Enviar agora", async () => {
        const status = el("queue-feedback");
        try {
          await request("enviar-agora", {id: item.id});
          status.textContent = "Oferta #" + item.id + " priorizada para o grupo ativo.";
          await refresh();
        } catch (error) {
          status.textContent = error.message;
        }
      });
      send.classList.remove("secondary");
      send.disabled = Boolean(item.envio_imediato || mismatch);
      buttons.append(send);
    }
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
    if (queueGroup?.id !== data.grupo?.id) {
      el("add").reset();
      el("feedback").textContent = "";
      el("queue-feedback").textContent = "";
      if (el("preview").open) el("preview").close();
      if (el("manual").open) el("manual").close();
    }
    const picker = el("queue-niche");
    const choices = data.grupo?.nichos || [];
    if (JSON.stringify(queueGroup?.nichos) !== JSON.stringify(data.grupo?.nichos) ||
        queueGroup?.id !== data.grupo?.id) {
      const previous = queueGroup?.id === data.grupo?.id ? picker.value : "";
      picker.replaceChildren(...choices.map(item => new Option(item.nome, item.id)));
      if (choices.some(item => item.id === previous)) picker.value = previous;
    }
    queueGroup = data.grupo;
    el("queue-group").textContent = queueGroup ? "Grupo ativo · " + queueGroup.nome : "Selecione um grupo na aba Grupos.";
    picker.disabled = !queueGroup;
    el("add").querySelector("button").disabled = !queueGroup;
    const counts = data.contagens;
    nextAutomatic = data.proximo_envio || 0;
    showCountdown();
    if (!savingAuto) showAutoStatus(data.envio_automatico, data.modo, data.limite_envio.restantes,
      data.dentro_do_horario, data.garimpo_automatico);
    if (!savingSchedule) el("schedule-fields").disabled = false;
    if (!editingSchedule && !savingSchedule) {
      el("schedule-start").value = data.horario_envio?.inicio || "";
      el("schedule-end").value = data.horario_envio?.fim || "";
    }
    showLimit(data.limite_envio);
    el("waiting").textContent = (counts.pendente || 0) + (counts.lendo || 0);
    el("ready").textContent = counts.pronta || 0;
    el("done").textContent = counts.concluida || 0;
    el("review").textContent = (counts.revisao || 0) + (counts.verificar || 0);
    const next = JSON.stringify([data.grupo?.id, data.grupo?.nichos, data.ofertas]);
    if (signature !== next) {
      signature = next;
      offers = data.ofertas;
      render();
      render("automatica");
    }
  } catch {
    if (version !== refreshVersion || savingAuto) return;
    el("mode").textContent = "Bot indisponível";
    el("mode").dataset.state = "offline";
    el("auto-send").disabled = true;
    el("limit-fields").disabled = true;
    el("schedule-fields").disabled = true;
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

el("send-schedule").addEventListener("input", () => { editingSchedule = true; });
el("send-schedule").addEventListener("submit", async event => {
  event.preventDefault();
  const feedback = el("schedule-feedback");
  const times = {inicio: el("schedule-start").value, fim: el("schedule-end").value};
  savingSchedule = true;
  el("schedule-fields").disabled = true;
  feedback.textContent = "Salvando…";
  try {
    await request("horario-envio", times);
    editingSchedule = false;
    feedback.textContent = "Horário salvo.";
  } catch (error) {
    feedback.textContent = error.message;
  } finally {
    savingSchedule = false;
    await refresh();
  }
});

for (const [id, lane] of [["filter", "manual"], ["discovery-filter", "automatica"]]) {
  const filter = el(id);
  filter.append(new Option("Todos os estados", ""));
  for (const state of ["pendente", "lendo", "pronta", "revisao", "concluida", "verificar"]) {
    filter.append(new Option(labels[state], state));
  }
  filter.addEventListener("change", () => render(lane));
}
el("add").addEventListener("submit", async event => {
  event.preventDefault();
  const field = el("links");
  const input = field.value;
  const links = input.split(/\r?\n/).map(link => link.trim()).filter(Boolean);
  const button = event.submitter;
  button.disabled = true;
  try {
    const data = await request("adicionar", {links, nicho: el("queue-niche").value});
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
  if (painelAutenticado) await Promise.all([refresh(), activeView === "grupos" ? refreshGroups() : undefined,
    activeView === "garimpo" ? refreshScout() : undefined,
    activeView === "automaticas" ? refreshDiscovery() : undefined]);
  setTimeout(poll, 3000);
}
let painelAutenticado = false;
let activeView;
let groupSignature;
let groupRequest = 0;
let contactRequest = 0;
let scoutVersion = 0;
let discoveryVersion = 0;
let editingDiscovery = false;
let savingDiscovery = false;

const discoveryFields = {
  minimo: "discovery-min", maximo: "discovery-max", nota: "discovery-rating", comissao: "discovery-commission",
  nicho: "discovery-niche", ordem: "discovery-order",
};

async function refreshDiscovery() {
  const version = ++discoveryVersion;
  try {
    const data = await request("garimpo-automatico");
    if (version !== discoveryVersion) return;
    const switched = discoveryGroup?.id !== data.grupo?.id;
    if (switched) {
      editingDiscovery = false;
      el("discovery-form").reset();
      el("discovery-feedback").textContent = "";
    }
    discoveryGroup = data.grupo;
    el("discovery-group").textContent = discoveryGroup ? "Grupo ativo · " + discoveryGroup.nome :
      "Selecione um grupo na aba Grupos.";
    const picker = el("discovery-niche");
    if (switched || [...picker.options].map(option => option.value).join() !== data.nichos.map(item => item.id).join()) {
      const previous = switched ? "" : picker.value;
      picker.replaceChildren(...data.nichos.map(option => new Option(option.nome, option.id)));
      if (data.nichos.some(item => item.id === previous)) picker.value = previous;
      else if (data.nichos.some(item => item.id === "variedades")) picker.value = "variedades";
    }
    if (!editingDiscovery && !savingDiscovery) {
      el("discovery-enabled").checked = data.ativo;
      if (data.filtros) {
        for (const [field, id] of Object.entries(discoveryFields)) {
          if (data.filtros[field] != null) el(id).value = data.filtros[field];
        }
      }
    }
    const random = picker.value === "aleatorio";
    el("discovery-order").disabled = random;
    if (random) el("discovery-order").value = "aleatorio";
    el("discovery-fields").disabled = savingDiscovery || !data.disponivel || !discoveryGroup;
    const badge = el("discovery-state");
    badge.textContent = data.ativo ? "Ativo" : "Pausado";
    badge.classList.toggle("pronta", data.ativo);
    el("discovery-status").textContent = !discoveryGroup ? "" :
      !data.disponivel ? "Configure a API de Afiliados da Shopee." :
      data.erro ? data.erro :
      !data.ativo ? "Ative e salve para iniciar novas buscas e liberar os envios desta fila." :
      data.modo !== "enviando" ? "Aguardando conexão do WhatsApp para o grupo ativo." :
      (data.atualizado ? "Adicionadas pelo Garimpo: " + data.inseridas.toLocaleString("pt-BR") + "." :
        "Aguardando a primeira busca com estas configurações.");
  } catch (error) {
    if (version === discoveryVersion) el("discovery-status").textContent = error.message;
  }
}

el("discovery-form").addEventListener("input", () => { editingDiscovery = true; });
el("discovery-niche").addEventListener("change", event => {
  const order = el("discovery-order");
  if (order.disabled) order.value = "equilibrado";
  order.disabled = event.target.value === "aleatorio";
  if (order.disabled) order.value = "aleatorio";
});
el("discovery-form").addEventListener("submit", async event => {
  event.preventDefault();
  const data = Object.fromEntries(Object.entries(discoveryFields).map(([field, id]) => [field, el(id).value]));
  data.ativo = el("discovery-enabled").checked;
  const feedback = el("discovery-feedback");
  savingDiscovery = true;
  el("discovery-fields").disabled = true;
  try {
    await request("garimpo-automatico", data);
    editingDiscovery = false;
    feedback.textContent = data.ativo ? "Garimpo automático ativado." : "Garimpo automático pausado.";
  } catch (error) {
    feedback.textContent = error.message;
  } finally {
    savingDiscovery = false;
    await Promise.all([refreshDiscovery(), refresh()]);
  }
});
let scoutSignature;
let scoutSnapshot;
let scoutEditing = false;
let scoutApproving = false;
let scoutScanning = false;
let scoutProfileData;
let scoutSetupOpen = false;
let scoutProfileStep = 1;
const scoutFilterFields = {
  minimo: "scout-min", maximo: "scout-max", ordem: "scout-order", nota: "scout-rating",
  vendas: "scout-sales", comissao: "scout-commission", limite: "scout-limit", intervalo: "scout-interval",
};
const scoutDate = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "short", timeStyle: "short", timeZone: "America/Sao_Paulo",
});

function updateScoutProfileNiche() {
  const niche = el("scout-profile-niche").value;
  el("scout-profile-custom").hidden = niche !== "personalizado";
  el("scout-profile-keywords").required = niche === "personalizado";
  el("scout-profile-order").disabled = niche === "aleatorio";
  if (niche === "aleatorio") el("scout-profile-order").value = "aleatorio";
}

function showScoutStep(step) {
  scoutProfileStep = step;
  el("scout-profile-audience").hidden = step !== 1;
  el("scout-profile-criteria").hidden = step !== 2;
  el("scout-profile-next").hidden = step !== 1;
  el("scout-profile-back").hidden = step !== 2;
  el("scout-profile-save").hidden = step !== 2;
  el("scout-step-status").textContent = step === 1 ? "Etapa 1 de 2 · Público" : "Etapa 2 de 2 · Preferências";
}

function fillScoutProfile(data) {
  const filters = data.filtros || {};
  el("scout-profile-name").value = data.perfil?.nome || data.grupo?.nome || "";
  el("scout-profile-niche").replaceChildren(...data.nichos.map(item => new Option(item.nome, item.id)));
  const preferred = filters.nicho || (filters.buscas?.length ? "personalizado" : "variedades");
  if (data.nichos.some(item => item.id === preferred)) el("scout-profile-niche").value = preferred;
  el("scout-profile-keywords").value = filters.nicho && filters.nicho !== "personalizado" ? "" :
    (filters.buscas || []).join(", ");
  el("scout-profile-order").value = filters.ordem || "equilibrado";
  el("scout-profile-min").value = filters.minimo || "";
  el("scout-profile-max").value = filters.maximo || "";
  el("scout-profile-rating").value = filters.nota || "4.3";
  el("scout-profile-commission").value = filters.comissao || "0";
  el("scout-profile-cancel").hidden = !data.perfil;
  el("scout-profile-feedback").textContent = "";
  updateScoutProfileNiche();
  showScoutStep(1);
}

function updateScoutProfile(data) {
  const switched = scoutProfileData?.grupo?.id !== data.grupo?.id;
  if (switched) {
    scoutEditing = false;
    scoutSetupOpen = false;
    scoutSignature = undefined;
    el("scout-list").replaceChildren();
    el("scout-niche").replaceChildren(new Option("Carregando nichos…", ""));
  }
  if (!scoutProfileData || switched || (scoutProfileData.perfil && !data.perfil)) fillScoutProfile(data);
  scoutProfileData = data;
  const ready = data.disponivel && data.grupo;
  el("scout-profile-loading").hidden = Boolean(ready);
  el("scout-profile-loading").textContent = data.grupo ? "Configure a API de Afiliados da Shopee." :
    "Selecione um grupo na aba Grupos.";
  const showSetup = !data.perfil || scoutSetupOpen;
  el("scout-setup").hidden = !ready || !showSetup;
  el("scout-active").hidden = !ready || showSetup;
  el("scout-profile-label").textContent = data.perfil?.nome || "";
}

function scoutSelected() {
  return [...el("scout-list").querySelectorAll("input:checked")].map(input => input.value);
}

function updateScoutApproval() {
  const selected = scoutSelected().length;
  const label = selected === 1 ? "1 selecionada" : selected + " selecionadas";
  if (el("scout-selected").textContent !== label) el("scout-selected").textContent = label;
  el("scout-approve").disabled = scoutApproving || !selected;
  el("scout-clear").disabled = !selected;
  el("scout-select-visible").disabled = !el("scout-list").querySelector("li:not([hidden]) input:not(:checked)");
}

function updateScoutKeywordField() {
  const niche = el("scout-niche").value;
  const custom = niche === "personalizado";
  const order = el("scout-order");
  order.disabled = niche === "aleatorio";
  if (order.disabled) order.value = "aleatorio";
  const random = order.value === "aleatorio";
  el("scout-custom").hidden = !custom;
  el("scout-keywords").required = custom && !random;
  el("scout-keywords-hint").textContent = random ?
    "Em branco, sorteia no catálogo geral. Com termos, sorteia dentro das buscas." :
    "Até cinco buscas, separadas por vírgula.";
}

function applyScoutSearch() {
  const normalize = value => value.toLocaleLowerCase("pt-BR").normalize("NFD").replace(/\p{M}/gu, "");
  const query = normalize(el("scout-query").value.trim());
  const rows = [...el("scout-list").children];
  let visible = 0;
  for (const row of rows) {
    row.hidden = !normalize(row.dataset.name).includes(query);
    if (!row.hidden) visible++;
  }
  el("scout-count").hidden = !rows.length;
  el("scout-count").textContent = visible === rows.length ? String(visible) : visible + " de " + rows.length;
  el("scout-empty").hidden = !rows.length || visible > 0;
  updateScoutApproval();
}

function scoutMetric(label, value) {
  const metric = node("div");
  metric.append(node("dt", label), node("dd", value));
  return metric;
}

function scoutCard(item) {
  const row = node("li", null, "scout-card");
  row.dataset.name = item.nome;
  const image = node("div", null, "scout-image");
  if (item.foto) {
    const photo = node("img");
    photo.src = item.foto;
    photo.alt = "";
    photo.loading = "lazy";
    photo.referrerPolicy = "no-referrer";
    photo.addEventListener("error", () => { photo.hidden = true; });
    image.append(photo);
  }
  const content = node("div", null, "scout-content");
  const heading = node("h3");
  const product = node("a", item.nome);
  product.href = item.link;
  product.target = "_blank";
  product.rel = "noopener noreferrer";
  heading.append(product);
  const price = node("strong", money.format(item.preco), "scout-price");
  const metrics = node("dl", null, "scout-metrics");
  metrics.append(scoutMetric("Vendas", item.vendas.toLocaleString("pt-BR")),
    scoutMetric("Avaliação", Number(item.nota).toLocaleString("pt-BR") + " / 5"),
    scoutMetric("Comissão est.", money.format(item.comissao)),
    scoutMetric("Taxa", Number(item.taxa).toLocaleString("pt-BR") + "%"));
  const label = node("label", null, "group-selection scout-choice");
  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.value = item.link;
  checkbox.setAttribute("aria-label", "Selecionar " + item.nome);
  checkbox.addEventListener("change", updateScoutApproval);
  label.append(checkbox, node("span", "Selecionar oferta"));
  content.append(heading, price, metrics, label);
  row.append(image, content);
  return row;
}

async function refreshScout() {
  const version = ++scoutVersion;
  try {
    const data = await request("garimpo");
    if (version !== scoutVersion) return;
    updateScoutProfile(data);
    const pending = Boolean(data.buscando || (data.proxima === 0 && data.filtros));
    const niche = el("scout-niche");
    if ([...niche.options].map(item => item.value).join() !== data.nichos.map(item => item.id).join()) {
      const previous = niche.value;
      niche.replaceChildren(...data.nichos.map(item => new Option(item.nome, item.id)));
      if (data.nichos.some(item => item.id === previous)) niche.value = previous;
    }
    el("scout-fields").disabled = !data.disponivel;
    el("scout-scan").disabled = !data.disponivel || !data.filtros || pending || scoutScanning;
    el("scout-scan").textContent = pending ? "Recarregando…" : "Recarregar";
    if (!scoutEditing && data.filtros) {
      niche.value = data.filtros.nicho || (data.filtros.buscas.length ? "personalizado" : "aleatorio");
      el("scout-keywords").value = niche.value === "personalizado" ? data.filtros.buscas.join(", ") : "";
      for (const [key, id] of Object.entries(scoutFilterFields)) {
        if (data.filtros[key] != null) el(id).value = data.filtros[key];
      }
    }
    updateScoutKeywordField();
    let status = "Salve os filtros para iniciar a busca automática.";
    if (!data.disponivel) status = "Configure a API de Afiliados da Shopee.";
    else if (data.erro) status = data.erro;
    else if (pending) status = data.busca?.avaliados ?
      "Avançando no catálogo · " + data.busca.avaliados.toLocaleString("pt-BR") + " entradas percorridas…" :
      "Buscando produtos na Shopee…";
    else if (data.atualizado) {
      const details = data.busca;
      if (data.sugestoes.length) {
        status = "Atualizado em " + scoutDate.format(data.atualizado * 1000);
      } else if (details?.catalogo_esgotado) {
        status = "Chegamos ao fim dos resultados disponíveis para estes filtros. Recarregue para verificar novidades.";
      } else if (details?.avaliados) {
        status = "Nenhuma oferta nova com esses filtros neste trecho. Recarregue para continuar de onde parou.";
      } else if (details?.encontrados) {
        status = `A Shopee retornou ${details.encontrados} produtos. Nenhum passou nos filtros atuais.`;
      } else {
        status = "A Shopee não encontrou produtos para essa busca. Experimente outro nicho ou termo.";
      }
      if (details?.falhas) status += " Parte dos termos ficou indisponível na Shopee.";
      if (details?.avaliados) status += " · " + details.avaliados.toLocaleString("pt-BR") + " entradas percorridas";
    }
    if (el("scout-status").textContent !== status) el("scout-status").textContent = status;
    const items = data.disponivel && data.grupo ? data.sugestoes || [] : [];
    scoutSnapshot = data.atualizado;
    const signature = JSON.stringify(items);
    if (signature === scoutSignature) return;
    scoutSignature = signature;
    el("scout-list").replaceChildren(...items.map(scoutCard));
    applyScoutSearch();
  } catch {
    if (version === scoutVersion) {
      const status = scoutProfileData ? el("scout-status") : el("scout-profile-loading");
      status.textContent = "Não foi possível consultar o Garimpo.";
    }
  }
}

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
    const saved = new Set(data.salvos);
    const groups = live ? data.grupos.filter(group => saved.has(group.id)) : [];
    el("group-status").textContent = live ? (groups.length ?
      "Ao trocar de grupo, as filas mostram somente as ofertas do novo destino." : "Nenhum grupo salvo está disponível nesta conta.") :
      "Conecte o WhatsApp na aba Administração para selecionar um grupo.";
    el("group-count").hidden = !live;
    el("group-count").textContent = groups.length === 1 ? "1 grupo" : groups.length + " grupos";
    el("group-alert").textContent = data.aviso || "";
    el("group-alert").hidden = !data.aviso;
    const destinations = new Set(data.destinos);
    const rows = [...groups].sort((a, b) => a.name.localeCompare(b.name, "pt-BR")).map(group => {
      const isActive = destinations.has(group.id);
      const row = directoryRow(group.name, isActive ? "Destino de envio das duas filas" : "");
      if (isActive) {
        row.append(node("span", "Ativo", "badge destination"));
        return row;
      }
      const button = node("button", "Usar grupo", "secondary");
      button.type = "button";
      button.setAttribute("aria-label", "Usar grupo " + group.name);
      button.addEventListener("click", async () => {
        const feedback = el("group-feedback");
        const controls = [...el("group-list").querySelectorAll("button")];
        controls.forEach(control => { control.disabled = true; });
        try {
          await request("grupos/selecionar", {id: group.id, ativo: true});
          feedback.textContent = "Grupo ativo: " + group.name;
          await Promise.all([refreshGroups(), refresh()]);
          window.dispatchEvent(new Event("destinos-alterados"));
        } catch (error) {
          feedback.textContent = error.message;
        } finally {
          controls.forEach(control => { control.disabled = false; });
        }
      });
      row.append(button);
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
  if (activeView === "garimpo") void refreshScout();
  if (activeView === "automaticas") void refreshDiscovery();
  if (activeView === "whitelist") void refreshContacts();
  window.dispatchEvent(new Event("secao-alterada"));
}

el("whitelist-form").addEventListener("submit", event => {
  event.preventDefault();
  void saveContact("whitelist", {nome: el("contact-name").value, telefone: el("contact-phone").value}, event.submitter);
});
window.addEventListener("hashchange", openView);
el("scout-profile-niche").addEventListener("change", updateScoutProfileNiche);
el("scout-profile-edit").addEventListener("click", () => {
  if (!scoutProfileData) return;
  scoutSetupOpen = true;
  fillScoutProfile(scoutProfileData);
  updateScoutProfile(scoutProfileData);
  el("scout-profile-name").focus();
});
el("scout-profile-cancel").addEventListener("click", () => {
  scoutSetupOpen = false;
  updateScoutProfile(scoutProfileData);
  el("scout-profile-edit").focus();
});
el("scout-profile-next").addEventListener("click", () => {
  const fields = el("scout-profile-audience").querySelectorAll("input, select");
  for (const field of fields) {
    if (!field.closest("[hidden]") && !field.reportValidity()) return;
  }
  showScoutStep(2);
  (el("scout-profile-order").disabled ? el("scout-profile-min") : el("scout-profile-order")).focus();
});
el("scout-profile-back").addEventListener("click", () => {
  showScoutStep(1);
  el("scout-profile-name").focus();
});
el("scout-profile-form").addEventListener("submit", async event => {
  event.preventDefault();
  if (scoutProfileStep !== 2) {
    el("scout-profile-next").click();
    return;
  }
  const button = el("scout-profile-save");
  const status = el("scout-profile-feedback");
  const previous = scoutProfileData?.filtros || {};
  button.disabled = true;
  status.textContent = "Salvando seu perfil…";
  try {
    await request("garimpo/perfil", {
      nome: el("scout-profile-name").value.trim(), nicho: el("scout-profile-niche").value,
      buscas: el("scout-profile-keywords").value, ordem: el("scout-profile-order").value,
      minimo: el("scout-profile-min").value, maximo: el("scout-profile-max").value,
      nota: el("scout-profile-rating").value, comissao: el("scout-profile-commission").value,
      vendas: previous.vendas, limite: previous.limite, intervalo: previous.intervalo,
    });
    scoutEditing = false;
    scoutSetupOpen = false;
    await refreshScout();
    el("scout-profile-edit").focus();
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
el("scout-filters").addEventListener("input", () => { scoutEditing = true; });
el("scout-niche").addEventListener("change", () => {
  if (el("scout-order").disabled) el("scout-order").value = "equilibrado";
  updateScoutKeywordField();
});
el("scout-order").addEventListener("change", updateScoutKeywordField);
el("scout-reset").addEventListener("click", () => {
  scoutEditing = true;
  el("scout-min").value = "";
  el("scout-max").value = "";
  el("scout-rating").value = "4.3";
  el("scout-sales").value = "1";
  el("scout-commission").value = "0";
  el("scout-feedback").textContent = "Filtros padrão restaurados. Clique em Salvar e buscar para aplicar.";
});
el("scout-query").addEventListener("input", applyScoutSearch);
el("scout-select-visible").addEventListener("click", () => {
  for (const checkbox of el("scout-list").querySelectorAll("li:not([hidden]) input")) checkbox.checked = true;
  updateScoutApproval();
});
el("scout-clear").addEventListener("click", () => {
  for (const checkbox of el("scout-list").querySelectorAll("input:checked")) checkbox.checked = false;
  updateScoutApproval();
});
el("scout-filters").addEventListener("submit", async event => {
  event.preventDefault();
  const feedback = el("scout-feedback");
  const button = event.submitter;
  button.disabled = true;
  try {
    const filters = Object.fromEntries(Object.entries(scoutFilterFields).map(([key, id]) => [key, el(id).value]));
    await request("garimpo/filtros", {
      nicho: el("scout-niche").value, buscas: el("scout-keywords").value, ...filters,
    });
    scoutEditing = false;
    feedback.textContent = "Filtros salvos. Busca solicitada.";
    await refreshScout();
  } catch (error) {
    feedback.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
el("scout-scan").addEventListener("click", async () => {
  const feedback = el("scout-approval-feedback");
  scoutScanning = true;
  el("scout-scan").disabled = true;
  try {
    await request("garimpo/buscar", {});
    feedback.textContent = "";
  } catch (error) {
    feedback.textContent = error.message;
  } finally {
    scoutScanning = false;
    await refreshScout();
  }
});
el("scout-approve").addEventListener("click", async () => {
  const links = scoutSelected();
  const feedback = el("scout-approval-feedback");
  scoutApproving = true;
  updateScoutApproval();
  try {
    const result = await request("garimpo/aprovar", {links, atualizado: scoutSnapshot});
    feedback.textContent = `${result.adicionadas} oferta(s) na fila. ${result.existentes} já registrada(s).`;
    await refreshScout();
  } catch (error) {
    feedback.textContent = error.message;
  } finally {
    scoutApproving = false;
    updateScoutApproval();
  }
});
openView();
void poll();

el("group-form").addEventListener("submit", async event => {
  event.preventDefault();
  const button = event.submitter;
  const feedback = el("group-link-feedback");
  const field = el("group-link");
  const buttons = [...event.currentTarget.querySelectorAll("button")];
  for (const item of buttons) item.disabled = true;
  feedback.textContent = "Validando o convite no WhatsApp…";
  try {
    await request("grupos/" + button.value, {link: field.value.trim()});
    field.value = "";
    feedback.textContent = button.value === "adicionar" ? "Grupo adicionado aos destinos." : "Grupo removido dos destinos.";
    await refreshGroups();
    window.dispatchEvent(new Event("destinos-alterados"));
  } catch (error) {
    feedback.textContent = error.message;
  } finally {
    for (const item of buttons) item.disabled = false;
  }
});
