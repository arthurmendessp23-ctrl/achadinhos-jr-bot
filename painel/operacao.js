"use strict";

let activeRule;
let groupRuleVersion = 0;

function showGroupRule(group) {
  const fields = el("group-rule-fields");
  fields.disabled = !group;
  el("group-rule-name").textContent = group?.nome || "";
  if (!group) return;
  const selected = new Set(group.nichos);
  for (const input of el("group-rule-niches").querySelectorAll("input")) {
    input.checked = selected.has(input.value);
  }
  el("group-rule-limit").value = group.limite;
  el("group-rule-interval").value = group.intervalo;
}

async function loadGroupRules() {
  const version = ++groupRuleVersion;
  const status = el("group-rule-status");
  try {
    const data = await request("grupos/regras");
    if (version !== groupRuleVersion) return;
    activeRule = data.grupos.find(item => item.id === data.ativo);
    el("group-rule-niches").replaceChildren(...Object.entries(data.nichos).map(([value, title]) => {
      const label = node("label", null, "group-selection");
      const input = document.createElement("input");
      input.type = "checkbox";
      input.value = value;
      label.append(input, node("span", title));
      return label;
    }));
    showGroupRule(activeRule);
    status.textContent = activeRule ? "" : "Selecione um grupo salvo para configurar as regras.";
  } catch (error) {
    if (version === groupRuleVersion) status.textContent = error.message;
  }
}

el("group-rule-form").addEventListener("submit", async event => {
  event.preventDefault();
  if (!activeRule) return;
  const data = {
    id: activeRule.id,
    nichos: [...el("group-rule-niches").querySelectorAll("input:checked")].map(input => input.value),
    limite: el("group-rule-limit").valueAsNumber,
    intervalo: el("group-rule-interval").valueAsNumber,
  };
  const fields = el("group-rule-fields");
  const status = el("group-rule-status");
  fields.disabled = true;
  try {
    await request("grupos/regras", data);
    if (activeRule?.id === data.id) Object.assign(activeRule, data);
    status.textContent = "Regras salvas.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    fields.disabled = !activeRule;
  }
});

let reportData;
let reportVersion = 0;
const reportLabels = {pedidos: "Pedidos", vendas: "Vendas atribuídas", comissao: "Comissão estimada"};
const percentages = new Intl.NumberFormat("pt-BR", {style: "percent", maximumFractionDigits: 1});
const reportDate = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "short", timeStyle: "short", timeZone: "America/Sao_Paulo",
});

function reportValue(value, metric) {
  return metric === "pedidos" ? Number(value).toLocaleString("pt-BR") : money.format(value);
}

function dayLabel(day) {
  return day.slice(8, 10) + "/" + day.slice(5, 7);
}

function dailyTable(rows) {
  const scroll = node("div", null, "report-scroll");
  const table = node("table", null, "report-table");
  table.setAttribute("aria-label", "Dados por dia");
  const head = table.createTHead().insertRow();
  for (const title of ["Dia", ...Object.values(reportLabels)]) {
    const heading = node("th", title);
    heading.scope = "col";
    head.append(heading);
  }
  const body = table.createTBody();
  for (const item of rows) {
    const row = body.insertRow();
    const name = node("th", dayLabel(item.dia));
    name.scope = "row";
    row.append(name, ...Object.keys(reportLabels).map(metric => node("td", reportValue(item[metric], metric))));
  }
  scroll.append(table);
  return scroll;
}

function renderReportKPIs(totals) {
  const orders = Number(totals.pedidos);
  const sales = Number(totals.vendas);
  const commission = Number(totals.comissao);
  const values = [
    ["Pedidos atribuídos", reportValue(orders, "pedidos"), "Pendentes e concluídos"],
    ["Vendas atribuídas", money.format(sales), "Valor total dos pedidos"],
    ["Comissão estimada", money.format(commission), sales ? percentages.format(commission / sales) + " sobre as vendas" : "Aguardando vendas"],
    ["Ticket médio", orders ? money.format(sales / orders) : "—", "Valor médio por pedido"],
  ];
  el("report-kpis").replaceChildren(...values.map(([label, value, description]) => {
    const card = node("div", null, "report-kpi");
    card.append(node("span", label), node("strong", value), node("small", description));
    return card;
  }));
}

function shareReport(container, rows, metric, total) {
  const list = node("ul", null, "report-shares");
  for (const item of [...rows].sort((a, b) => Number(b[metric]) - Number(a[metric]))) {
    const value = Number(item[metric]);
    const fraction = total > 0 ? value / total : 0;
    const row = node("li");
    const heading = node("div", null, "report-share-head");
    heading.append(node("span", item.nome), node("strong", percentages.format(fraction)));
    const bar = node("progress");
    bar.max = 1;
    bar.value = Math.max(0, Math.min(1, fraction));
    bar.setAttribute("aria-label", item.nome + " · " + reportLabels[metric]);
    row.append(heading, bar, node("small", reportValue(value, metric)));
    list.append(row);
  }
  container.replaceChildren(rows.length ? list : node("p", "Sem dados atribuídos nesse período.", "empty"));
}

