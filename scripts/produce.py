import argparse
from datetime import UTC, datetime
from itertools import cycle
from time import sleep
from uuid import uuid4

from kafka import KafkaProducer
from kafka.serializer import JsonSerializer

BROKERS = ["localhost:29092", "localhost:39092", "localhost:49092"]
ORDERS = [
    ("ORD-201", "C-42", 99.95),
    ("ORD-203", "C-17", 65.50),
    ("ORD-205", "C-42", 39.00),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Send one order event per second.")
    parser.add_argument("topic", choices=["orders", "failover"])
    args = parser.parse_args()

    with KafkaProducer(
        bootstrap_servers=BROKERS,
        acks="all",
        value_serializer=JsonSerializer(),
    ) as producer:
        for event_type in cycle(["ORDER_CREATED", "PAYMENT_RECEIVED", "ORDER_SHIPPED"]):
            for order_id, customer_id, amount in ORDERS:
                event = {
                    "event_id": str(uuid4()),
                    "order_id": order_id,
                    "event_type": event_type,
                    "customer_id": customer_id,
                    "amount": amount,
                    "timestamp": datetime.now(UTC).isoformat(),
                }
                delivery = producer.send(args.topic, key=order_id.encode(), value=event)
                record = delivery.get(timeout=120)
                print(
                    f"{datetime.now():%H:%M:%S} sent P{record.partition} "
                    f"offset={record.offset} {order_id} {event_type}",
                    flush=True,
                )
                sleep(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
