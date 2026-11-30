"use strict";

const artsKeyPattern = /^[A-Za-z0-9_-]{43}$/;

async function waRequest(route, key, body) {
  const headers = {Authorization: "Bearer " + key};
  if (body !== undefined) headers["Content-Type"] = body.type;
  const response = await fetch("http://127.0.0.1:8772/" + route, {
    method: body === undefined ? "GET" : "POST", headers, body,
    cache: "no-store", redirect: "error", signal: AbortSignal.timeout(10000),
  });
  if (!response.ok) {
    const error = new Error(response.status === 403 ? "Chave de artes inválida." : "O bot não recebeu o pedido.");
    error.status = response.status;
    throw error;
  }
  return response.json();
}

function jsonResult(data) {
  return new Blob([JSON.stringify(data)], {type: "application/json"});
}

async function deliverResult(task, key, output) {
  for (let attempt = 1; ; attempt++) {
    try {
      await waRequest("resultado/" + task.id, key, output);
      return;
    } catch (error) {
      if (attempt >= 2 || (error.status && error.status < 500)) throw error;
      await new Promise(resolve => setTimeout(resolve, 600));
    }
  }
}
