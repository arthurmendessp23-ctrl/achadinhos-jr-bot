const path = require("node:path");
const { spawnSync } = require("node:child_process");

const command = process.platform === "win32" ? "py" : "python3";
const result = spawnSync(command, ["-X", "utf8", path.join(__dirname, "automatico.py"), ...process.argv.slice(2)], {
  stdio: "inherit",
});
if (result.error) console.error("Não foi possível iniciar o Python. Confira a instalação.");
process.exitCode = result.status ?? 1;
