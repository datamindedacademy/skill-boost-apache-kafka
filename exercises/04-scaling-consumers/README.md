# 04. Scaling consumers

**20 minutes** · 2 min introduction · 16 min hands-on · 2 min discussion

The store expects a rush of orders during a sale. The analytics team wants to run four copies of its consumer. Will all four have work to do?

You need Docker Compose, `uv` and the three-partition `orders` topic.

<details>
<summary>Starting here? Prepare the cluster and topic</summary>

```bash
docker compose up -d --wait
./kafka kafka-topics --create --if-not-exists --topic orders \
  --partitions 3 --replication-factor 3 \
  --config min.insync.replicas=2 --config cleanup.policy=delete
uv sync --locked
```

</details>

Stop any clients from earlier labs. For step 1, open **six terminal tabs** at the repository root:

![Terminal 1 runs the producer. Terminals 2, 3, 4 and 5 run consumers a1, a2, a3 and a4. Terminal 6 inspects the group.](terminals.svg)

## 1. Add consumers to `analytics`

**Terminal 1 · Start the [producer](../../scripts/produce.py)**

```bash
uv run scripts/produce.py orders
```

Leave it running. It cycles through three orders and sends one event per second.

**Terminal 2 · Start the first [consumer](../../scripts/consume.py)**

```bash
uv run scripts/consume.py orders analytics a1
```

The arguments are the topic (`orders`), group ID (`analytics`) and client ID (`a1`).

The first line starts with `Assigned:` and lists the partitions for `a1`. Watch the partition numbers (`P0`, `P1`, `P2`) in the events. Which partitions does `a1` read from?

**Terminal 3 · Add a second consumer to the same group**

```bash
uv run scripts/consume.py orders analytics a2
```

> [!TIP]
> When `Assigned:` appears in **terminal 3**, look back at **terminal 2**. Which partitions did `a1` keep? Which went to `a2`?

How will three consumers share the partitions? What about four? Add them one at a time. After each start, wait for `Assigned:` and watch the earlier consumers too.

**Terminal 4 · Add `a3`**

```bash
uv run scripts/consume.py orders analytics a3
```

**Terminal 5 · Add `a4`**

```bash
uv run scripts/consume.py orders analytics a4
```

Which of the four has no events to read?

**Terminal 6 · Inspect the group**

```bash
./kafka kafka-consumer-groups --describe --group analytics --members --verbose
```

Find the client with `0` under `#PARTITIONS`. Compare `CURRENT-ASSIGNMENT` for the other three with their terminal output.

