# 03. Build a Python producer and consumer

15 minutes: 1 minute to introduce the lab, 12 minutes to code, 2 minutes to discuss delivery.

The analytics team wants to follow each order from checkout to shipping. Send nine events, read them as Python dictionaries and find out how the key affects their placement.

Run commands from the repository root. You need `uv` and the `orders` topic from [Exercise 01](../01-meet-your-cluster/). Exercise 02 is optional.

<details>
<summary>Starting here? Prepare the cluster and topic</summary>

```bash
docker compose up -d --wait
./kafka kafka-topics --create --if-not-exists --topic orders \
  --partitions 3 --replication-factor 3 \
  --config min.insync.replicas=2 --config cleanup.policy=delete
```

</details>

```bash
uv sync --locked
```

Open [producer.py](producer.py) and [consumer.py](consumer.py). Add this import to both files:

```python
from kafka.serializer import JsonSerializer
```

Kafka stores keys and values as bytes. `kafka-python` uses `JsonSerializer()` in both directions: it converts dictionaries to JSON bytes and JSON bytes back to dictionaries. Encode the order ID separately as the key.

## 1. Publish three orders with three events each

In `producer.py`, replace each `...` under TODOs 1 and 2.

1. Connect to `BROKERS`. The script runs on the host, so it uses the three `localhost` ports.
2. Set `acks` to `"all"` to wait for all in-sync replicas. Set the value serializer to `JsonSerializer()`.
3. Use the order ID as a UTF-8 key. Send the complete event dictionary to `orders`.

<details>
<summary>Hint: how do I pass the key and value?</summary>

```python
key = str(event["order_id"]).encode("utf-8")
delivery = producer.send("orders", key=key, value=event)
```

`send()` queues the record. `delivery.get(timeout=30)` waits for confirmation and returns the partition and offset. A timeout here is in seconds.

</details>

Predict which events must share a partition. Run the producer and compare the three lines for `ORD-201`.

```bash
uv run exercises/03-python-applications/producer.py
```

## 2. Read the events as analytics

In `consumer.py`, replace each `...` under TODOs 3 and 4.

1. Connect to `BROKERS` and use `"analytics"` as the group ID.
2. Start at `"earliest"` when the group has no saved position. Set the value deserializer to `JsonSerializer()`.
3. Subscribe to a list containing the topic name `"orders"`.

<details>
<summary>Hint: Kafka properties and Python arguments</summary>

| Kafka property | Python argument | Value |
| --- | --- | --- |
| `bootstrap.servers` | `bootstrap_servers` | `BROKERS` |
| `group.id` | `group_id` | `"analytics"` |
| `auto.offset.reset` | `auto_offset_reset` | `"earliest"` |
| `value.deserializer` | `value_deserializer` | `JsonSerializer()` |

Use `consumer.subscribe(["orders"])`. The client polls Kafka as the `for` loop requests records.

</details>

```bash
uv run exercises/03-python-applications/consumer.py
```

Let the consumer exit after 10 seconds without new events. It commits its position after each print. Run it again without sending anything. What does it print this time?

<details>
<summary>Check your output</summary>

The first run reads the nine new events. It can also read the earlier console events. Look for these three lines among the results. Your offsets can differ.

```text
P1 offset=1 key=b'ORD-201' ORD-201 ORDER_CREATED
P1 offset=2 key=b'ORD-201' ORD-201 PAYMENT_RECEIVED
P1 offset=3 key=b'ORD-201' ORD-201 ORDER_SHIPPED
```

The key stays in bytes. The value is a dictionary. For each partition, a committed offset tells the group where to resume. The second run finds no new records, so it exits without printing any.

</details>

## 3. Change the key

Suppose the producer uses the store ID for every order. How many partitions will get new events? Replace the `key =` line in the producer with:

```python
key = b"store-1"
```

Run the producer and consumer again. The generator reuses the same orders with fresh event IDs. Compare the partition numbers with the first run, then restore the order ID key.

<details>
<summary>Why did the distribution change?</summary>

The default partitioner hashes the key bytes. With the same partition count, the same key goes to the same partition. The three example order IDs use all three partitions. Different keys can also land on the same partition.

All nine records for `store-1` go to one partition. That limits how much work multiple consumers in the same group can share.

</details>

Finish when you can trace one order by partition and offset and explain how the key changes the distribution.

<details>
<summary>Full solutions and commands to catch up</summary>

Compare your files with the [producer](../../solutions/03-python-applications/producer.py) and [consumer](../../solutions/03-python-applications/consumer.py). These commands run the solutions directly and leave your edits in place:

```bash
uv run solutions/03-python-applications/producer.py
uv run solutions/03-python-applications/consumer.py
```

</details>

### Optional challenge

Set `key = None` and run the producer twice. Check whether one order spans multiple partitions. With no key, the producer can send related events to different partitions. A single run can still put them together by chance.

## Debrief: what if the consumer crashes?

Imagine a database insert in place of `print()`. The insert succeeds, then the consumer crashes before `commit()`. What happens on restart? What if you reverse the two operations?

<details>
<summary>Delivery guarantees</summary>

Processing before the commit allows a retry after a crash (at least once). The database can receive the same event twice. A unique `event_id` lets the database ignore a repeated insert safely.

Committing first can skip work after a crash (at most once). Kafka transactions can commit Kafka output and input offsets together for exactly-once processing within Kafka. A separate database write needs its own coordination or duplicate handling.

</details>
