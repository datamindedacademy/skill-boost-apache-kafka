# 02. Your first events

**10 minutes** · 1 min introduction · 8 min hands-on · 1 min discussion

Two customers place orders. Just before the first customer pays, the shipping service goes offline. Will the team know which order to ship when the service comes back?

Use the `orders` topic from [Exercise 01](../01-meet-your-cluster/). Keep [Kafbat UI](http://localhost:8080) open.

<details>
<summary>Starting here? Prepare the cluster and topic</summary>

```bash
docker compose up -d --wait
./kafka kafka-topics --create --if-not-exists --topic orders \
  --partitions 3 --replication-factor 3 \
  --config min.insync.replicas=2 --config cleanup.policy=delete
```

</details>

Open **two terminal tabs** at the repository root. Start the consumer first so you can watch the orders arrive.

![Checkout in terminal 2 sends events to the orders topic. Shipping in terminal 1 reads them.](terminals.svg)

## 1. Place two orders

**Terminal 1 · Start the consumer for `shipping`**

```bash
./kafka kafka-console-consumer --topic orders --group shipping --from-beginning \
  --formatter-property print.partition=true --formatter-property print.offset=true \
  --formatter-property print.key=true --formatter-property print.timestamp=true
```

Leave it running. If `orders` is empty, the consumer waits for the first order.

**Terminal 2 · Start the checkout producer**

```bash
./kafka kafka-console-producer --topic orders --sync --command-property acks=all \
  --reader-property parse.key=true --reader-property 'key.separator=|'
```

**Terminal 2 · Send one order at a time**

Paste each line at the producer prompt and press Enter. The `|` separates the key (the order ID) from the value (the JSON event).

```text
ORD-101|{"order_id":"ORD-101","event_type":"ORDER_CREATED","amount":149.99}
```

```text
ORD-102|{"order_id":"ORD-102","event_type":"ORDER_CREATED","amount":79.99}
```

> [!IMPORTANT]
> In **terminal 1**, find `ORDER_CREATED` for `ORD-101`. Write down its **partition and offset**. You will need both numbers in step 4.

Compare the two orders. Can they have the same offset?

In Kafbat, open **Topics → orders → Messages**. Find `ORD-101` and compare its key, value and timestamp with **terminal 1**.

<details>
<summary>Why can both records have offset 0?</summary>

Each partition starts counting at 0. On a new `orders` topic, the two events look like this:

| Key | Partition | Offset |
| --- | --- | --- |
| `ORD-101` | 0 | 0 |
| `ORD-102` | 1 | 0 |

Your offsets can be higher if you ran this exercise before.

</details>

## 2. Take the shipping service offline

> [!IMPORTANT]
> After both orders appear in **terminal 1**, wait at least five seconds for the consumer to save its position. Press Ctrl+C in **terminal 1 only**. Leave the producer running.

The customer who placed `ORD-101` now pays.

**Terminal 2 · Send the payment at the producer prompt**

```text
ORD-101|{"order_id":"ORD-101","event_type":"PAYMENT_RECEIVED","amount":149.99}
```

When the prompt returns, stop the producer with Ctrl+C. Refresh the messages in Kafbat. Can you find the payment even though the shipping service was offline?

Will the consumer read both orders again or just the payment?

**Terminal 1 · Restart the consumer in the same group**

```bash
./kafka kafka-console-consumer --topic orders --group shipping --from-beginning \
  --formatter-property print.partition=true --formatter-property print.offset=true \
  --formatter-property print.key=true --formatter-property print.timestamp=true
```

Look for `PAYMENT_RECEIVED` for `ORD-101`. Compare its partition and offset with the numbers you wrote down. Which number changed? Stop the consumer with Ctrl+C.

<details>
<summary>Why did I see only the payment despite <code>--from-beginning</code>?</summary>

The consumer saved the next offset to read in each partition for the `shipping` group. When it restarted, the payment was the only new event.

![On a new topic, shipping reads ORD-101 at offset 0. The payment arrives at offset 1 during the outage. Shipping resumes at offset 1 and Kafka retains both events.](shipping-outage.svg)

`--from-beginning` applies when the group has no valid saved offset for a partition.

</details>

## 3. Replay the orders for analytics

The analytics team wants to count every order since the store opened. The `shipping` group already read all three events. Which ones can the analytics team still read?

**Terminal 1 · Replay with a new group**

Keep `--from-beginning` but leave out `--group shipping`. The console tool creates a new group for this run.

```bash
./kafka kafka-console-consumer --topic orders --from-beginning \
  --formatter-property print.partition=true --formatter-property print.offset=true \
  --formatter-property print.key=true --formatter-property print.timestamp=true
```

> [!TIP]
> Find both orders and the payment. For `ORD-101`, which event appears first? Where does `ORD-102` appear?

Press Ctrl+C to stop the consumer.

<details>
<summary>Why can the new group read all three events?</summary>

Reading an event leaves it in `orders`. Kafka tracks each group's progress separately. The new group has no saved offsets, so it can start at the beginning of each partition.

Both events for `ORD-101` have the same key and went to the same partition. The consumer reads that partition in offset order, so `ORDER_CREATED` comes before `PAYMENT_RECEIVED`. The position of `ORD-102` can vary because it came from a different partition.

</details>

## 4. Look up the original order

Customer support needs the original `ORDER_CREATED` event for `ORD-101`. The payment has the same key. How can you retrieve just the original event without replaying the whole topic?

**Terminal 1 · Read one event by its position**

Set `--partition` and `--offset` to the numbers you noted in step 1. `--max-messages 1` stops the consumer after one record.

```bash
./kafka kafka-console-consumer --topic orders --partition 0 --offset 0 \
  --max-messages 1 --formatter-property print.key=true
```

Check that the single record has key `ORD-101` and event type `ORDER_CREATED`. If you see `PAYMENT_RECEIVED`, compare the two offsets in the replay output and use the earlier one.

Keep the cluster running. In [03. Python applications](../03-python-applications/), checkout and analytics will send and read events with Python.

## Something to think about

The shipping service was offline for two weeks. When it comes back online, some of the older orders are missing from Kafka. What could have happened? How could the team prevent this?
