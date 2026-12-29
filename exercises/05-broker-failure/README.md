# 05. Broker failure

20 minutes: 2 minutes to introduce the lab, 16 minutes to work, 2 minutes to compare results.

Customers are placing orders when a Kafka broker goes offline. Can the checkout service keep publishing orders? Can the shipping team still read them?

Stop any clients from earlier labs. Open five terminals at the repository root. You need Docker Compose, `uv` and [Kafbat UI](http://localhost:8080).

<details>
<summary>Starting here? Prepare the cluster and topic</summary>

In terminal 4, start the cluster and install the Python dependencies:

```bash
docker compose up -d --wait
uv sync --locked
```

You will create `failover` in step 1. You do not need the `orders` topic for this exercise.

</details>

## 1. Find the broker that accepts new orders

Use a separate topic called `failover` with just one partition. Every order goes to the same leader, so you know exactly which broker to stop.

In terminal 4, create `failover` and inspect its partition. Keep this terminal for cluster commands.

```bash
./kafka kafka-topics --create --if-not-exists --topic failover \
  --partitions 1 --replication-factor 3 --config min.insync.replicas=2
./kafka kafka-topics --describe --topic failover
```

Find `Leader` in the row for partition 0. In Kafbat, open **Topics → failover → Overview**. Hover over the replica IDs to find the same leader. Which container runs it?

Before you continue, look for three brokers under **Brokers** and three IDs under `Isr` in terminal 4. `Isr` lists the in-sync replicas.

<details>
<summary>Which container runs the leader?</summary>

```text
Partition: 0    Leader: 3    Replicas: 3,1,2    Isr: 3,1,2
```

In this example, broker 3 accepts writes, so the container to stop is `kafka-3`. Brokers 1 and 2 copy the records from broker 3. Your leader can be different.

</details>

## 2. Follow an order from checkout to shipping

In terminal 1, start the [producer](../../scripts/produce.py) for checkout. It prints `sent` each time Kafka confirms a write. Notice how far apart the timestamps are.

```bash
uv run scripts/produce.py failover
```

In terminal 2, start a test [consumer](../../scripts/consume.py) called `reader` to see which orders reach shipping:

```bash
uv run scripts/consume.py failover monitor reader
```

Pick a new `ORDER_CREATED` event in terminal 1. Find the same `P0` offset in terminal 2. You will repeat this while one broker is down.

In terminal 3, start the watcher. It repeats the inspection from step 1 so you can see when the leader changes.

```bash
./scripts/watch-cluster.sh
```

Note the current `Leader`, `Replicas` and `Isr`. If you stop the leader, will checkout have to wait for that broker to come back?

## 3. Stop the leader while orders are coming in

Leave the producer and consumer running. In terminal 4, replace `kafka-3` with the current leader from terminal 3. The first command saves its name for recovery. The second abruptly stops that container.

```bash
broker=kafka-3
docker compose kill "$broker"
```

Watch terminal 3. Which broker takes over? Keep the failed broker offline. Look for a gap between `sent` timestamps in terminal 1. Can you match a new `ORDER_CREATED` offset in terminals 1 and 2?

<details>
<summary>The output stopped or the watcher printed an error</summary>

Kafka needs time to detect the failure and choose a new leader from the in-sync replicas. The producer and consumer retry automatically. If the CLI was running inside the failed container, the watcher retries on a surviving broker.

If writes stay paused, run `docker compose ps -a` in terminal 4. Use step 4 to restore the stopped broker before trying again.

</details>

Now compare `Replicas` and `Isr` in terminal 3. Which list still includes the stopped broker?

On a topic with hundreds of partitions, how would you find the ones missing an in-sync replica? In terminal 4, try Kafka's `--under-replicated-partitions` filter:

```bash
./kafka kafka-topics --describe --topic failover --under-replicated-partitions
```

You see the same partition row as in the watcher. For example, if you stopped broker 3:

```text
Topic: failover    Partition: 0    Leader: 1    Replicas: 3,1,2    Isr: 1,2
```

The watcher shows every partition in `failover`. The filter shows only *under-replicated* partitions. The only partition in `failover` matches the filter because it has three assigned replicas but only two in sync.

Refresh **Brokers** in Kafbat. Then open **Topics → failover → Overview**. Look for **URP** (under-replicated partitions). One row in terminal 4 means **URP** is 1. What do you expect the filter to show once the stopped broker catches up?

<details>
<summary>Why does Kafka still list three replicas?</summary>

`Replicas` lists the brokers assigned to store the partition. The stopped broker keeps its copy on disk but misses new orders. Only the new leader and its remaining follower appear in `Isr`.

</details>

### Confirm the new leader in the broker logs

While the failed broker is still offline, run this in terminal 5:

```bash
./scripts/watch-logs.sh
```

The script reads `state-change.log` from both surviving brokers and shows changes to the leader and in-sync replicas for `failover`. For example, if you stopped broker 3, you might see:

```text
[Broker id=1] failover-0: Leader, ISR [1,2]
[Broker id=2] failover-0: Current leader is 1
```

Broker 1 reports that it became the leader. Broker 2 confirms that broker 1 is now the leader.

Compare the script's output in terminal 5 with the leader shown in terminal 3. Do both brokers agree? Leave the script running to see when the third replica catches up.

## 4. Restore the third replica

The store kept taking orders during the outage. How can you tell when the returning broker has caught up?

In terminal 4, use the name you saved in step 3 to restart the same container:

```bash
docker compose start "$broker"
```

Watch terminal 3. The container can appear under `Running` before its ID returns to `Isr`. Once all three IDs appear in `Isr`, find the same three IDs in the leader's `ISR` log entry in terminal 5.

In terminal 4, repeat the command from step 3:

```bash
./kafka kafka-topics --describe --topic failover --under-replicated-partitions
```

You can still see partition 0 in terminal 3. The command in terminal 4 only lists under-replicated partitions, so it returns nothing now that all three replicas are back in sync.

Refresh the `failover` overview in Kafbat. Has **URP** dropped to zero? Which broker is the leader now? Is it the one you restarted?

<details>
<summary>Did the original leader have to take over again?</summary>

No. The returning broker copies the records it missed from the new leader. Once it catches up, it can stay a follower.

| After the cluster settles | Healthy | One node down | Recovered |
| --- | --- | --- | --- |
| Brokers | 3 | 2 | 3 |
| Assigned replicas | 3 | 3 | 3 |
| In-sync replicas | 3 | 2 | 3 |
| Under-replicated partitions on `failover` | 0 | 1 | 0 |

</details>

Stop the producer, consumer and watchers with Ctrl+C.

## Debrief: what if a second broker had failed?

In step 3, checkout printed `sent` while one broker was offline. The [producer](../../scripts/produce.py) uses `acks="all"`. Which brokers did it wait for?

Imagine a second broker failed before the first one caught up. Would checkout still get a confirmation? Discuss this without stopping another broker.

<details>
<summary>What does <code>acks=all</code> mean when one broker is down?</summary>

Both surviving replicas had to confirm each write. When you created `failover`, you set `min.insync.replicas=2`. With only one replica in sync, Kafka rejects writes that use `acks=all`.

| `acks` | When the producer considers a send successful |
| --- | --- |
| `0` | It sends the request without waiting for a broker response. |
| `1` | The leader writes locally. A failure before replication can lose the record. |
| `all` | All current in-sync replicas confirm the write. This topic requires at least two. |

</details>

<details>
<summary>Who chooses the new leader?</summary>

The active KRaft controller chooses a new partition leader. Each node in this lab also runs a controller. When you stopped one node, two of the three controllers remained. That gave them the majority needed to agree on the change.

Losing a second node would leave just one controller. With five controllers, three still form a majority after two failures. Each partition still needs enough in-sync replicas to accept writes with `acks=all`.

</details>

<details>
<summary>How does the team restart all three brokers safely?</summary>

Restart one broker at a time. Wait for its replicas to catch up, as you did in step 4, before restarting the next broker. Kubernetes operators such as Strimzi and Koperator can coordinate this rolling restart.

</details>
