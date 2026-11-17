"""Instala o comando /arte na pasta que contém o bot do WhatsApp."""
import argparse
from pathlib import Path
import shutil
import tempfile

HOOK = '    reply({groups});'
START = '''
    try {
      require("./arte-whatsapp.cjs").start(client);
    } catch (error) {
      console.error("Integração /arte indisponível:", error.message);
    }
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", nargs="?", default=".", help="Pasta do bot atual")
    args = parser.parse_args()
    target = Path(args.pasta).resolve()
    worker = target / "grupos-web.cjs"
    bridge = Path(__file__).resolve().with_name("arte-whatsapp.cjs")
    if not (target / "fila_grupos.py").is_file() or not worker.is_file():
        parser.exit(1, "Abra o terminal na pasta do bot ou informe o caminho dela.\n")
    destination = target / bridge.name
    source = worker.read_bytes()
    newline = b"\r\n" if b"\r\n" in source else b"\n"
    content = source.replace(b"\r\n", b"\n").decode("utf-8")
    if 'require("./arte-whatsapp.cjs").start(client);' not in content:
        if content.splitlines().count(HOOK) != 1:
            parser.exit(1, "O arquivo grupos-web.cjs tem outra estrutura. Instalação interrompida.\n")
        backup = worker.with_name("grupos-web.cjs.antes-do-arte")
        if not backup.exists():
            shutil.copy2(worker, backup)
        changed = content.replace(HOOK, HOOK + START, 1).encode().replace(b"\n", newline)
        if bridge != destination:
            shutil.copy2(bridge, destination)
        with tempfile.NamedTemporaryFile(dir=target, delete=False) as pending:
            pending.write(changed)
            staged = Path(pending.name)
        try:
            staged.replace(worker)
        finally:
            staged.unlink(missing_ok=True)
    elif bridge != destination:
        shutil.copy2(bridge, destination)
    print("Comando /arte instalado. Ligue o bot em modo de envio.")


if __name__ == "__main__":
    main()
