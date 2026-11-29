"use strict";
const {existsSync, writeFileSync, rmSync} = require("node:fs");
const {spawn} = require("node:child_process");
const {pipe} = require("./console-links.cjs");
const {assertWritableState} = require("./state-health.cjs");

try { assertWritableState(); }
catch { throw new Error("Volume de sandbox sem permissão de gravação ou snapshot incompleto. Consulte a recuperação no README."); }
const failureMarker = "/state/snapshot.failed";

const project = process.env.FILIAUTO_PROJECT || "demo-filiauto-development";
if (!["demo-filiauto-development", "demo-filiauto-staging"].includes(project)) {
  throw new Error("Projeto de sandbox inválido.");
}
const args = [
  "emulators:start", "--config", "firebase.json", "--only", "auth,firestore",
  "--project", project, "--export-on-exit", "/state/snapshot",
];
if (existsSync("/state/snapshot/firebase-export-metadata.json")) args.push("--import", "/state/snapshot");
const publicAuthPort = process.env.FILIAUTO_PUBLIC_AUTH_PORT || "19099";
const child = spawn("firebase", args, {stdio: ["inherit", "pipe", "pipe"]});
pipe(child.stdout, process.stdout, publicAuthPort);
pipe(child.stderr, process.stderr, publicAuthPort);
let failures = 0;
let stopping = false;
let timer;
let exporting;
const configuredInterval = Number(process.env.FILIAUTO_SNAPSHOT_INTERVAL_MS || 300000);
const interval = Number.isSafeInteger(configuredInterval) && configuredInterval >= 60000 && configuredInterval <= 3600000
  ? configuredInterval : 300000;
function scheduleExport(delay) {
  timer = setTimeout(() => { exporting = exportSnapshot(); }, delay);
}
async function exportSnapshot() {
  try {
    const response = await fetch("http://127.0.0.1:14400/_admin/export", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({path: "/state/snapshot"}),
    });
    if (!response.ok) throw new Error("Export falhou.");
    rmSync(failureMarker, {force: true});
    failures = 0;
  } catch {
    failures++;
    writeFileSync(failureMarker, "Snapshot periódico indisponível. Confira permissões e espaço livre.\n");
    console.error("Snapshot periódico indisponível; nova tentativa com espera progressiva.");
  }
  finally {
    if (!stopping) scheduleExport(failures ? Math.min(Math.max(interval, 900000), interval * 2 ** Math.min(failures, 4)) : interval);
  }
}
scheduleExport(interval);
for (const signal of ["SIGTERM", "SIGINT"]) process.once(signal, async () => {
  if (stopping) return;
  stopping = true;
  clearTimeout(timer);
  // The CLI exports on SIGINT. Wait for the periodic export to finish writing first.
  await exporting;
  child.kill("SIGINT");
});
child.on("error", () => { stopping = true; clearTimeout(timer); process.exitCode = 1; });
child.on("exit", code => { stopping = true; clearTimeout(timer); process.exitCode = code ?? 1; });
