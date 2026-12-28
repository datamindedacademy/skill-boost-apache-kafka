from kafka import KafkaConsumer

BROKERS = ["localhost:29092", "localhost:39092", "localhost:49092"]


def main() -> None:
    # TODO 3: Connect to BROKERS. Give analytics its own group and read from the earliest
    # available offset when the group has no saved position. Deserialize JSON values.
    with KafkaConsumer(
        bootstrap_servers=...,
        group_id=...,
        auto_offset_reset=...,
        value_deserializer=...,
        enable_auto_commit=False,
        consumer_timeout_ms=10_000,
    ) as consumer:
        # TODO 4: Subscribe to the orders topic. Pass a list of topic names.
        consumer.subscribe(...)
        for record in consumer:
            event = record.value
            print(
                f"P{record.partition} offset={record.offset} key={record.key!r} "
                f"{event['order_id']} {event['event_type']}"
            )
            consumer.commit()


if __name__ == "__main__":
    main()
