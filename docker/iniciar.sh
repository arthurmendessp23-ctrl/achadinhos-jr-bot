#!/bin/sh
set -eu
umask 077

if [ "$#" -gt 0 ]; then
    exec "$@"
fi

case "${ACHADINHOS_MODO:-previa}" in
    previa) exec python fila_grupos.py rodar ;;
    envio) exec python fila_grupos.py rodar --enviar ;;
    *) echo "Use previa ou envio em ACHADINHOS_MODO." >&2; exit 2 ;;
esac