In [Kafbat](http://localhost:8080), open **Consumers → analytics**. Click **+** next to `orders`. Why do you see four members but only three rows?

<details>
<summary>Why is one consumer idle?</summary>

Within a group, only one consumer reads a given partition at a time. With three partitions, at most three consumers can share the work. Here is one possible assignment:

![Example assignment: a1 reads P0, a2 reads P1, a3 reads P2 and a4 is idle.](assignment.svg)

When a consumer joins or leaves, the group redistributes the partitions. This is a rebalance. Reading can pause briefly while it happens.

</details>

### Optional challenge

Note the idle client's ID. Press Ctrl+C in a tab where a consumer is printing events. Run the members command again in terminal 6. Which partition does the previously idle client read now?

## 2. Diagnose missing orders

The shipping team copied the analytics command and changed the client ID to `ship`. Now some orders never appear in the shipping logs. Where did they go?

> [!IMPORTANT]
> **Keep the producer and `a1` running.** Stop the consumers in terminals 3, 4 and 5 with Ctrl+C. If you stopped `a1` during the challenge, restart it in terminal 2.

**Terminal 3 · Try the shipping team's command**

```bash
uv run scripts/consume.py orders analytics ship
```

1. After the rebalance, pick a new event in **terminal 2**. Look for its partition and offset in **terminal 3**. Why did `a1` see it while `ship` missed it?
2. Run the members command again in **terminal 6**. Which group did `ship` join?

<details>
<summary>Hint: compare the group ID and the client ID</summary>

`ship` is the consumer's name. Its group is still `analytics`, so Kafka splits the partitions between `a1` and `ship`. For example, if Kafka assigns `P2` to `ship`, only `ship` sees new events from `P2`.

</details>

**Terminal 3 · Press Ctrl+C and restart `ship` in its own group**

```bash
uv run scripts/consume.py orders shipping ship
```

Compare the `Assigned:` lines in **terminals 2 and 3**. Each group now reads all three partitions.

You can see older events scroll by in terminal 3. If `shipping` is a new group, `ship` reads from the beginning of each partition. If you ran Exercise 02, `ship` resumes where `shipping` left off.

> [!TIP]
> Once `ship` catches up, pick a new event in **terminal 1**. Look for the same partition and offset in **terminals 2 and 3**.

## 3. Measure the backlog for `shipping`

The shipping team needs to take `ship` offline for maintenance. Orders keep coming in. How many events will `ship` need to process when it returns?

In **terminal 3**, stop `ship` with Ctrl+C. Leave the producer and `a1` running for at least 10 seconds.

**Terminal 6 · Run this command twice, a few seconds apart**

```bash
./kafka kafka-consumer-groups --describe --group shipping --group analytics
```

1. Find partition 0 in each group. Which `CURRENT-OFFSET` stays fixed?
2. For `shipping`, subtract `CURRENT-OFFSET` from `LOG-END-OFFSET`. Compare the result with `LAG`.
3. In Kafbat, open **Consumers → shipping** and expand `orders`. How many events are waiting across all three partitions? Compare your answer with **Total lag**.

<details>
<summary>What does lag tell me?</summary>

| `CURRENT-OFFSET` | `LOG-END-OFFSET` | `LAG` |
| --- | --- | --- |
| 29 (next read) | 33 (next write) | 33 − 29 = 4 |

In this example, four events are waiting at offsets 29, 30, 31 and 32.

While `ship` is offline, every new event adds to the lag for `shipping`. The `analytics` group can show a small lag between automatic commits.

</details>

Stop the producer in **terminal 1** so the backlog stops growing. In **terminal 6**, note the `CURRENT-OFFSET` for `shipping` on partition 0.

**Terminal 3 · Restart `ship`**

```bash
uv run scripts/consume.py orders shipping ship
```

Compare the first `P0` offset with your number. Repeat the command in **terminal 6** until `shipping` shows zero lag on all three partitions.

## 4. Replay the orders from the beginning

The shipping team wants to review all the orders again. What happens if you restart `ship` now that `shipping` has zero lag?

Keep the producer stopped.

**Terminal 3 · Press Ctrl+C and restart `ship` in the same group**

```bash
uv run scripts/consume.py orders shipping ship
```

You see `Assigned:` but no events. Look at the offsets in **terminal 6**. Where did `shipping` leave off in each partition?

As you saw in step 2, each group saves its own offsets. To replay the orders from the beginning, give `ship` a new group ID. The command below adds a timestamp to `replay-` so each run starts with no saved offsets.

**Terminal 3 · Press Ctrl+C and restart `ship` in a new group**

```bash
uv run scripts/consume.py orders replay-$(date +%s) ship
```

Find the first `P0` event in the replay. Compare its offset with the `CURRENT-OFFSET` for `shipping` in **terminal 6**.

<details>
<summary>How does the consumer choose where to start?</summary>

The `shipping` group saved its position at the end of each partition. When `ship` rejoins that group, it resumes there and waits for new events.

For partitions with no valid saved offset, the [consumer](../../scripts/consume.py) uses `auto_offset_reset="earliest"`. This tells `ship` to start at the oldest event Kafka still holds in each partition. The replay leaves the offsets for `shipping` unchanged.

</details>

Stop the consumers in **terminals 2 and 3** with Ctrl+C. Leave the cluster running for [05. Broker failure](../05-broker-failure/).

## Something to think about

During a Black Friday sale, the analytics team notices that lag keeps growing on one partition while the other two have almost no lag. What could explain this? Would adding more consumers help?
