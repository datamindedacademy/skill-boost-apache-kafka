import argparse
from datetime import datetime

from kafka import ConsumerRebalanceListener, KafkaConsumer
from kafka.serializer import JsonSerializer

BROKERS = ["localhost:29092", "localhost:39092", "localhost:49092"]


class ShowAssignment(ConsumerRebalanceListener):
    def on_partitions_revoked(self, revoked):
        if revoked:
            print("Rebalancing...", flush=True)

    def on_partitions_assigned(self, assigned):
        partitions = ", ".join(f"P{p.partition}" for p in sorted(assigned))
        print(f"Assigned: {partitions or 'none (idle)'}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Follow a topic as a named consumer.")
    parser.add_argument("topic", choices=["orders", "failover"])
    parser.add_argument("group")
    parser.add_argument("client")
    args = parser.parse_args()

    with KafkaConsumer(
        bootstrap_servers=BROKERS,
        group_id=args.group,
        client_id=args.client,
        auto_offset_reset="earliest",
        auto_commit_interval_ms=1000,
        value_deserializer=JsonSerializer(),
    ) as consumer:
        consumer.subscribe([args.topic], listener=ShowAssignment())
        try:
            for record in consumer:
                event = record.value
                print(
                    f"{datetime.now():%H:%M:%S} {args.client} P{record.partition} "
                    f"offset={record.offset} {event['order_id']} {event['event_type']}",
                    flush=True,
                )
        except KeyboardInterrupt:
            return


if __name__ == "__main__":
    main()
