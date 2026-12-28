#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
trap 'exit 0' INT

# Kafka writes partition elections to a separate file inside each broker.
latest_change() {
    docker compose exec -T "$1" awk '
        /failover-0 / && match($0, /Current leader is [0-9]+|ISR \[[0-9, ]+\]/) {
            change = substr($0, RSTART, RLENGTH)
            if (/Leader failover-0|become-leader/) change = "Leader, " change
            line = $1 " " $2 " " $4 " " $5 " failover-0: " change
        }
        END { if (line) print line }
    ' /opt/kafka/logs/state-change.log
}

# The returning broker can still show its old leader entry during startup.
brokers=$(docker compose ps --status running --services kafka-1 kafka-2 kafka-3)
if [[ -z $brokers ]]; then
    echo 'No Kafka broker is running.' >&2
    exit 1
fi

previous=()
while true; do
    for broker in $brokers; do
        id=${broker#kafka-}
        change=$(latest_change "$broker") || continue
        if [[ -n $change && $change != "${previous[id]:-}" ]]; then
            echo "$change"
            previous[id]=$change
        fi
    done
    sleep 2
done
