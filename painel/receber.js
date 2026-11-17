"use strict";

document.getElementById("add").addEventListener("submit", async event => {
  event.preventDefault();
  const field = document.getElementById("links");
  const status = document.getElementById("feedback");
  const button = event.submitter;
  const input = field.value;
  const links = input.split(/\r?\n/).map(line => line.trim()).filter(Boolean);
  button.disabled = true;
  status.textContent = "Adicionando…";
  try {
    const response = await fetch("/adicionar", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({links}), redirect: "error",
    });
    const result = await response.json();
    if (!response.ok) {
      status.textContent = result.erro;
      return;
    }
    if (field.value === input) field.value = "";
    status.textContent = result.adicionadas + " na fila · " + result.existentes + " já cadastrada(s)";
  } catch {
    status.textContent = "Não foi possível salvar. Confira a conexão ou atualize a página para entrar novamente.";
  } finally {
    button.disabled = false;
  }
});
