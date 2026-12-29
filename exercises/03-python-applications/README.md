# 03. Build a Python producer and consumer

15 minutes: 1 minute to introduce the lab, 12 minutes to code, 2 minutes to discuss delivery.

The checkout service needs to publish order updates automatically. The analytics team wants to know whether customers paid before their orders shipped. Follow one order through both Python applications.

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

Install the Python dependencies:

```bash
uv sync --locked
```

## 1. Publish order updates from checkout

Look at `order_events()` in [producer.py](producer.py). It generates nine events for three orders: first the orders, then the payments, then the shipping updates.

Kafka stores bytes. The producer uses `JsonSerializer()` to convert each Python dictionary to JSON bytes. The consumer uses it to turn those bytes back into a dictionary.

Add this import to `producer.py` and [consumer.py](consumer.py):

```python
from kafka.serializer import JsonSerializer
```

In `producer.py`, replace each `...` under TODOs 1 and 2:

1. Connect to `BROKERS`. The script runs on the host, so it uses the three `localhost` ports.
2. Set `acks` to `"all"` so checkout waits for all in-sync replicas to confirm the write.
3. Set the value serializer to `JsonSerializer()`.
4. Encode the order ID as the UTF-8 key. Send the complete event dictionary as the value to `orders`.

<details>
<summary>Hint: how do I pass the key and value?</summary>

```python
key = str(event["order_id"]).encode("utf-8")
delivery = producer.send("orders", key=key, value=event)
```

`send()` queues the record. `delivery.get(timeout=30)` waits up to 30 seconds for confirmation and returns the partition and offset.

</details>

Will all three updates for `ORD-201` land in the same partition even though other orders arrive in between? Run the producer:

```bash
uv run exercises/03-python-applications/producer.py
```

Compare the three lines for `ORD-201`. Note the partition and offset of `PAYMENT_RECEIVED` so you can find the same payment in step 2.

## 2. Follow an order in the analytics application

The producer already finished. How can a new consumer read those nine events?

In `consumer.py`, replace each `...` under TODOs 3 and 4:

1. Connect to `BROKERS`. Use `"analytics"` as the group ID so the team can track its own progress.
2. Set `auto_offset_reset` to `"earliest"`. Like `--from-beginning` in the CLI, this starts at the oldest available event in each partition where the group has no valid saved offset.
3. Use `JsonSerializer()` as the value deserializer to get Python dictionaries back.
4. Subscribe to a list containing the topic name `"orders"`.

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

Run the consumer and look for the payment you noted in step 1:

```bash
uv run exercises/03-python-applications/consumer.py
```

Match the partition and offset. Does `ORDER_SHIPPED` for `ORD-201` come before or after the payment?

The consumer exits after 10 seconds without new events. Will it print the same payment on a second run? Run only the consumer again.

<details>
<summary>What happened to the payment on the second run?</summary>

The first run reads the nine new events. You can also see events from Exercise 02. Here is one order from the first run. Your offsets can differ.

```text
P1 offset=1 key=b'ORD-201' ORD-201 ORDER_CREATED
P1 offset=2 key=b'ORD-201' ORD-201 PAYMENT_RECEIVED
P1 offset=3 key=b'ORD-201' ORD-201 ORDER_SHIPPED
```

`key=b'ORD-201'` shows the key as bytes. The consumer reads the order ID and event type from the dictionary.

Look at `consumer.commit()` after `print()`. It saves the next offset to read for the `analytics` group. The second run resumes at the end of each partition, so it exits without printing any events.

</details>

## 3. Try the store ID as the key

A developer suggests grouping orders by store. All three orders come from `store-1`. If you use the store ID as the key, how many partitions will get new events?

In `producer.py`, replace the `key =` line with:

```python
key = b"store-1"
```

Run the producer, then the consumer. The generator reuses the three orders with fresh event IDs. Compare the partition numbers for `ORD-201`, `ORD-203` and `ORD-205` with your first run.

<details>
<summary>Why did all nine events go to one partition?</summary>

The producer hashes the key bytes to choose a partition. As long as the partition count stays the same, the same key goes to the same partition.

The three order IDs happen to use all three partitions. Different keys can also land on the same partition. With `store-1`, every event has the same key, even though the order IDs in the values still differ.

</details>

<details>
<summary>Full solutions and commands to catch up</summary>

Compare your files with the [producer](../../solutions/03-python-applications/producer.py) and [consumer](../../solutions/03-python-applications/consumer.py). These commands run the solutions directly and leave your edits in place:

```bash
uv run solutions/03-python-applications/producer.py
uv run solutions/03-python-applications/consumer.py
```

</details>

### Optional challenge

What if checkout sends no key at all? Set `key = None` and run the producer twice. In each run, compare the three partition numbers for `ORD-201`.

<details>
<summary>My three events still went to the same partition. Why?</summary>

Without a key, this producer picks a partition at random. Related events can end up together by chance. If they land in different partitions, Kafka cannot guarantee which one the consumer reads first.

</details>

## Debrief: why did analytics count one payment twice?

Imagine a customer paid 99.95 for `ORD-201` once. The analytics dashboard shows 199.90 for that order. Both entries have the same `event_id`.

Suppose `consumer.py` writes each payment to a database instead of printing it. The insert succeeds, then the consumer crashes before `commit()`. Which event will it read again? What if you commit before the insert instead?

<details>
<summary>Delivery guarantees</summary>

If you insert first, the saved offset still points to the payment when the consumer crashes. On restart, the consumer can insert it again. This is *at-least-once* processing. A unique constraint on `event_id` lets the database detect a duplicate so the application can skip it safely.

If you commit first and crash before the insert, the consumer skips the payment on restart. This is *at-most-once* processing.

Kafka transactions can commit Kafka output and input offsets together for exactly-once processing within Kafka. A separate database write needs its own coordination or duplicate handling.

</details>

With `store-1` as the key, all nine events went to one partition. Would adding more consumers help?

Restore the order ID as the key in `producer.py`. Leave the cluster running for [04. Scaling consumers](../04-scaling-consumers/).

## Something to think about

A customer contacts support because the analytics dashboard shows two payments for the same order. How could you tell whether the customer actually paid twice or the same payment was processed twice?
