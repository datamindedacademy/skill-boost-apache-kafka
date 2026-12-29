# Kafka exercises and cheat sheet

[Setup](../SETUP.md) · [Cluster](#cluster) · [Topics](#topics) · [Events](#send-and-read-events) · [Consumer groups](#consumer-groups) · [Offset resets](#reset-a-groups-offsets) · [Replication](#replication) · [Access control](#access-control) · [Python](#kafka-properties-in-python)

## Pick an exercise

Start at the repository root. If you are following the workshop in order, keep the cluster running between labs. Use the last column only when starting a lab on its own.

| Exercise | Time | Terminal tabs | Start here |
| --- | --- | --- | --- |
| [01. Meet your Kafka cluster](01-meet-your-cluster/) | 10 min | 1 | `./scripts/setup.sh 01` |
| [02. Your first events](02-first-events/) | 10 min | 2 | `./scripts/setup.sh 02` |
| [03. Python applications](03-python-applications/) | 15 min | 1 | `./scripts/setup.sh 03` |
| [04. Scaling consumers](04-scaling-consumers/) | 20 min | 6 | `./scripts/setup.sh 04` |
| [05. Broker failure](05-broker-failure/) | 20 min | 5 | `./scripts/setup.sh 05` |
| [Homework: Access control](../homework/01-access-control/) | 10 to 15 min | 1 | Separate [sandbox](#access-control) |

Setup creates `orders` for exercises 02 to 04 if it is missing. Exercises 01 and 05 include topic creation in the lab. You can start any exercise without events from earlier labs.

> [!TIP]
> Need sample data? Once `orders` exists, the [completed producer](../solutions/03-python-applications/producer.py) can send nine events. Each run adds nine more.

```bash
uv run solutions/03-python-applications/producer.py
```

## Cluster

The [wrapper](../kafka) runs Kafka tools inside a running broker container and supplies the bootstrap addresses. It works with one broker down.

| Task | Command |
| --- | --- |
| Start or restore all services | `docker compose up -d --wait` |
| Find a stopped broker | `docker compose ps -a` |
| Read the last 40 lines from broker 1 | `docker compose logs --tail 40 kafka-1` |
| Find the active KRaft controller | `./kafka kafka-metadata-quorum describe --status` |
| Stop the cluster and keep its data | `docker compose stop` |

Open [Kafbat UI](http://localhost:8080) and select **workshop**. For a fresh start, see [reset and cleanup](../SETUP.md#stop-reset-or-remove-the-cluster).

## Topics

**List topics**

```bash
./kafka kafka-topics --list
```

**Create the workshop topic**

```bash
./kafka kafka-topics --create --if-not-exists --topic orders \
  --partitions 3 --replication-factor 3 \
  --config min.insync.replicas=2 --config cleanup.policy=delete
```

**Inspect partitions, leaders and replicas**

```bash
./kafka kafka-topics --describe --topic orders
```

<details>
<summary>How do I delete a practice topic?</summary>

Deleting a topic removes its records. Replace `practice-orders` with the name of a disposable topic you created.

```bash
./kafka kafka-topics --delete --topic practice-orders
```

</details>

## Send and read events

**Terminal 1 · Replay the topic with a new group**

```bash
./kafka kafka-console-consumer --topic orders --from-beginning \
  --formatter-property print.partition=true --formatter-property print.offset=true \
  --formatter-property print.key=true --formatter-property print.timestamp=true
```

The console creates a fresh group when you omit `--group`. Leave it running for live events. Press Ctrl+C to stop.

**Terminal 2 · Start a producer**

```bash
./kafka kafka-console-producer --topic orders --sync --command-property acks=all \
  --reader-property parse.key=true --reader-property 'key.separator=|'
```

Paste this line at the producer prompt. Press Enter, then look for `ORD-101` in terminal 1.

```text
ORD-101|{"order_id":"ORD-101","event_type":"ORDER_CREATED","amount":149.99}
```

**Terminal 1 · Read one record**

Stop the producer and consumer with Ctrl+C in their respective tabs. Use the partition and offset you saw in terminal 1.

```bash
./kafka kafka-console-consumer --topic orders --partition 0 --offset 0 \
  --max-messages 1 --formatter-property print.key=true
```

## Consumer groups

**Start a named consumer** · The arguments are topic, group ID and client ID.

```bash
uv run scripts/consume.py orders analytics a1
```

In another terminal, inspect the group. In Kafbat, open **Consumers → analytics** and expand `orders`.

**Which groups are active?**

```bash
./kafka kafka-consumer-groups --list --state
```

**Which consumer reads each partition?**

```bash
./kafka kafka-consumer-groups --describe --group analytics --members --verbose
```

**How far behind is the group?**

```bash
./kafka kafka-consumer-groups --describe --group analytics
```

| Column | Meaning |
| --- | --- |
| `CURRENT-OFFSET` | The group's saved position: the next offset to read. |
| `LOG-END-OFFSET` | The offset of the next write. |
| `LAG` | `LOG-END-OFFSET` minus `CURRENT-OFFSET` for this partition. |

## Reset a group's offsets

To inspect old events without changing `analytics`, [replay with a new group](#send-and-read-events). To make `analytics` process the events again, reset its saved offsets.

> [!IMPORTANT]
> Stop **every consumer in `analytics`** first. Reprocessing events can repeat database writes or other actions.

**Preview** · Inspect `NEW-OFFSET` for each partition. This leaves the saved offsets unchanged.

```bash
./kafka kafka-consumer-groups --reset-offsets --group analytics \
  --topic orders --to-earliest --dry-run
```

**Apply** · Only run this if you want to rewind `analytics` on `orders`.

```bash
./kafka kafka-consumer-groups --reset-offsets --group analytics \
  --topic orders --to-earliest --execute
```

Describe the group again, then restart its consumer. The group resumes at the oldest available record in each partition. Other groups keep their positions.

## Replication

In [Exercise 05](05-broker-failure/), compare the broker IDs in `Replicas` (assigned copies) and `Isr` (in-sync copies). Open **Topics → failover → Overview** in Kafbat to see the same partition.

**List under-replicated partitions** · An empty result on an existing topic means all its replicas are in sync.

```bash
./kafka kafka-topics --describe --topic failover --under-replicated-partitions
```

| During Exercise 05 | Command |
| --- | --- |
| Follow writes acknowledged by Kafka | `uv run scripts/produce.py failover` |
| Watch the leader and in-sync replicas | `./scripts/watch-cluster.sh` |
| Follow both surviving brokers' logs after stopping the leader | `./scripts/watch-logs.sh` |

## Access control

The [homework](../homework/01-access-control/) uses a separate broker. From the repository root, start the sandbox once. Repeating `start` clears its previous data and rules.

```bash
./homework/01-access-control/sandbox start
```

**Inspect the access control list (ACL) for `analytics`**

```bash
./homework/01-access-control/sandbox admin kafka-acls --list --principal User:analytics
```

<details>
<summary>Grant group access and test the report</summary>

**`admin` · Grant read access to the group `reports`**

```bash
./homework/01-access-control/sandbox admin kafka-acls --add \
  --allow-principal User:analytics --operation Read --group reports
```

**`analytics` · Read the sample order**

```bash
./homework/01-access-control/sandbox analytics kafka-console-consumer \
  --topic orders --group reports --from-beginning --max-messages 1 --timeout-ms 10000
```

</details>

## Kafka properties in Python

The [producer](../solutions/03-python-applications/producer.py) and [consumer](../solutions/03-python-applications/consumer.py) use `kafka-python`. Python runs on your laptop, so `BROKERS` contains `localhost:29092`, `localhost:39092` and `localhost:49092`.

| Kafka property | Python argument | Workshop example |
| --- | --- | --- |
| `bootstrap.servers` | `bootstrap_servers` | `BROKERS` |
| `acks` | `acks` | `"all"` |
| `value.serializer` | `value_serializer` | `JsonSerializer()` |
| `value.deserializer` | `value_deserializer` | `JsonSerializer()` |
| `group.id` | `group_id` | `"analytics"` |
| `client.id` | `client_id` | `"a1"` |
| `auto.offset.reset` | `auto_offset_reset` | `"earliest"` |
| `enable.auto.commit` | `enable_auto_commit` | `False` in Exercise 03 |
| `auto.commit.interval.ms` | `auto_commit_interval_ms` | `1000` in Exercise 04 |

Like `--from-beginning` in the CLI, `auto_offset_reset="earliest"` applies when a partition has no valid saved offset for this group.
