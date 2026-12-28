# 02. Your first events

10 minutes: 1 minute to introduce the lab, 8 minutes to work, 1 minute to compare results.

What happens if a customer pays while the shipping service is offline? Restart its consumer to find out, then replay the same events with a new consumer group.

Open two terminals at the repository root. Keep [Kafbat UI](http://localhost:8080) open. Use the `orders` topic from [Exercise 01](../01-meet-your-cluster/).

<details>
<summary>Starting here? Prepare the cluster and topic</summary>

```bash
docker compose up -d --wait
./kafka kafka-topics --create --if-not-exists --topic orders \
  --partitions 3 --replication-factor 3 \
  --config min.insync.replicas=2 --config cleanup.policy=delete
```

</details>

## Read and write live events

In terminal 1, start the consumer for the `shipping` group. Leave it running. If the topic is empty, the consumer waits for new records.

```bash
./kafka kafka-console-consumer --topic orders --group shipping --from-beginning \
  --formatter-property print.partition=true --formatter-property print.offset=true \
  --formatter-property print.key=true --formatter-property print.timestamp=true
```

In terminal 2, start the console producer:

```bash
./kafka kafka-console-producer --topic orders --sync --command-property acks=all \
  --reader-property parse.key=true --reader-property 'key.separator=|'
```

Paste these two lines at the producer prompt. Press Enter after each line. The producer splits each line at `|`. The order ID on the left is the key. The JSON on the right is the value.

```text
ORD-101|{"order_id":"ORD-101","event_type":"ORDER_CREATED","amount":149.99}
ORD-102|{"order_id":"ORD-102","event_type":"ORDER_CREATED","amount":79.99}
```

In terminal 1, write down the partition and offset of the `ORD-101` creation event. You will use both numbers in the last step. Compare them with `ORD-102`. Can the two records have the same offset?

In Kafbat, open **Topics → orders → Messages**. Inspect the key, value and timestamp of one record.

<details>
<summary>Why can both records have offset 0?</summary>

Each partition starts counting at 0. The two orders went to different partitions, so both can have offset 0. To find a record, you need its topic, partition and offset.

</details>

## Stop and restart shipping

After both orders appear in terminal 1, wait at least five seconds for the consumer to save its position. Press Ctrl+C to stop it. Leave the producer running.

In terminal 2, send one more line:

```text
ORD-101|{"order_id":"ORD-101","event_type":"PAYMENT_RECEIVED","amount":149.99}
```

When the prompt returns, stop the producer with Ctrl+C. Refresh the messages in Kafbat. Can you find the payment even though the shipping service was offline?

In terminal 1, restart the `shipping` consumer with the same command as before:

```bash
./kafka kafka-console-consumer --topic orders --group shipping --from-beginning \
  --formatter-property print.partition=true --formatter-property print.offset=true \
  --formatter-property print.key=true --formatter-property print.timestamp=true
```

You should see just `PAYMENT_RECEIVED` for `ORD-101`. Press Ctrl+C to stop the consumer.

<details>
<summary>Why did shipping skip the two orders despite <code>--from-beginning</code>?</summary>

The `shipping` consumer saved its place in each partition after reading the two orders. When it restarted, it picked up where it left off. `--from-beginning` only applies when the group has no saved position for a partition.

</details>

## Replay the orders

Shipping has now read all three events. Which of them can a new consumer group read?

In terminal 1, run the command without `--group shipping`. The console tool creates a new group for this run.

```bash
./kafka kafka-console-consumer --topic orders --from-beginning \
  --formatter-property print.partition=true --formatter-property print.offset=true \
  --formatter-property print.key=true --formatter-property print.timestamp=true
```

Compare the output with your prediction, then press Ctrl+C.

<details>
<summary>Check your prediction</summary>

The new group reads all three events. Kafka keeps the events in `orders` and tracks each group's progress separately. The new group has no saved position, so `--from-beginning` starts it at offset 0 in each partition.

Look at the two lines for `ORD-101`. You always see `ORDER_CREATED` before `PAYMENT_RECEIVED` because Kafka reads that partition in offset order. `ORD-102` is in a different partition, so its position in the output can vary.

</details>

## Read one event by its position

Shipping needs the original `ORDER_CREATED` event for `ORD-101`. Both events for this order have the same key. Use the partition and offset you wrote down to select the creation event.

In terminal 1, replace `--partition 0` and `--offset 0` with your values if they differ. `--max-messages 1` stops the consumer after one record.

```bash
./kafka kafka-console-consumer --topic orders --partition 0 --offset 0 \
  --max-messages 1 --formatter-property print.key=true
```

Check that the single record has key `ORD-101` and event type `ORDER_CREATED`. If you see `PAYMENT_RECEIVED`, compare the two offsets in the replay output and use the earlier one.

Keep the cluster running for [03. Python applications](../03-python-applications/).
