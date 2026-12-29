# 05. Broker failure

**20 minutes** · 2 min introduction · 16 min hands-on · 2 min discussion

Customers are placing orders when a Kafka broker goes offline. Can the checkout service keep publishing orders? Can the shipping team still read them?

You need Docker Compose, `uv` and [Kafbat UI](http://localhost:8080). Stop any clients from earlier labs and open **five terminal tabs** at the repository root.

![Terminal 1 produces orders, 2 consumes them, 3 watches the cluster, 4 runs cluster commands and 5 watches broker logs.](terminals.svg)

<details>
<summary>Starting here? Prepare the cluster and topic</summary>

**Terminal 4 · Start the cluster and install the Python dependencies**

```bash
docker compose up -d --wait
uv sync --locked
```

You will create `failover` in step 1. You do not need the `orders` topic for this exercise.

</details>

## 1. Find the broker that accepts new orders

Use a separate topic called `failover` with just one partition. Every order goes to the same leader, so you know exactly which broker to stop.

**Terminal 4 · Create `failover` and inspect its partition**

```bash
./kafka kafka-topics --create --if-not-exists --topic failover \
  --partitions 1 --replication-factor 3 --config min.insync.replicas=2
./kafka kafka-topics --describe --topic failover
```

1. Find `Leader` in the row for partition 0. Which container runs it?
2. In Kafbat, open **Topics → failover → Overview**. Hover over the replica IDs to find the same leader.

> [!IMPORTANT]
> Before you continue, look for **three brokers** under **Brokers** and **three IDs** under `Isr` in terminal 4. `Isr` lists the in-sync replicas.

<details>
<summary>Which container runs the leader?</summary>

```text
Partition: 0    Leader: 3    Replicas: 3,1,2    Isr: 3,1,2
```

In this example, broker 3 accepts writes, so the container to stop is `kafka-3`. Brokers 1 and 2 copy the records from broker 3. Your leader can be different.

</details>

## 2. Follow an order from checkout to shipping

**Terminal 1 · Start the checkout [producer](../../scripts/produce.py)**

```bash
uv run scripts/produce.py failover
```

The producer prints `sent` each time Kafka confirms a write. Notice how far apart the timestamps are.

**Terminal 2 · Start the shipping [consumer](../../scripts/consume.py)**

```bash
uv run scripts/consume.py failover monitor reader
```

Pick a new `ORDER_CREATED` event in **terminal 1**. Find the same `P0` offset in the output from `reader` in **terminal 2**. You will repeat this while one broker is down.

**Terminal 3 · Watch the cluster**

```bash
./scripts/watch-cluster.sh
```

The watcher repeats the inspection from step 1. Note the current `Leader`, `Replicas` and `Isr`. If you stop the leader, will checkout have to wait for that broker to come back?

## 3. Stop the leader while orders are coming in

> [!IMPORTANT]
> Leave the producer and consumer running. Replace `kafka-3` below with the **current leader** from terminal 3. Stop only that container.

**Terminal 4 · Save the leader's name and stop it abruptly**

```bash
broker=kafka-3
docker compose kill "$broker"
```

Keep the failed broker offline while you compare the output:

| Terminal | What to look for |
| --- | --- |
| **3** · Cluster | Which broker takes over as `Leader`? |
| **1** · Producer | Is there a gap between `sent` timestamps? Find a new `ORDER_CREATED` event. |
| **2** · Consumer | Can you find the same offset as in terminal 1? |

<details>
<summary>The output stopped or the watcher printed an error</summary>

Kafka needs time to detect the failure and choose a new leader from the in-sync replicas. The producer and consumer retry automatically. If the CLI was running inside the failed container, the watcher retries on a surviving broker.

If writes stay paused, run `docker compose ps -a` in terminal 4. Use step 4 to restore the stopped broker before trying again.

</details>

Now compare `Replicas` and `Isr` in **terminal 3**. Which list still includes the stopped broker?

On a topic with hundreds of partitions, how would you find the ones missing an in-sync replica?

**Terminal 4 · Filter for under-replicated partitions**

```bash
./kafka kafka-topics --describe --topic failover --under-replicated-partitions
```

You see the same partition row as in the watcher. For example, if you stopped broker 3:

```text
Topic: failover    Partition: 0    Leader: 1    Replicas: 3,1,2    Isr: 1,2
```

The watcher shows every partition in `failover`. The filter shows only *under-replicated* partitions. The only partition in `failover` matches the filter because it has three assigned replicas but only two in sync.

> [!TIP]
> Refresh **Brokers** in Kafbat. Then open **Topics → failover → Overview**. One row in terminal 4 means **URP** (under-replicated partitions) is 1. What do you expect the filter to show once the stopped broker catches up?

<details>
<summary>Why does Kafka still list three replicas?</summary>

`Replicas` lists the brokers assigned to store the partition. The stopped broker keeps its copy on disk but misses new orders. Only the new leader and its remaining follower appear in `Isr`.

</details>

### Confirm the new leader in the broker logs

**Terminal 5 · Start the log watcher while the broker is offline**

```bash
./scripts/watch-logs.sh
```

The script reads `state-change.log` from both surviving brokers and shows changes to the leader and in-sync replicas for `failover`. For example, if you stopped broker 3, you might see:

```text
[Broker id=1] failover-0: Leader, ISR [1,2]
[Broker id=2] failover-0: Current leader is 1
```

Broker 1 reports that it became the leader. Broker 2 confirms that broker 1 is now the leader.

Compare the script's output in **terminal 5** with the leader shown in **terminal 3**. Do both brokers agree? Leave the script running to see when the third replica catches up.

## 4. Restore the third replica

The store kept taking orders during the outage. How can you tell when the returning broker has caught up?

**Terminal 4 · Restart the container you stopped in step 3**

```bash
docker compose start "$broker"
```

1. In **terminal 3**, wait for all three IDs under `Isr`. The container can appear under `Running` first.
2. In **terminal 5**, find the same three IDs in the leader's `ISR` log entry.

**Terminal 4 · Repeat the filter from step 3**

```bash
./kafka kafka-topics --describe --topic failover --under-replicated-partitions
```

You can still see partition 0 in **terminal 3**. The command in **terminal 4** only lists under-replicated partitions, so it returns nothing now that all three replicas are back in sync.

Refresh the `failover` overview in Kafbat. Has **URP** dropped to zero? Which broker is the leader now? Is it the one you restarted?

<details>
<summary>Did the original leader have to take over again?</summary>

No. The returning broker copies the records it missed from the new leader. Once it catches up, it can stay a follower.

![Example for partition 0: broker 3 leads, broker 1 takes over when 3 goes offline, and broker 3 returns as a follower.](recovery.svg)

| After the cluster settles | Healthy | One node down | Recovered |
| --- | --- | --- | --- |
| Brokers | 3 | 2 | 3 |
| Assigned replicas | 3 | 3 | 3 |
| In-sync replicas | 3 | 2 | 3 |
| Under-replicated partitions on `failover` | 0 | 1 | 0 |

</details>

Stop the producer, consumer and watchers with Ctrl+C.

## Something to think about

The infrastructure team needs to install an operating system update on all three brokers. How could they restart every broker without interrupting checkout?