function renderDailyChart(index) {
  if (!reportData || el("report-results").hidden) return;
  const chart = el("report-chart");
  const width = chart.clientWidth;
  const height = chart.clientHeight;
  if (!width || !height) return;
  const dpr = window.devicePixelRatio || 1;
  chart.width = Math.round(width * dpr);
  chart.height = Math.round(height * dpr);
  const ctx = chart.getContext("2d");
  ctx.scale(dpr, dpr);
  const palette = getComputedStyle(chart);
  const accent = palette.getPropertyValue("--accent").trim();
  const metric = el("report-metric").value;
  const days = reportData.diario;
  if (!days.length) return;
  const scores = days.map(day => Number(day[metric]));
  const max = Math.max(1, ...scores);
  const min = Math.min(0, ...scores);
  const left = width < 440 ? 69 : 90;
  const right = 12;
  const top = 12;
  const bottom = height - 28;
  const x = n => left + n * (width - left - right) / Math.max(days.length - 1, 1);
  const y = value => bottom - (value - min) * (bottom - top) / (max - min);
  ctx.font = '11px Inter, sans-serif';
  ctx.textBaseline = "middle";
  ctx.textAlign = "right";
  const compact = new Intl.NumberFormat("pt-BR", {notation: "compact", maximumFractionDigits: 1});
  const marks = metric === "pedidos" && max - min < 4 ? max - min : 4;
  for (let tick = 0; tick <= marks; tick++) {
    const amount = min + (max - min) * tick / marks;
    const guide = y(amount);
    ctx.strokeStyle = palette.getPropertyValue("--line").trim();
    ctx.beginPath();
    ctx.moveTo(left, guide);
    ctx.lineTo(width - right, guide);
    ctx.stroke();
    ctx.fillStyle = palette.getPropertyValue("--muted").trim();
    ctx.fillText((metric === "pedidos" ? "" : "R$ ") + compact.format(amount), left - 9, guide);
  }
  const step = Math.max(1, Math.ceil((days.length - 1) / (width < 520 ? 4 : 8)));
  ctx.textAlign = "center";
  days.forEach((day, n) => {
    if (n === days.length - 1 || (n % step === 0 && days.length - 1 - n >= step)) {
      ctx.fillText(dayLabel(day.dia), x(n), bottom + 15);
    }
  });
  if (scores.some(value => value !== 0)) {
    const gradient = ctx.createLinearGradient(0, top, 0, bottom);
    gradient.addColorStop(0, "rgba(0,242,254,.30)");
    gradient.addColorStop(1, "rgba(0,242,254,.015)");
    ctx.beginPath();
    scores.forEach((value, n) => n ? ctx.lineTo(x(n), y(value)) : ctx.moveTo(x(n), y(value)));
    ctx.lineTo(x(days.length - 1), y(0));
    ctx.lineTo(x(0), y(0));
    ctx.closePath();
    ctx.fillStyle = gradient;
    ctx.fill();
    ctx.beginPath();
    scores.forEach((value, n) => n ? ctx.lineTo(x(n), y(value)) : ctx.moveTo(x(n), y(value)));
    ctx.strokeStyle = accent;
    ctx.lineWidth = 2.4;
    ctx.lineJoin = "round";
    ctx.stroke();
  }
  const focus = el("report-chart-focus");
  if (index === undefined) {
    focus.textContent = scores.some(Boolean) ? "Passe o cursor ou toque no gráfico para ver o valor do dia." :
      "Nenhum valor registrado para este indicador no período.";
    return;
  }
  ctx.beginPath();
  ctx.arc(x(index), y(scores[index]), 4, 0, 2 * Math.PI);
  ctx.fillStyle = accent;
  ctx.fill();
  focus.textContent = dayLabel(days[index].dia) + " · " + reportLabels[metric] + " · " + reportValue(scores[index], metric);
}

function renderReportMetric() {
  if (!reportData) return;
  const metric = el("report-metric").value;
  const total = Number(reportData.totais[metric]);
  shareReport(el("report-groups"), reportData.grupos, metric, total);
  shareReport(el("report-niches"), reportData.nichos, metric, total);
  renderDailyChart();
}

async function loadReport() {
  const version = ++reportVersion;
  const button = el("report-form").querySelector("button");
  const result = el("report-results");
  const status = el("report-status");
  button.disabled = true;
  result.hidden = true;
  status.textContent = "Consultando conversões na Shopee…";
  try {
    const data = await request("desempenho?dias=" + el("report-days").value);
    if (version !== reportVersion) return;
    reportData = data;
    renderReportKPIs(data.totais);
    el("report-days-table").replaceChildren(dailyTable(data.diario));
    shareReport(el("report-orders"), data.situacoes, "pedidos", Number(data.totais.pedidos));
    result.hidden = false;
    renderReportMetric();
    const latest = "Atualizado em " + reportDate.format(data.atualizado * 1000) + ".";
    status.textContent = data.parcial ? latest + " Relatório parcial. Selecione um período menor." :
      data.totais.pedidos ? latest + " A comissão pode mudar até a validação da Shopee." :
        latest + " Nenhum pedido atribuído a mendes no período.";
  } catch (error) {
    if (version === reportVersion) status.textContent = error.message;
  } finally {
    if (version === reportVersion) button.disabled = false;
  }
}

el("report-form").addEventListener("submit", event => {
  event.preventDefault();
  void loadReport();
});
el("report-days").addEventListener("change", () => { void loadReport(); });
el("report-metric").addEventListener("change", renderReportMetric);
el("report-chart").addEventListener("pointermove", event => {
  const length = reportData?.diario.length || 0;
  if (!length) return;
  const box = event.currentTarget.getBoundingClientRect();
  const left = box.width < 440 ? 69 : 90;
  const fraction = (event.clientX - box.left - left) / (box.width - left - 12);
  const index = Math.max(0, Math.min(length - 1, Math.round(fraction * (length - 1))));
  renderDailyChart(index);
});
el("report-chart").addEventListener("pointerleave", () => renderDailyChart());
new ResizeObserver(() => renderDailyChart()).observe(el("report-chart"));

window.addEventListener("secao-alterada", () => {
  if (activeView === "grupos") void loadGroupRules();
  if (activeView === "desempenho") {
    if (reportData) renderDailyChart();
    else void loadReport();
  }
});
window.addEventListener("destinos-alterados", () => { void loadGroupRules(); });
