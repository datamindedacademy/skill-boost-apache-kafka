#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ $# -ne 0 ]]; then
    echo 'Usage: ./scripts/reset.sh' >&2
    exit 2
fi

echo 'This deletes all topics, records and consumer offsets in the workshop cluster.'
echo 'Your files and the separate access control sandbox will stay intact.'
printf 'Type RESET to delete the workshop data and start a fresh cluster: '
if ! read -r answer || [[ $answer != RESET ]]; then
    echo 'Reset cancelled.'
    exit 1
fi

docker compose -f compose.yaml down --volumes
exec ./scripts/setup.sh
