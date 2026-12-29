#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export COMPOSE_FILE=compose.yaml

lab=${1-01}
if [[ $# -gt 1 || ! $lab =~ ^0[1-5]$ ]]; then
    echo 'Usage: ./scripts/setup.sh [01|02|03|04|05]' >&2
    exit 2
fi

if ! docker compose version >/dev/null || ! docker info >/dev/null 2>&1; then
    echo 'Start Docker and make sure docker compose version works. See SETUP.md.' >&2
    exit 1
fi
if ! command -v uv >/dev/null; then
    echo 'Install uv and reopen your terminal. See SETUP.md.' >&2
    exit 1
fi

echo 'Preparing Python 3.14 and the workshop dependencies...'
uv sync --locked --python 3.14

echo 'Starting three Kafka brokers and Kafbat UI...'
docker compose up -d --wait --wait-timeout 180

# Clean up the test topic before preparing the lab, even when the check fails.
(
    check_topic="workshop-check-$$-$RANDOM"
    ./kafka kafka-topics --create --topic "$check_topic" --partitions 3 --replication-factor 3 \
        --config min.insync.replicas=2
    trap './kafka kafka-topics --delete --topic "$check_topic"' EXIT
    uv run --no-sync python scripts/check_cluster.py "$check_topic"
)

case $lab in
    02|03|04)
        ./kafka kafka-topics --create --if-not-exists --topic orders \
            --partitions 3 --replication-factor 3 \
            --config min.insync.replicas=2 --config cleanup.policy=delete
        ;;
esac

echo "Ready for exercise $lab. Open http://localhost:8080."
