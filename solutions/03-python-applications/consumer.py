from kafka import KafkaConsumer
from kafka.serializer import JsonSerializer

BROKERS = ["localhost:29092", "localhost:39092", "localhost:49092"]


def main() -> None:
    with KafkaConsumer(
        bootstrap_servers=BROKERS,
        group_id="analytics",
        auto_offset_reset="earliest",
        value_deserializer=JsonSerializer(),
        enable_auto_commit=False,
        consumer_timeout_ms=10_000,
    ) as consumer:
        consumer.subscribe(["orders"])
        for record in consumer:
            event = record.value
            print(
                f"P{record.partition} offset={record.offset} key={record.key!r} "
                f"{event['order_id']} {event['event_type']}"
            )
            consumer.commit()


if __name__ == "__main__":
    main()
