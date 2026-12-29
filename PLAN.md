# Skill Boost: Introduction to Apache Kafka

## Audience and goals

This two-hour workshop introduces Apache Kafka 4.4 to data and software engineers who know Docker. It assumes no experience with messaging or streaming.

The central idea: Kafka stores events in a distributed, durable log. Each application can read that log at its own pace.

By the end, participants can:

- Decide when Kafka fits a problem and when a database, queue or batch job is enough.
- Trace an event from producer to consumer. Explain how keys affect partitioning and where Kafka guarantees order.
- Explain offsets, retention, compaction, replay, consumer groups, rebalancing and lag.
- Run a cluster, use the CLI and Kafbat UI, and send and receive JSON events in Python.
- Diagnose missing events. Explain duplicates, delivery guarantees and access control lists (ACLs).
- Observe a broker failure and explain replication, leadership, controller quorum and recovery.

Leave out performance tuning, consensus internals, transaction implementation, production administration, Kubernetes deployment, change data capture and Debezium.

## Schedule

| Time | Activity | Briefing / participant work / debrief (minutes) |
| --- | --- | --- |
| 00:00 to 00:05 | Introduction and setup verification | |
| 00:05 to 00:35 | Kafka fundamentals | |
| 00:35 to 00:45 | 01. Meet your cluster | 1 / 8 / 1 |
| 00:45 to 00:55 | 02. Your first events | 1 / 8 / 1 |
| 00:55 to 01:10 | 03. Python applications | 1 / 12 / 2 |
| 01:10 to 01:30 | 04. Scaling consumers | 2 / 16 / 2 |
| 01:30 to 01:50 | 05. Broker failure | 2 / 16 / 2 |
| 01:50 to 02:00 | Recap, ecosystem and questions | |

Reserve 60 minutes for participants to work. If the group falls behind, shorten broker inspection and CLI exploration, offer the Python solution, and skip the second diagnosis or detailed logs. Keep the failure experiment. Allow a small overrun if needed.

## Story and data

An online store needs to send order updates to shipping, analytics and notifications. What happens if shipping goes offline for an hour?

Use `order_id` as the key on `orders`. Interleave different orders with events such as `ORDER_CREATED`, `PAYMENT_RECEIVED`, `ORDER_SHIPPED` and `ORDER_CANCELLED`.

```json
{
  "event_id": "evt-001",
  "order_id": "ORD-101",
  "event_type": "ORDER_CREATED",
  "customer_id": "C-42",
  "amount": 149.99,
  "timestamp": "2026-12-01T10:00:00Z"
}
```

Keep the event history in `orders` for the retention period. Use a separate `order-status` topic in the compaction diagram to show the latest value per key.

## Local environment

- Target macOS, Linux and Windows through WSL2. Participants need Git, Docker Compose, `uv`, a terminal and an editor. Run Kafka tools in containers.
- Use three `apache/kafka:4.4.0` nodes. Each runs a broker and a KRaft controller. Use plaintext on the local lab network and expose host ports on loopback only.
- Use separate listeners for host clients and Compose services. Give clients all three bootstrap addresses. Connect Kafbat UI 1.5.0 without authentication at `http://localhost:8080`.
- Use replication factor 3, including for consumer offsets. Require two in-sync replicas (ISR) for writes with `acks=all`. Use three partitions for `orders` and one for `failover`.
- Use Python 3.14, `uv`, `kafka-python`, JSON and classic consumer groups. Switch to `confluent-kafka` only if compatibility blocks the exercises.
- Show the full native command once. The `./kafka` wrapper runs Kafka tools with the cluster addresses and works while one broker is down.

## Exercises and completion criteria

### 01. Meet your cluster

Inspect `compose.yaml`, start the cluster, check broker health and open Kafbat UI. Create `orders` with the CLI. Find the leaders and replicas. Explain why three partitions with three replicas each give nine partition replicas.

### 02. Your first events

