#!/usr/bin/env bash
set -euo pipefail
umask 077

# Both clients run inside this container. Generate fresh passwords on each start.
admin=$(</proc/sys/kernel/random/uuid)
analytics=$(</proc/sys/kernel/random/uuid)
module=org.apache.kafka.common.security.plain.PlainLoginModule

cat > /tmp/server-jaas.conf <<EOF
KafkaServer {
    $module required
    username="admin" password="$admin"
    user_admin="$admin" user_analytics="$analytics";
};
EOF

client_config() {
    cat > "/tmp/$1.properties" <<EOF
security.protocol=SASL_PLAINTEXT
sasl.mechanism=PLAIN
sasl.jaas.config=$module required username="$1" password="$2";
EOF
}

client_config admin "$admin"
client_config analytics "$analytics"
export KAFKA_OPTS=-Djava.security.auth.login.config=/tmp/server-jaas.conf
exec /etc/kafka/docker/run
