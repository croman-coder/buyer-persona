#!/usr/bin/env bash
# Vigía semanal de las novedades de Meta Ads (sin IA, sin modelo).
#
# Lo dispara el cron de Hermes `novedades-meta-semanal` (lunes 06:00, --no-agent, entrega `local` como el resto de los jobs de la
# notebook). Hermes exige que el script del job viva dentro de ~/.hermes/scripts/ y rechaza symlinks que apunten afuera, así que allí
# hay un stub de una línea que hace `exec` de ESTE archivo; la lógica vive acá, versionada.
#
# El stdout es el aviso (vacío = silencio total). Un error sale como una línea «ERROR: ...» en stderr y con código 1, que es lo que
# `hermes cron list` muestra como falla.
#
# Para probar el job sin que escriba ni avise (`hermes cron run` no pasa argumentos): crear el archivo
#   ~/.hermes/state/novedades-meta/SECO
# y borrarlo al terminar. Mientras exista, cada corrida es en seco (lo dice en la primera línea).

set -uo pipefail

PROYECTO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ESTADO="${NOVEDADES_META_ESTADO:-$HOME/.hermes/state/novedades-meta}"

ARGS=("$@")
if [ -e "$ESTADO/SECO" ]; then
    ARGS+=(--seco)
    echo "[SECO] corrida en seco porque existe $ESTADO/SECO: no se escribe ni se avisa"
fi

exec "$PROYECTO/scripts/py.sh" "$PROYECTO/scripts/novedades_meta.py" "${ARGS[@]}"