Start a console consumer. Send events from another terminal. Inspect keys, values, timestamps, partitions and offsets in the UI. Stop consuming, send more events and replay with a new group. Show that reading preserves the records and offsets belong to partitions.

### 03. Python applications

Provide an order generator, polling loop and readable output. Participants complete producer configuration, JSON serialization, key selection and sending. They configure a consumer group, subscribe and deserialize. Change or omit keys and explain the partition distribution.

### 04. Scaling consumers

Run a continuous producer. Add consumers to `analytics` until one of four consumers is idle. Start `shipping` as an independent group. Slow or stop processing and inspect assignment, committed offsets and lag in the CLI and UI.

Diagnose two cases: applications that share a group by mistake, and a consumer that starts at an existing committed offset despite `auto.offset.reset=earliest`. Explain which consumer sees each event and why.

### 05. Broker failure

Create `failover` with one partition. Find its leader, start continuous production and consumption, then abruptly kill that broker. Observe the election, possible interruption and resumed writes. Restart the same container. Verify that the third replica catches up. Leadership can stay on the replacement broker.

| Observation after convergence | Healthy | One node down | Recovered |
| --- | --- | --- | --- |
| Brokers | 3 | 2 | 3 |
| Assigned replicas | 3 | 3 | 3 |
| In-sync replicas | 3 | 2 | 3 |
| Under-replicated partitions on `failover` | 0 | 1 | 0 |

Use `kafka-topics --describe` and Kafbat UI for state. `scripts/watch-cluster.sh` repeats the inspection. `scripts/watch-logs.sh` filters leadership and ISR changes from both surviving nodes.

## Short homework

**ACLs (10 to 15 minutes).** Provide a separate single-node Compose sandbox, disposable SASL/PLAIN identities, KRaft StandardAuthorizer and no published ports. Seed `orders`. Analytics has topic read access but lacks group access. Diagnose the error, grant group read access as administrator, consume and verify that producing is still forbidden.

## Participant materials

- `README.md` introduces the course. `SETUP.md` covers prerequisites, image downloads, dependency installation, a pre-session smoke test, troubleshooting and cleanup.
- `exercises/README.md` lists the labs and a cheat sheet for topics, messages, groups, offset resets, replication, ACLs and cluster commands. Map standard Kafka properties to Python parameters.
- Use `exercises/01-meet-your-cluster/`, `02-first-events/`, `03-python-applications/`, `04-scaling-consumers/` and `05-broker-failure/`.
- Each lab includes timing, goals, scenario, prerequisites, predictions, tasks, verification, collapsible hints and explanations, a short challenge and solutions.
- Support independent starts with `scripts/setup.sh`, `scripts/reset.sh`, prepared data and complete implementations in `solutions/`. Keep the homework in `homework/01-access-control/`.

## Presentation

Use the Dataminded deck skill, the Slidev keynote theme in `slides/slidev/` and a presenter guide in `slides/README.md`. Keep diagrams consistent and mostly static. Show all parts together unless a reveal serves a teaching purpose. Use real workshop screenshots. Include timings, transitions, fallback options and debrief prompts in speaker notes.

The 36 main slides follow this sequence:

| Slides | Story |
| --- | --- |
| 1 to 8 (8 min) | Introduction, goals, shoe order, interested teams, growing integrations, shipping outage, alternatives and the event log. Pause for the opening architecture discussion. |
| 9 to 20 (12 min) | Event anatomy, producers and consumers, topics, ordered partitions, independent reads, retention, compaction and tombstones, scale, keys, ordering, group offsets and shared work. |
| 21 to 28 (10 min) | Brokers, replication, KRaft controllers, ZooKeeper in Kafka 3 and its removal in 4.0, serialization, authentication and encryption, and an analytics ACL example. |
| 29 to 33 | One handoff per lab with path, time limit, tasks, completion criterion and optional challenge. Explain delivery guarantees after lab 03. Introduce rebalance and failure mechanics during the labs. |
| 34 to 36 | Discuss whether Kafka fits 100 orders a day. Place Connect, Streams and Schema Registry in the ecosystem. Close with independent readers of one log, resources and questions. |

