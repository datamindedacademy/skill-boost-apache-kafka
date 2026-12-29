import json
import sys
from time import monotonic, sleep
from urllib.error import URLError
from urllib.request import urlopen

from kafka import KafkaConsumer, KafkaProducer
from kafka.errors import KafkaError
from kafka.serializer import JsonSerializer
from produce import BROKERS, ORDERS


def check_kafbat(topic: str) -> None:
    # Kafbat can report healthy before it discovers the new topic.
    url = f"http://127.0.0.1:8080/api/clusters/workshop/topics/{topic}"
    deadline = monotonic() + 45
    while monotonic() < deadline:
        try:
            with urlopen(url, timeout=5) as response:
                state = json.load(response)
            if state["inSyncReplicas"] == 9:
                print("Kafbat sees all nine partition replicas in sync.")
                return
            status = f"{state['inSyncReplicas']} of 9 replicas in sync"
        except (URLError, TimeoutError) as error:
            status = str(error)
        sleep(2)
    raise SystemExit(f"Kafbat is not ready: {status}. See SETUP.md.")


def check_events(topic: str) -> None:
    expected = {}
    with KafkaProducer(
        bootstrap_servers=BROKERS,
        acks="all",
        value_serializer=JsonSerializer(),
        max_block_ms=15_000,
    ) as producer:
        for order_id, customer_id, amount in ORDERS:
            event = {
                "order_id": order_id,
                "customer_id": customer_id,
                "event_type": "ORDER_CREATED",
                "amount": amount,
            }
            key = order_id.encode()
            record = producer.send(topic, key=key, value=event).get(timeout=30)
            expected[record.partition] = (record.offset, key, event)

    received = {}
    with KafkaConsumer(
        topic,
        bootstrap_servers=BROKERS,
        group_id=None,
        enable_auto_commit=False,
        auto_offset_reset="earliest",
        value_deserializer=JsonSerializer(),
        consumer_timeout_ms=15_000,
    ) as consumer:
        for record in consumer:
            received[record.partition] = (record.offset, record.key, record.value)
            if len(received) == 3:
                break

    if len(received) != 3 or received != expected:
        raise SystemExit(
            "Could not read back one matching order per partition. See SETUP.md."
        )
    print("Python sent and read back three orders across three partitions.")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].startswith("workshop-check-"):
        raise SystemExit("Run ./scripts/setup.sh to create a temporary test topic.")
    try:
        check_kafbat(sys.argv[1])
        check_events(sys.argv[1])
    except KafkaError as error:
        raise SystemExit(f"Kafka check failed: {error}. See SETUP.md.") from error
