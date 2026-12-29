# 04. Scaling consumers

20 minutes: 2 minutes to introduce the lab, 16 minutes to work, 2 minutes to compare results.

The store expects a rush of orders during a sale. The analytics team wants to run four copies of its consumer. Will all four have work to do?

You need Docker Compose, `uv` and the three-partition `orders` topic. Stop any clients from earlier labs. Open six terminal tabs (1 to 6) at the repository root.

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

## 1. Add consumers to `analytics`

In terminal 1, start the [producer](../../scripts/produce.py). It cycles through three orders and sends one event per second. Leave it running.

```bash
uv run scripts/produce.py orders
```

In terminal 2, start one [consumer](../../scripts/consume.py). It reads from `orders`, joins the `analytics` group and uses `a1` as its client ID.

```bash
uv run scripts/consume.py orders analytics a1
```

The first line starts with `Assigned:` and lists the partitions for `a1`. Watch the partition numbers (`P0`, `P1`, `P2`) in the events. Which partitions does `a1` read from?

In terminal 3, start a second consumer in the same group:

```bash
uv run scripts/consume.py orders analytics a2
```

Wait for `Assigned:` in terminal 3, then look back at terminal 2. Which partitions does `a1` still read? Which went to `a2`?

How will three consumers share the partitions? What about four? Start `a3` in terminal 4 and `a4` in terminal 5, one at a time:

```bash
uv run scripts/consume.py orders analytics a3
uv run scripts/consume.py orders analytics a4
```

After each start, wait for `Assigned:` in the new tab. Watch the earlier consumers too. Which of the four has no events to read?

In terminal 6, ask Kafka how the group split the work:

```bash
./kafka kafka-consumer-groups --describe --group analytics --members --verbose
```

Find the client with `0` under `#PARTITIONS`. Compare `CURRENT-ASSIGNMENT` for the other three with their terminal output.

In [Kafbat](http://localhost:8080), open **Consumers → analytics**. Click **+** next to `orders`. Why do you see four members but only three rows?

<details>
<summary>Why is one consumer idle?</summary>

Within a group, only one consumer reads a given partition at a time. With three partitions, at most three consumers can share the work.

When a consumer joins or leaves, the group redistributes the partitions. This is a rebalance. Reading can pause briefly while it happens.

</details>

### Optional challenge

Note the idle client's ID. Press Ctrl+C in a tab where a consumer is printing events. Run the members command again in terminal 6. Which partition does the previously idle client read now?

## 2. Diagnose missing orders

The shipping team copied the analytics command and changed the client ID to `ship`. Now some orders never appear in the shipping logs. Where did they go?

Keep the producer running. Stop the consumers in terminals 3, 4 and 5 with Ctrl+C. If you stopped `a1` during the challenge, restart it in terminal 2.

In terminal 3, try the shipping team's command:

```bash
uv run scripts/consume.py orders analytics ship
```

After the rebalance, pick a new event in terminal 2. Look for its partition and offset in terminal 3. Why did `a1` see it while `ship` missed it?

Run the members command again in terminal 6. Which group did `ship` join?

<details>
<summary>Hint: compare the group ID and the client ID</summary>

`ship` is the consumer's name. Its group is still `analytics`, so Kafka splits the partitions between `a1` and `ship`. For example, if Kafka assigns `P2` to `ship`, only `ship` sees new events from `P2`.

</details>

In terminal 3, stop `ship` and restart it in its own group, `shipping`:

```bash
uv run scripts/consume.py orders shipping ship
```

Compare the `Assigned:` lines in terminals 2 and 3. Each group now reads all three partitions.

You can see older events scroll by in terminal 3. If `shipping` is a new group, `ship` reads from the beginning of each partition. If you ran Exercise 02, `ship` resumes where `shipping` left off.

Once `ship` catches up, pick a new event in terminal 1. Look for the same partition and offset in terminals 2 and 3.

## 3. Measure the backlog for `shipping`

The shipping team needs to take `ship` offline for maintenance. Orders keep coming in. How many events will `ship` need to process when it returns?

In terminal 3, stop `ship` with Ctrl+C. Leave the producer and `a1` running for at least 10 seconds.

In terminal 6, compare the two groups. Run this command twice, a few seconds apart:

```bash
./kafka kafka-consumer-groups --describe --group shipping --group analytics
```

Follow the row for partition 0 in each group. Which `CURRENT-OFFSET` stays fixed? For `shipping`, subtract `CURRENT-OFFSET` from `LOG-END-OFFSET`. Compare the result with `LAG`.

In Kafbat, open **Consumers → shipping** and expand `orders`. How many events are waiting across all three partitions? Compare your answer with **Total lag**.

<details>
<summary>What does lag tell me?</summary>

Suppose `CURRENT-OFFSET` is 29 and `LOG-END-OFFSET` is 33. The group saved 29 as the next offset to read. The next write goes to 33. That leaves four events to read: offsets 29, 30, 31 and 32.

While `ship` is offline, every new event adds to the lag for `shipping`. The `analytics` group can show a small lag between automatic commits.

</details>

Stop the producer in terminal 1 so the backlog stops growing. In terminal 6, note the `CURRENT-OFFSET` for `shipping` on partition 0.

In terminal 3, restart `ship`:

```bash
uv run scripts/consume.py orders shipping ship
```

Compare the first `P0` offset with your number. Repeat the command in terminal 6 until `shipping` shows zero lag on all three partitions.

## 4. Replay the orders from the beginning

The shipping team wants to review all the orders again. What happens if you restart `ship` now that `shipping` has zero lag?

Keep the producer stopped. In terminal 3, press Ctrl+C and restart `ship` in the same group:

```bash
uv run scripts/consume.py orders shipping ship
```

You see `Assigned:` but no events. Look at the offsets in terminal 6. Where did `shipping` leave off in each partition?

As you saw in step 2, each group saves its own offsets. To replay the orders from the beginning, give `ship` a new group ID. The command below adds a timestamp to `replay-` so each run starts with no saved offsets.

In terminal 3, press Ctrl+C and run:

```bash
uv run scripts/consume.py orders replay-$(date +%s) ship
```

Find the first `P0` event in the replay. Compare its offset with the `CURRENT-OFFSET` for `shipping` in terminal 6.

<details>
<summary>How does the consumer choose where to start?</summary>

The `shipping` group saved its position at the end of each partition. When `ship` rejoins that group, it resumes there and waits for new events.

For partitions with no valid saved offset, the [consumer](../../scripts/consume.py) uses `auto_offset_reset="earliest"`. This tells `ship` to start at the oldest event Kafka still holds in each partition. The replay leaves the offsets for `shipping` unchanged.

</details>

Stop the consumers in terminals 2 and 3 with Ctrl+C. Leave the cluster running for [05. Broker failure](../05-broker-failure/).

## Something to think about

During a Black Friday sale, the analytics team notices that lag keeps growing on one partition while the other two have almost no lag. What could explain this? Would adding more consumers help?
