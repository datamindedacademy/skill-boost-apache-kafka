from collections.abc import Iterator
from datetime import UTC, datetime
from uuid import uuid4

from kafka import KafkaProducer

BROKERS = ["localhost:29092", "localhost:39092", "localhost:49092"]


def order_events() -> Iterator[dict[str, str | float]]:
    orders = [
        ("ORD-201", "C-42", 99.95),
        ("ORD-203", "C-17", 65.50),
        ("ORD-205", "C-42", 39.00),
    ]
    for event_type in ("ORDER_CREATED", "PAYMENT_RECEIVED", "ORDER_SHIPPED"):
        for order_id, customer_id, amount in orders:
            yield {
                "event_id": str(uuid4()),
                "order_id": order_id,
                "event_type": event_type,
                "customer_id": customer_id,
                "amount": amount,
                "timestamp": datetime.now(UTC).isoformat(),
            }


def main() -> None:
    # TODO 1: Connect to BROKERS, wait for all in-sync replicas and serialize JSON.
    with KafkaProducer(
        bootstrap_servers=...,
        acks=...,
        value_serializer=...,
    ) as producer:
        for event in order_events():
            # TODO 2: Encode the order ID as bytes. Send the event to the orders topic.
            key = ...
            delivery = producer.send(..., key=key, value=...)
            record = delivery.get(timeout=30)
            print(
                f"P{record.partition} offset={record.offset} "
                f"{event['order_id']} {event['event_type']}"
            )


if __name__ == "__main__":
    main()
