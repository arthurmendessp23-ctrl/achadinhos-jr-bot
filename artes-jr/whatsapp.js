"use strict";

function configureConnection(prefix, kind, keyName, statusName, label) {
  const form = el(prefix + "-form");
  const input = el(prefix + "-key");
  const button = el(prefix + "-toggle");
  const status = el(prefix + "-status");
  let active = false;

  async function refresh() {
    const settings = await chrome.storage.local.get([keyName, statusName]);
    active = Boolean(settings[keyName]);
    const invalid = settings[statusName]?.state === "invalida";
    input.readOnly = active && !invalid;
    input.required = !input.readOnly;
    if (active && !input.value) input.value = settings[keyName];
    button.textContent = invalid ? "Reconectar " + label : active ? "Desconectar " + label : "Conectar " + label;
    status.textContent = settings[statusName]?.message ||
      (active ? "Verificando conexão…" : "Desconectado.");
  }

  form.addEventListener("submit", async event => {
    event.preventDefault();
    const key = active && input.readOnly ? null : input.value.trim();
    if (key !== null && !/^[A-Za-z0-9_-]{43}$/.test(key)) {
      status.textContent = "Copie a chave correspondente em Administração no painel.";
      return;
    }
    button.disabled = true;
    try {
      const response = await chrome.runtime.sendMessage({target: "worker", operation: "configurar", kind, key});
      if (!response?.ok) throw new Error(response?.error || "Não consegui atualizar a conexão.");
      if (key === null) input.value = "";
      await refresh();
    } catch (error) {
      status.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && (changes[keyName] || changes[statusName])) void refresh();
  });
  void refresh();
}

el("wa-key").value = localStorage.getItem("achadinhos-arte-key") || "";
configureConnection("wa", "story", "chaveArtes", "statusArtes", "Story");
configureConnection("desc", "modelo", "chaveDescricao", "statusDescricao", "descrição");
