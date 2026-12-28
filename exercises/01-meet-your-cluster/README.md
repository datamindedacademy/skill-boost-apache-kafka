# 01. Meet your Kafka cluster

10 minutes: 1 minute to introduce the lab, 8 minutes to work, 1 minute to compare results.

The store needs a place to publish order events. Start three Kafka nodes, create the `orders` topic and find the broker that accepts writes for each partition.

## Start the cluster

Run all commands from the repository root. You need Docker with Compose. Open [compose.yaml](../../compose.yaml) and find `KAFKA_PROCESS_ROLES` and `KAFKA_NODE_ID`.

Each node has two roles. The broker stores records. The controller participates in the quorum that manages cluster metadata. The three controllers elect one active controller.

```bash
docker compose up -d --wait
docker compose ps
```

Make sure that `kafka-1`, `kafka-2`, `kafka-3` and `kafka-ui` are healthy. Open [Kafbat UI](http://localhost:8080), select `workshop` and open **Brokers**. Match the three broker IDs to the Compose file.

<details>
<summary>One service is still starting or the UI shows no brokers</summary>

The first start can take longer while Docker downloads the images. Refresh the UI after the first metrics update. If a service fails, inspect its logs. For example:

```bash
docker compose logs --tail 50 kafka-1
```

</details>

## Create the orders topic

First, run Kafka's topic tool inside a broker container. The bootstrap addresses tell the tool where to ask for cluster metadata.

```bash
docker compose exec kafka-1 /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server kafka-1:19092,kafka-2:19092,kafka-3:19092 --list
```

An empty list is normal on a fresh cluster. The [wrapper](../../kafka) selects a running broker and supplies the addresses. Try the same command with it:

```bash
./kafka kafka-topics --list
```

Predict: with three partitions and a replication factor of three, how many copies of each partition will Kafka store? How many copies will each broker hold?

```bash
./kafka kafka-topics --create --if-not-exists --topic orders \
  --partitions 3 --replication-factor 3 \
  --config min.insync.replicas=2 --config cleanup.policy=delete
```

`--if-not-exists` lets you repeat this step. It leaves an existing topic and its settings unchanged.

## Find the leaders

```bash
./kafka kafka-topics --describe --topic orders
```

In Kafbat, open **Topics → orders → Overview**. Compare partition 0 with the CLI output. Hover over the replica IDs to find its leader. Repeat for partitions 1 and 2.

<details>
<summary>How do I read a partition row?</summary>

```text
Partition: 0    Leader: 1    Replicas: 1,2,3    Isr: 1,2,3
```

In this example, broker 1 accepts writes for partition 0. The other two brokers follow it. `Isr` lists the in-sync replicas, including the leader. Your leader IDs and replica order can differ.

</details>

<details>
<summary>Check your prediction</summary>

Each partition has three replicas, including its leader. Three partitions give nine replicas in total. Each broker stores one copy of each partition. On a healthy cluster, all nine replicas are in sync.

The replication factor sets the number of copies. `min.insync.replicas=2` sets the minimum number of in-sync replicas for writes with `acks=all`.

</details>

Finish when you can name the leader for each partition and explain where the nine replicas live. Leave the cluster running for [02. Your first events](../02-first-events/).

### Optional challenge

Find the active KRaft controller. Is it also the leader of partition 0? Do the roles have to coincide?

<details>
<summary>Command and answer</summary>

```bash
./kafka kafka-metadata-quorum describe --status
```

`LeaderId` identifies the active controller. Each topic partition has its own leader. A combined node can hold both roles, but the elections are separate.

</details>
