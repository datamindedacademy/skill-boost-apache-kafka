# 01. Meet your Kafka cluster

**10 minutes** · 1 min introduction · 8 min hands-on · 1 min discussion

The store is about to accept its first online order. If one server goes offline, where can the team find another copy of that order?

You need Docker with Compose. Open **one terminal** at the repository root.

## 1. Meet the three brokers

**Terminal · Start the cluster**

```bash
docker compose up -d --wait
docker compose ps
```

Wait until `kafka-1`, `kafka-2`, `kafka-3` and `kafka-ui` are healthy.

**Kafbat · Find the brokers**

1. Open [Kafbat UI](http://localhost:8080) and select **workshop → Brokers**.
2. Match each broker ID to `KAFKA_NODE_ID` in [compose.yaml](../../compose.yaml).
3. Find `KAFKA_PROCESS_ROLES`. Which two jobs does each Kafka node do?

> [!TIP]
> Compare `docker compose ps` with the **Brokers** page. Why does Docker show four containers while Kafbat shows three brokers?

<details>
<summary>What does each container do?</summary>

`kafka-ui` runs Kafbat. Each of the three Kafka nodes has two jobs:

- As a broker, it stores records.
- As a controller, it helps track which brokers and partitions exist. The three controllers form a quorum and elect one active controller.

</details>

<details>
<summary>One service is still starting or the UI shows no brokers</summary>

The first start can take longer while Docker downloads the images. Refresh the UI after the first metrics update. If a service fails, inspect its logs. For example:

```bash
docker compose logs --tail 50 kafka-1
```

</details>

## 2. Give checkout a place to publish orders

The checkout service will send order updates to a topic called `orders`. Does it exist yet?

**Terminal · List topics from inside `kafka-1`**

```bash
docker compose exec kafka-1 /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server kafka-1:19092,kafka-2:19092,kafka-3:19092 --list
```

An empty list is normal on a fresh cluster. The three bootstrap addresses tell the tool how to reach Kafka.

**Terminal · Try the [wrapper](../../kafka)**

```bash
./kafka kafka-topics --list
```

The wrapper picks a running broker and supplies the addresses for you. You will use it for the rest of the workshop.

> [!NOTE]
> The store wants three partitions and three copies of each partition. Before you create the topic, predict how many copies Kafka will store in total. How many will each broker hold?

**Terminal · Create `orders` with a replication factor of three**

```bash
./kafka kafka-topics --create --if-not-exists --topic orders \
  --partitions 3 --replication-factor 3 \
  --config min.insync.replicas=2 --config cleanup.policy=delete
```

`--if-not-exists` lets you repeat this step. It leaves an existing topic and its settings unchanged.

## 3. Find the copies of an order

Suppose the first order goes to partition 0. Which broker accepts the write? Which brokers keep the other copies?

**Terminal · Inspect the partitions**

```bash
./kafka kafka-topics --describe --topic orders
```

Find `Leader` and `Replicas` in the row for partition 0.

**Kafbat · Compare the replica IDs**

Open **Topics → orders → Overview** and hover over the replica IDs. Can you find the same leader?

<details>
<summary>How do I read a partition row?</summary>

```text
Partition: 0    Leader: 1    Replicas: 1,2,3    Isr: 1,2,3
```

Here, broker 1 accepts the order. Brokers 2 and 3 copy it from broker 1. Each copy is a replica. `Isr` lists the replicas that are in sync, including the leader. Your leader can be different.

</details>

Find the leaders of partitions 1 and 2 as well. Now pick one broker ID and count how often it appears under `Replicas` across all three rows. Does that match your prediction?

<details>
<summary>Does Kafka store nine copies of each order?</summary>

Each order event goes to one partition, so Kafka stores three copies of that event. Across all three partitions, there are nine partition replicas. Here is one possible assignment:

![Each row is one partition with a leader and two followers. Each broker stores one copy of all three partitions.](replicas.svg)

The topic also has `min.insync.replicas=2`. A producer using `acks=all` needs at least two replicas in sync to write. You will test this by stopping a broker in [Exercise 05](../05-broker-failure/).

</details>

### Optional challenge

The cluster has one active KRaft controller. Each partition has a leader. Is the active controller also the leader of partition 0 on your cluster?

<details>
<summary>Command and answer</summary>

```bash
./kafka kafka-metadata-quorum describe --status
```

Compare `LeaderId` with `Leader` for partition 0. The same node can hold both roles, but Kafka chooses them separately.

</details>

Leave the cluster running for [02. Your first events](../02-first-events/).

## Something to think about

All three brokers run on your laptop. What happens to your orders if the laptop stops working? How would you set up the cluster differently in production?