List Confluent Cloud, Redpanda (Kafka API compatible), WarpStream (Kafka API compatible, diskless), AutoMQ (diskless Kafka) and Aiven (diskless topics). Aiven led [KIP-1150](https://cwiki.apache.org/confluence/spaces/KAFKA/pages/345377898/KIP-1150+Diskless+Topics). Its implementation is outside Apache Kafka 4.4.

Add the reference appendix last: replication and acknowledgments, delivery guarantees, controller quorum, compaction and CLI commands.

### Instructor-led debriefs

Use the time already allocated after each lab. Keep explanations in the speaker notes and leave the "Something to think about" questions open. For the Stage 6 review, consider one discussion slide after lab 03 and one after lab 05. These would bring the main deck from 36 to 38 slides.

#### After lab 03: What happens when the consumer restarts? (2 minutes)

Proposed slide: Show a timeline for `ORD-201`. The database saves the payment, the consumer crashes, and `commit()` never runs. Ask which event the consumer reads next. Then ask what changes if it commits first.

Speaker notes: The customer paid 99.95 once, but the dashboard shows 199.90. Both entries have the same `event_id`.

- Insert first: the saved offset still points to the payment. A retry can insert it twice (at least once). A unique constraint on `event_id` lets the application ignore duplicate inserts safely. This makes processing idempotent.
- Commit first: a crash before the insert can skip the payment on restart (at most once).
- Kafka transactions can commit Kafka output and input offsets together for exactly-once processing within Kafka. A separate database write needs its own coordination or duplicate handling.

#### After lab 05: Why did checkout keep writing? (2 minutes)

Proposed slide: Show the three replicas of `failover` with one broker offline. Mark the new leader and its in-sync follower. Ask which replicas the producer waited for before printing `sent` with `acks=all`.

Speaker notes: Compare what each setting means for checkout.

| `acks` | When the producer considers a send successful |
| --- | --- |
| `0` | It sends the request without waiting for a broker response. |
| `1` | The leader writes locally. A failure before replication can lose the record. |
| `all` | All current in-sync replicas confirm the write. With `min.insync.replicas=2`, both surviving replicas must confirm. |

Ask what happens if a second node fails before the first catches up. Do not stop another broker. One in-sync replica cannot satisfy the minimum for `acks=all`. The cluster also loses its controller majority.

Each node runs a KRaft controller. With two of three controllers available, the active controller can still choose a new partition leader. Five controllers can lose two and retain a majority, but each partition still needs enough in-sync replicas for writes.

Presenter reference for follow-up questions: Strimzi and Koperator can coordinate rolling restarts, one broker at a time. Wait for replicas to catch up before restarting the next broker.

## Implementation and review

| Stage | Deliverable | Checkpoint |
| --- | --- | --- |
| 0 | Save the plan | |
| 1 | Compose, Kafbat UI, CLI wrapper and Python compatibility | Infrastructure review |
| 2 | Labs 01 to 03 and solutions | |
| 3 | Labs 04 and 05, troubleshooting and observation scripts | Exercise review |
| 4 | Access control homework | |
| 5 | Participant materials, cheat sheet, setup and reset | |
| 6 | Slidev theme, refined storyline and three sample slides | Presentation review |
| 7 | Full deck and presenter notes | |
| 8 | End-to-end walkthrough, timing and corrections | |
| 9 | Technical appendix | Final review |

Stage 1 acceptance: verify all three nodes, UI connectivity, host and container listeners, topic configuration and wrapper commands. Test JSON round trips, group assignment, offset commits, single-broker failure and recovery. Measure local resource use and verify cleanup and repeated startup.

References: [Kafka 4.4 Getting Started](https://kafka.apache.org/44/getting-started/), [Apache Compose examples](https://github.com/apache/kafka/tree/4.4.0/docker/examples), [Kubernetes Skill Boost](https://github.com/datamindedacademy/skill-boost-kubernetes-intro).
