#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
trap 'exit 0' INT

while true; do
    brokers=$(docker compose ps --status running --services kafka-1 kafka-2 kafka-3)
    printf '\n%s  Running: %s\n' "$(date '+%H:%M:%S')" "${brokers//$'\n'/ }"
    # The container running the CLI can disappear during the election.
    if ! ./kafka kafka-topics --describe --topic failover 2>&1 | grep 'Partition:'; then
        echo 'Could not describe failover. Retrying...' >&2
    fi
    sleep 2
done
