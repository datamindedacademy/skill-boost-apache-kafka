---
theme: dataminded-keynote
title: Introduction to Apache Kafka
fonts:
  provider: none
layout: cover
occasion: Dataminded Academy
speaker: Adrián Salazar
---

<div class="workshop">Skill Boost</div>

# Introduction to <br>**Apache Kafka**

<img class="kafka-mark" src="./images/apachekafka.svg" alt="" />

<style>
.workshop { font-size: 21px; margin-bottom: 12px; }
.kafka-mark { position: absolute; top: -10px; left: 126%; width: 36%; filter: invert(1); }
</style>

<!--
0:30 · Welcome

A customer buys a pair of shoes. Just before the payment goes through, the shipping service goes offline. An hour later, the warehouse still needs to know which box to send.

Today we will follow that payment through Kafka. First, we will make sure your laptop can send an order and read it back.
-->

---

# What you will **learn today**

<div class="figure">
  <div class="row equal">
    <div class="box k-write"><i class="i-mdi-cart-outline"/>Send an order</div>
    <div class="box k-log"><i class="i-mdi-history"/>Replay a payment</div>
    <div class="box k-read"><i class="i-mdi-server-network"/>Stop a broker</div>
  </div>
  <strong class="k-key">./scripts/setup.sh</strong>
  <img src="./images/setup.png" alt="Setup confirms nine in-sync replicas, three orders read back and Ready for exercise 01." style="width: 720px; margin: auto; border-radius: 12px" />
  <div class="hint"><a href="http://localhost:8080">Kafbat UI</a> · <a href="https://github.com/datamindedacademy/skill-boost-apache-kafka/tree/main/exercises">Exercises and cheat sheet</a></div>
</div>

<!--
4:30 · Start the setup check now. Begin the story at 00:05.

Run `./scripts/setup.sh` from the repository root with Docker running. If you already have the success message, open Kafbat and the exercise index. The script uses a temporary topic. It leaves the lab data alone.

We will trace one event in the terminal and in Python, see which applications receive it, and find out what happens when a server disappears. By the end you will have enough evidence to decide whether this store needs Kafka.

We have five labs. Keep the cluster running between them. Each README has hints you can open as needed. Keep the cheat sheet in a second tab.

If setup fails, use SETUP.md or pair up for the first lab. Save individual troubleshooting for the work period. Start with the order confirmation.
-->

---
layout: text-left
---

# A customer buys a **pair of shoes**

<div class="receipt">
  <strong>Order confirmed</strong>
  <span class="k-key">ORD-101</span> · 149.99
</div>

::visual::

<img class="order-photo" src="./images/shoes.jpg" alt="A pair of multicolored sneakers" />

<!--
0:15 · 00:05

The store accepts order ORD-101 for 149.99. The customer sees this confirmation. Behind the scenes, several teams need to follow the order.
-->

---

# Several teams need the **order**

<StoreLinks />

<!--
0:20

When the customer pays, shipping can release the parcel, analytics can count the sale and notifications can email the receipt. One way to do that is to have checkout call each service directly.
-->

---

# Each integration adds a **dependency**

<StoreLinks expanded />

<!--
0:25

Each service has its own API and response. Checkout now needs to know how long to wait, which failures to retry and whether the previous attempt succeeded. For a new reporting service, someone has to change checkout again. One of these calls is about to fail.
-->

---

# Shipping goes **offline**

<StoreLinks expanded offline />

<!--
0:20

Payment succeeds. The warehouse is offline for the next hour. Checkout still owes the customer a confirmation, and somewhere we need a durable record of the payment for shipping to find later. We have several choices.
-->

---

# How can we **deliver the updates**?

<div class="figure">
  <div class="matrix narrow" style="grid-template-columns: 175px 340px 1fr">
    <strong>Direct API</strong><div class="box k-muted">Checkout → Shipping</div><span>Immediate response</span>
    <strong>Batch job</strong><div class="box k-muted">Database → Daily report</div><span>Updates can wait</span>
    <strong>Work queue</strong><div class="box k-muted">Task → Queue → Worker</div><span>One worker per task</span>
    <strong>Event log</strong><div class="box k-log">History → Several readers</div><span>Independent replay</span>
  </div>
</div>

<!--
1:00 · Explain the choices without taking a vote.

An API call works well when we need an immediate answer, for example to authorize the payment. For tomorrow's sales report we can query the orders database overnight. A work queue can hold a packing task until a worker is available.

In our example, several applications need the same payment. Each must be able to catch up independently. A team that joins tomorrow might need yesterday's orders too. A retained log gives those readers a common history. That is the part of the problem we will explore with Kafka.
-->

---
layout: statement
---

# Kafka stores events in a <br>**distributed, durable log**.

Each application can read that log at its own pace.

<!--
0:40 · The event log

Think of a log as a history of what happened. Checkout adds a record when the customer pays. Analytics can count the sale straight away. Shipping can read that same record an hour later.

In our cluster, Kafka keeps copies on several servers. That is how the payment can survive the loss of one server. We will see this in the last exercise.

Let us look at the order that checkout recorded.
-->

---

# What is an **event**?

<div class="figure">
  <div class="matrix" style="grid-template-columns: 150px 1fr; text-align: left; margin: auto; width: 695px">
    <strong>Key</strong><div class="box k-write k-key">ORD-101</div>
    <strong>Value</strong><div class="box k-log k-key" style="white-space: pre; font-size: 17px">{<br>  "event_id": "evt-001",<br>  "order_id": "ORD-101",<br>  "event_type": "ORDER_CREATED",<br>  "amount": 149.99<br>}</div>
    <strong>Timestamp</strong><div class="box k-muted k-key">2026-12-01T10:00:00Z</div>
  </div>
</div>

<!--
1:00 · 00:08

An event records something that happened. Here checkout created an order. The key says which order this update belongs to. The value carries the details. This is an abbreviated JSON example. The Python application adds a customer ID and its own timestamp.

Kafka records have a timestamp too. The producer normally supplies it. The event ID in the value is ours: it identifies this particular creation event. Payment for the same order has the same order ID and a different event ID.

Follow that payment from checkout to the three readers.
-->

---
layout: default
---

# **Producers** write. **Consumers** read.

<OrderFlow />

<!--
0:45 · Follow the payment from left to right

Checkout is the producer. It writes one payment event for ORD-101 to Kafka. The three applications on the right are consumers. Each asks Kafka for events when it is ready.

Shipping releases the parcel. Analytics counts the sale. The notification service sends the receipt. If shipping is offline, the other two can keep reading.

The name in the middle, orders, tells checkout where to write and the consumers where to read. Kafka calls that a topic.
-->

---

# Events belong to **topics**

<div class="figure">
  <div class="row">
    <div class="box k-write"><i class="i-mdi-cart-outline"/>Checkout<small class="k-key">ORD-101 · Paid</small></div>
    <span class="flow-arrow">⟶</span>
    <div class="group" style="width: 420px">
      <div class="record-label">Apache Kafka</div>
      <div class="matrix k-key">
        <div class="box k-muted">inventory</div>
        <div class="box k-log">orders</div>
        <div class="box k-muted">payments</div>
      </div>
    </div>
  </div>
</div>

<!--
0:45

A topic is a named stream of records. We choose what belongs together. For our store, creating an order, paying for it and shipping it are all changes to an order. They go to orders.

The finance team could keep a separate payments topic for settlement details. The warehouse could publish stock changes to inventory. Those two are examples. The first topic we create today is orders. Zoom in on how Kafka stores its records.
-->

---

# A partition is an **ordered log**

<div class="figure">
  <strong>orders · Partition 0</strong>
  <div class="log-row" style="--slots: 4">
    <div class="box k-log">ORD-101<small>Created</small></div>
    <div class="box k-log">ORD-101<small>Paid</small></div>
    <div class="box k-log">ORD-205<small>Created</small></div>
    <div class="box k-write">ORD-205<small>Paid</small></div>
    <span class="record-label">Offset 0</span><span class="record-label">Offset 1</span><span class="record-label">Offset 2</span><strong style="color:var(--green)">New · Offset 3</strong>
  </div>
  <div class="hint">Kafka appends each new record at the end →</div>
</div>

<!--
1:30 · Start with one partition.

A topic consists of one or more partitions. Follow this one from left to right. Kafka assigns the first record offset zero. An offset is the position of a record in this partition.

When the first customer pays, Kafka adds another record at offset one. The original creation event is still there. Now another order arrives. Its payment takes offset three. We can go back to orders, partition zero, offset zero and find the original order while Kafka still holds it.

An order ID can repeat throughout the history. An offset identifies one record within this partition. Keep that distinction in mind when we stop shipping.
-->

---

# Consumers read **independently**

<div class="figure">
  <div class="matrix narrow" style="grid-template-columns: 128px repeat(3, 1fr)">
    <span/><strong>Order placed</strong><strong>Customer pays</strong><strong>One hour later</strong>
    <strong>Partition 0</strong><div class="box k-log" style="grid-column: 2/5">Offset 0 · Order created</div>
    <div class="box k-log" style="grid-column: 3/5">Offset 1 · Payment received</div>
    <strong>Analytics</strong><div class="box k-read">Reads 0</div><div class="box k-read">Reads 1</div><div class="box k-muted">Up to date</div>
    <strong>Shipping</strong><div class="box k-read">Reads 0</div><div class="box k-idle">Offline</div><div class="box k-read">Reads 1</div>
  </div>
</div>

<!--
1:30 · Trace ORD-101 across the top, then each reader.

Both applications saw the original order. Shipping goes offline before the customer pays. The payment arrives at offset one. Analytics reads the payment straight away. Reading it leaves the payment in the partition.

An hour later shipping reconnects. It saved its place after reading the order, so it can fetch the payment. The customer gets the shoes and the sale still counts in the report.

A new analytics application could even start with the original order and replay the history. There is a limit to how far back it can go.
-->

---

# **Retention** limits the available history

<div class="figure">
  <strong>Example: seven days of order history</strong>
  <div class="row" style="gap: 10px">
    <div class="box k-muted" style="width: 218px">Older segments<small>Eligible for deletion</small></div>
    <div style="border-left: 3px dashed #875010; height: 120px"/>
    <div class="box k-log" style="flex: 1">Retained events<small>Available for replay</small></div>
  </div>
  <div class="row hint" style="justify-content: space-between; margin-left: 198px"><span>7 days ago</span><span class="wire"/><span>Now →</span></div>
</div>

<!--
1:00

For a topic with the delete policy, Kafka can remove old data based on time or size. Here we use seven days as an example, with no tighter size limit. Kafka cleans up whole log segments, so an individual event has no precise expiration time.

Reading does not start that clock. A slow reader cannot keep data indefinitely by leaving it unread. Replay starts no earlier than the oldest available record. Sometimes a team cares only about the latest status for each order.
-->

---

# **Compaction** keeps the latest value per key

<div class="figure">
  <div class="matrix narrow" style="grid-template-columns: 174px repeat(4, 1fr)">
    <strong class="k-key">orders</strong><div class="box k-write">101 · Created</div><div class="box k-read">102 · Created</div><div class="box k-write">101 · Paid</div><div class="box k-write">101 · Shipped</div>
    <strong class="k-key">order-status</strong><div class="box k-muted"><s>101 · Created</s></div><div class="box k-read">102 · Created</div><div class="box k-muted"><s>101 · Paid</s></div><div class="box k-write">101 · Shipped</div>
  </div>
  <div class="row" style="margin-top: 15px">
    <div class="box k-idle k-key">102 → null</div><span class="flow-arrow">→</span><span>A tombstone marks key 102 for deletion.</span>
  </div>
</div>

<!--
1:30

These are separate topics. Our orders topic retains the history for its retention period. Imagine a second topic, order-status, with the same updates as status values. The keys here abbreviate ORD-101 and ORD-102.

Kafka periodically cleans the compacted log. It can remove older values for the same key. After cleanup we still know that 101 shipped and 102 was created. The offsets of surviving records stay the same. Multiple versions can coexist until cleanup runs.

A key with a null value is a tombstone. It tells readers to remove that key. Kafka can eventually remove the marker too. We will use orders in the labs. Now look at how that topic handles more traffic.
-->

---

# One topic can span **multiple partitions**

<div class="figure">
  <div class="matrix" style="grid-template-columns: 145px repeat(4, 1fr)">
    <strong class="k-key">orders</strong><span class="record-label" v-for="n in 4" :key="n">Offset {{ n - 1 }}</span>
    <template v-for="(size, p) in [4, 2, 3]" :key="p">
      <strong>Partition {{ p }}</strong>
      <div v-for="n in 4" :key="n" class="box" :class="n <= size ? 'k-log' : 'k-muted'">{{ n <= size ? `P${p} · ${n - 1}` : '·' }}</div>
    </template>
  </div>
  <div class="hint">Each partition has its own offsets.</div>
</div>

<!--
1:00 · 00:16

Three partitions let Kafka spread the work. Different servers can handle writes in parallel, and different readers can process different partitions at the same time.

Each row is its own log. All three have an offset zero. P1 at offset zero and P2 at offset zero are different records. The logs can grow at different rates. A producer sending a payment has to choose one of these rows.
-->

---

# The **key** guides partition selection

<div class="figure">
  <div class="row" style="gap: 32px">
    <div v-for="(counts, i) in [[3,3,3],[0,0,9]]" :key="i" style="flex: 1">
      <strong class="k-key">{{ i ? 'key = store-1' : 'key = order_id' }}</strong>
      <div v-for="(count, p) in counts" :key="p" class="row" style="margin-top: 18px">
        <strong>P{{ p }}</strong>
        <div class="log-row" style="gap: 4px; flex: 1">
          <span v-for="n in 9" :key="n" :style="{height: '30px', borderRadius: '4px', background: n > count ? '#ececf3' : i ? 'var(--kn-violet)' : 'var(--green)'}"/>
        </div>
        <strong>{{ count }}</strong>
      </div>
    </div>
  </div>
  <div class="hint">Exercise 03 · One block per event. The store key creates <strong>partition skew</strong>.</div>
</div>

<!--
1:30 · Partition skew

The Python producer turns the key into bytes. Its default partitioner hashes those bytes to choose one partition. With the same partitioner, key encoding and partition count, a given key goes to the same partition.

Our three order IDs happen to land in three different partitions. Different keys can share a partition too. Now use store-1 for every event. The value still has the correct order ID, but all nine records land on P2. That uneven distribution is partition skew. Under heavy traffic P2 can become a hot partition.

Moving P2 to a different broker moves the work. It cannot split that key across the three partitions. The choice of key also affects which updates arrive in order.
-->

---

# Kafka preserves order **within a partition**

<div class="figure">
  <div class="matrix narrow" style="grid-template-columns: 70px repeat(3, 1fr)">
    <span/><span class="record-label">First</span><span class="record-label">Next</span><span class="record-label">Last</span>
    <template v-for="(order, p) in ['ORD-205', 'ORD-201', 'ORD-203']" :key="p">
      <strong>P{{ p }}</strong>
      <div v-for="step in ['Created', 'Paid', 'Shipped']" :key="step" class="box" :class="p === 1 ? 'k-write' : 'k-muted'">{{ order }}<small>{{ step }}</small></div>
    </template>
  </div>
  <div class="hint">Read across each row. Different rows can arrive in any order.</div>
</div>

<!--
1:30

Our producer interleaves three orders. First it sends all three creation events, then all three payments, then all three shipping updates. Follow ORD-201 along P1. The consumer reads creation before payment and payment before shipment, in the order Kafka appended them.

The consumer could read all of P1 before it sees the first update from P2. Offset two in P1 tells us nothing about time in P2. Kafka does not sort by business timestamp or repair an event that the producer sent late.

Now think back to the shipping outage. When shipping comes back an hour later, how does it know where to pick up in each partition?
-->

---

# Where does **shipping** resume?

<div class="figure" style="gap: 16px">
  <div>One or more consumers with the same group ID form a <strong>consumer group</strong>.</div>
  <span class="record-label">orders · Partition 0</span>
  <div class="log-row" style="--slots: 7">
    <span class="record-label" v-for="n in 7" :key="n">Offset {{ n-1 }}</span>
    <div v-for="letter in 'ABCDEFG'" :key="letter" class="box k-log">{{ letter }}</div>
    <div style="grid-column: 3; color:var(--green)"><strong class="k-key">↑<br>shipping</strong><br>Next: 2</div>
    <div style="grid-column: 6; color:var(--blue)"><strong class="k-key">↑<br>analytics</strong><br>Next: 5</div>
  </div>
  <div class="hint">Each group saves the next offset to read in each partition.</div>
</div>

<!--
2:00 · Allow time to follow each marker.

Shipping processed A and B before it went offline. While it was away, analytics got as far as E. Kafka needs to remember two different places in the same partition.

The shipping consumer gives Kafka a name for its progress: `shipping`. That name is the group ID. Even a single consumer can form a consumer group. Analytics uses a different ID, `analytics`, so its progress stays separate.

Before the outage, shipping saved 2, the next offset to read. We call that committing an offset. When the consumer restarts with the same group ID, it resumes at C. Analytics committed 5 and resumes at F. Kafka keeps these positions for each partition of each topic.

With a valid commit, the group resumes there. If the group has no valid position, the reset policy applies. Our clients use earliest to start at the oldest available record in that partition. A fresh group can replay without changing either marker.

So far each group has just one consumer. Now the store gets busier and analytics starts a second consumer with the same group ID.
-->

---

# Consumers in a group **share partitions**

<div class="figure">
  <div class="matrix narrow" style="grid-template-columns: 140px repeat(3, 1fr)">
    <strong class="k-key">orders</strong><div v-for="p in 3" :key="p" class="box k-log">P{{ p-1 }}</div>
    <span/><span v-for="p in 3" :key="p" class="flow-arrow">↓</span>
    <strong class="k-key">analytics</strong><div class="box k-read" style="grid-column: span 2">Consumer a1</div><div class="box k-read">Consumer a2</div>
    <strong class="k-key">shipping</strong><div class="box k-write" style="grid-column: span 3">Consumer ship</div>
  </div>
  <div class="hint">Both groups read all three partitions.</div>
</div>

<!--
2:00 · Read each group as a separate view of orders.

The first analytics consumer initially reads all three partitions. Start a second instance with the same group ID. In this example a1 takes P0 and P1, and a2 takes P2. Within this classic group, one member owns each partition at a time. The workers split partitions, so each can follow its own records in order.

Now look at shipping. Its group ID is different. That single shipping consumer can read all three partitions even while analytics is active. It has a separate set of saved offsets. The client ID helps us identify an instance in the logs. The group ID determines which work it shares.

We will change those IDs in exercise 04. First we need to locate the machines that store the partitions.
-->

---

# A Kafka cluster consists of **brokers**

<div class="figure">
  <div class="group">
    <div class="record-label">Workshop cluster · Docker Compose</div>
    <div class="row equal">
      <div v-for="n in 3" :key="n" class="box k-log"><i class="i-mdi-server"/>Broker {{ n }}<small class="k-key">kafka-{{ n }}</small></div>
    </div>
  </div>
  <div class="row"><div class="box k-muted">↑ Python clients</div><div class="box k-muted">↑ Kafbat UI</div></div>
</div>

<!--
1:00 · 00:24

A broker is a Kafka server that stores partition data and handles client requests. Docker runs three brokers here. Each has its own storage volume. They cooperate as a cluster, so checkout can contact the cluster and discover which broker handles a partition.

Kafbat is a web application that asks Kafka about the cluster. That explains the fourth container. The Python clients run on the laptop and connect through the published localhost ports. The next picture shows where the bytes go.
-->

---

# Kafka **replicates** partitions across brokers

<div class="figure">
  <div class="matrix" style="grid-template-columns: 130px repeat(3, 1fr)">
    <strong class="k-key">orders</strong><strong v-for="n in 3" :key="n">Broker {{ n }}</strong>
    <template v-for="p in 3" :key="p">
      <strong>Partition {{ p-1 }}</strong>
      <div v-for="n in 3" :key="n" class="box" :class="p === n ? 'k-write' : 'k-read'">{{ p === n ? 'Leader' : 'Follower' }}</div>
    </template>
  </div>
  <div class="hint">Exercise 01 · One possible assignment</div>
</div>

<!--
1:30 · Point across the first row, then down one column.

Each copy of a partition is a replica. The replication factor counts all copies, including the leader. With a replication factor of three, every row has one leader and two followers. Here the three brokers each store one copy of every partition.

An order event belongs to one row. That gives it three copies. Across the whole topic we have three rows times three copies, or nine partition replicas. The actual leader IDs in your lab can differ. Focus on a single row to see how a write works.
-->

---

# Each partition has a **leader**

<Replicas />

<!--
1:30 · Follow the write, then explain leader balance.

Checkout sends the record to the leader. The leader appends it. Followers fetch records from the leader and append them locally. The replicas keeping up, including the leader, form the in-sync replica set, or ISR. A follower that falls too far behind can leave the ISR and rejoin after it catches up.

Across the three partitions in orders, broker 1 could end up leading all three. Move leadership of P1 and P2 to eligible replicas on brokers 2 and 3. Each broker now leads one partition. This can spread client traffic without changing which partition a key selects. Leadership rebalancing and consumer group rebalancing are different operations.

If the leader disappears, someone has to select its replacement.
-->

---

# **Controllers** manage the cluster

<div class="figure">
  <div class="group">
    <div class="record-label">KRaft controller quorum</div>
    <div class="row equal">
      <div class="box k-write">Controller 1<small>Active</small></div>
      <div class="box k-log">Controller 2<small>Standby</small></div>
      <div class="box k-log">Controller 3<small>Standby</small></div>
    </div>
  </div>
  <div class="row"><span class="flow-arrow">↓</span><strong>Cluster metadata</strong><span class="flow-arrow">↓</span></div>
  <div class="row equal"><div class="box k-muted">Brokers</div><div class="box k-muted">Topics</div><div class="box k-muted">Partition leaders</div></div>
</div>

<!--
1:45 · Keep the controller and broker roles separate.

Each of our three Kafka processes also runs a controller. The controllers use KRaft to agree on metadata: the brokers in the cluster, the topics and partitions, and the leaders of those partitions. One controller is active. The others follow the metadata changes.

A quorum is the majority needed to make progress here. Two of our three controllers can still agree on changes. If the active controller fails, the remaining majority can elect a new one. The active controller can select a new partition leader from eligible replicas.

The controller does not receive the customer's payment. The partition leader does. These jobs can run on the same machine. Older architecture drawings sometimes show another service in this picture.
-->

---

# Kafka 4 runs **without ZooKeeper**

<div class="figure">
  <div class="row equal">
    <div class="box k-muted">Kafka 3.x<small>ZooKeeper or KRaft</small></div>
    <span class="flow-arrow">→</span>
    <div class="box k-log">Kafka 4.0 onward<small>KRaft only</small></div>
  </div>
  <div class="hint">Our Kafka 4.4 cluster runs a broker and a KRaft controller on each node.</div>
</div>

<!--
0:45

Kafka 3 supported both ZooKeeper and KRaft deployments. ZooKeeper was a separate service that held coordination data. Kafka 4.0 removed ZooKeeper support. That is why our Compose file contains no ZooKeeper container. Look for broker and controller under process roles instead.

Now return to the client side. What exactly crosses the connection from checkout to a broker?
-->

---

# Kafka stores **bytes**

<div class="figure">
  <div class="row equal">
    <div class="box k-write k-key">producer.py<small>Python dictionary</small></div>
    <div class="record-label">Serialize<br><span class="flow-arrow">→</span></div>
    <div class="box k-log k-key">orders<small>JSON bytes</small></div>
    <div class="record-label">Deserialize<br><span class="flow-arrow">→</span></div>
    <div class="box k-read k-key">consumer.py<small>Python dictionary</small></div>
  </div>
  <div class="box k-muted k-key" style="align-self: center">b'{"order_id":"ORD-201","amount":99.95}'</div>
</div>

<!--
1:30

Our application works with Python dictionaries. Serialization converts a value to bytes. We chose JSON, so we can still recognize the fields in this abbreviated example. The key is separate: checkout encodes the order ID as UTF-8 bytes.

Kafka stores the key and value as bytes. The consumer needs to know which format the producer used. Deserialization turns the JSON bytes back into a dictionary so analytics can read the amount. In exercise 03 the kafka-python client uses JsonSerializer on both sides.

Anyone who can read those bytes can see the payment details. That brings us to the connection.
-->

---

# Securing a **Kafka connection**

<div class="figure">
  <div class="row">
    <div class="box k-read"><i class="i-mdi-chart-box-outline"/>Analytics</div>
    <span class="wire"/><div class="box k-log"><i class="i-mdi-lock-outline"/>TLS</div><span class="wire"/>
    <div class="box k-write"><i class="i-mdi-server"/>Broker</div>
  </div>
  <div class="row equal">
    <div class="box k-muted">Authentication<small>Who is connecting?</small></div>
    <div class="box k-muted">Encryption<small>Who can read the traffic?</small></div>
    <div class="box k-muted">Authorization<small>Which actions are allowed?</small></div>
  </div>
  <span class="hint">The local labs use plaintext without authentication.</span>
</div>

<!--
1:30

Start with the account. Authentication establishes the identity of the client. A service can use credentials through SASL or a client certificate. TLS encrypts the traffic in transit and lets clients verify the server identity when configured correctly.

After Kafka knows who is connecting, it can check what the account is allowed to do. The reporting application needs to read sales. It has no business publishing new orders.

Our local labs use plaintext on the workshop network. The separate homework sandbox adds authentication and permissions. Here is the account it uses.
-->

---

# Who can **read and write** orders?

<div class="figure">
  <strong class="k-key">User:analytics</strong>
  <div class="matrix narrow" style="grid-template-columns: 230px 160px 180px; justify-content: center">
    <strong>Resource</strong><strong>Operation</strong><strong>Access</strong>
    <span>Topic · orders</span><span class="k-key">READ</span><div class="box k-write">Allowed</div>
    <span>Group · reports</span><span class="k-key">READ</span><div class="box k-idle">Denied</div>
    <span>Topic · orders</span><span class="k-key">WRITE</span><div class="box k-idle">Denied</div>
  </div>
  <span class="hint">Access control lists (ACLs) · Optional homework</span>
</div>

<!--
1:30 · Finish fundamentals at 00:35.

An access control list ties an identity, an operation and a resource together. Here the account is analytics. Its consumer group is called reports. Those names serve different purposes.

The account can read the orders topic directly. The daily report also needs to join its group and save progress. Kafka checks that permission separately. The login can succeed while the group request fails. Writing to orders is a third permission.

In the optional homework you will reproduce the error and give the report the access it needs. For now, open exercise 01 in the main workshop. If time is tight, point out the two READ rows and move on.
-->

---

# 01. Meet your **Kafka cluster**

<Lab folder="01-meet-your-cluster" :minutes="8"
  task="Create orders. Find its leaders in the CLI and Kafbat."
  done="You can locate all three replicas of a single order."
  extra="Compare the active controller with the leader of partition 0.">
  <img src="./images/brokers.png" alt="Kafbat Brokers table showing broker IDs 1, 2 and 3" style="width: 605px; margin: auto; border: 1px solid #ddd; border-radius: 10px" />
</Lab>

<!--
00:35 to 00:45 · 1 minute briefing, 8 minutes work, 1 minute debrief.

Start in the repository root with one terminal. Match the container IDs in compose.yaml to the Kafbat Brokers page. The first full command shows where the Kafka tools run. The `./kafka` wrapper fills in the bootstrap addresses after that. Predict the total number of replicas before creating orders.

During work, look for Leader, Replicas and Isr in the CLI. Leader IDs vary. If setup ran long, shorten the container inspection and go straight to creating and describing orders.

Debrief: point to one partition. An event has three copies. The three partitions together have nine replicas. The controller and partition leader can be different nodes. Keep the cluster running. Now send an order.
-->

---

# 02. Your **first events**

<Lab folder="02-first-events" :minutes="8"
  task="Stop shipping, send the payment, then restart and replay."
  done="You can retrieve the original ORD-101 event by partition and offset.">
  <div class="row">
    <div class="box k-write">Checkout<small>Producer</small></div><span class="flow-arrow">→</span>
    <div class="box k-log k-key">orders</div><span class="flow-arrow">→</span>
    <div class="box k-read">Shipping<small>Consumer</small></div>
  </div>
</Lab>

<!--
00:45 to 00:55 · 1 minute briefing, 8 minutes work, 1 minute debrief.

Open two tabs. The consumer runs in terminal 1 and checkout in terminal 2. After both orders appear, wait at least five seconds for the consumer to commit before stopping it. Send the payment while shipping is offline. Predict which records the same group will read on restart.

Use the numbers from your terminal for the lookup. They can differ after a previous run. If time is short, cut the extra UI and CLI exploration. Keep the same-group restart and fresh-group replay.

Debrief: shipping resumes from its saved position. A fresh group with `--from-beginning` can read the older records too. The same order ID appears twice at different offsets. Next, replace the two terminals with Python clients.
-->

---

# 03. **Python** applications

<Lab folder="03-python-applications" :minutes="12"
  task="Complete both clients. Compare order_id and store-1 as keys."
  done="You can match the ORD-201 payment in both programs."
  extra="Try no key twice. Restore the order ID afterwards.">
  <div class="row">
    <div class="box k-write k-key">producer.py<small>TODOs 1 and 2</small></div><span class="flow-arrow">→</span>
    <div class="box k-log k-key">orders</div><span class="flow-arrow">→</span>
    <div class="box k-read k-key">consumer.py<small>TODOs 3 and 4</small></div>
  </div>
</Lab>

<!--
00:55 to 01:08 · 1 minute briefing and 12 minutes coding. Save the next 2 minutes for slide 32.

Open both files in your editor. Use the producer output to record the payment's partition and offset. Run the consumer twice before changing the key. It waits ten seconds for more events before exiting. Compare order IDs and store-1, then restore the original key.

If someone gets stuck, run the completed clients under solutions/03-python-applications/ directly. This leaves their edits intact. Give a two-minute warning and point to the print followed by `consumer.commit()`.

The program prints a payment. Imagine that the same line saves a payment to a database instead.
-->

---

# What happens when the consumer **restarts**?

<div class="figure">
  <strong>ORD-201 · Payment received · 99.95</strong>
  <div class="row">
    <div class="box k-read">Read payment</div><span class="flow-arrow">→</span>
    <div class="box k-write">Save to database</div><span class="flow-arrow">→</span>
    <div class="box k-idle">Crash</div><span class="flow-arrow">→</span>
    <div class="box k-muted"><s class="k-key">commit()</s><small>Never reached</small></div>
  </div>
  <div>Which event does analytics read next?</div>
</div>

<!--
01:08 to 01:10 · 2 minutes, instructor-led.

0:00 · The database write succeeds. The consumer crashes before it saves the next offset. On restart it reads the payment again. A second insert takes the dashboard from 99.95 to 199.90. Both entries have the same event ID.

0:35 · Processing before committing gives at-least-once processing with retries. Make the insert idempotent: enforce uniqueness on event_id and safely ignore a repeat. Two updates to the same order can have distinct event IDs.

1:00 · Reverse the steps. If we commit first and crash before the insert, we skip that payment on restart. This is the at-most-once trade-off.

1:30 · Kafka transactions can commit output records and input offsets together for exactly-once processing within Kafka. A separate database needs coordination or duplicate handling. Now scale out the readers.
-->

---

# 04. Scaling **consumers**

<Lab folder="04-scaling-consumers" :minutes="16"
  task="Add four consumers. Diagnose missing orders and measure lag."
  done="Shipping catches up and its lag reaches zero on all partitions."
  extra="Stop an active consumer. Follow its partition to another member.">
  <div class="row">
    <div class="box k-write">Checkout<small>Producer</small></div><span class="flow-arrow">→</span>
    <div class="box k-log"><span class="k-key">orders</span><small>3 partitions</small></div>
    <svg width="86" height="104" viewBox="0 0 86 104" aria-hidden="true">
      <path d="M2 52 H28 Q40 52 40 40 V20 Q40 8 52 8 H83 m-8 -6 8 6 -8 6 M28 52 Q40 52 40 64 V84 Q40 96 52 96 H83 m-8 -6 8 6 -8 6" fill="none" stroke="#626184" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
    </svg>
    <div class="matrix narrow">
      <div class="box k-read">Analytics<small>Scale from 1 to 4 consumers</small></div>
      <div class="box k-read">Shipping<small>Pause and catch up</small></div>
    </div>
  </div>
</Lab>

<!--
01:10 to 01:30 · 2 minutes briefing, 16 minutes work, 2 minutes debrief.

Open six tabs. Keep the producer running while adding analytics clients one at a time. A rebalance redistributes partition assignments when membership changes. Reading can pause briefly. Wait for Assigned before starting the next member. Compare the terminal with the CLI and Kafbat.

During work, look for a member with zero partitions. Any member can be idle. For the shipping diagnosis, keep a1 and the producer running. Reuse terminal 3 for ship. Pause shipping and compare the two groups. Stop the producer before measuring catch-up. If short on time, skip the final replay diagnosis.

Debrief: three partitions allow three active members in this group. A different client ID still shares work if its group ID is analytics. A distinct shipping group can read all partitions. Lag is log end minus committed offset: 33 minus 29 gives 4 here. A valid saved offset takes precedence over earliest.

Stop all clients. Keep five tabs for the failure experiment.
-->

---

# 05. **Broker failure**

<Lab folder="05-broker-failure" :minutes="16"
  task="Stop only the leader of failover. Trace a write. Restart the broker."
  done="All three replicas are in sync again and URP is zero.">
  <div class="row">
    <div class="box k-write">Checkout<small>Producer</small></div><span class="flow-arrow">→</span>
    <div class="box k-log">
      <span class="k-key">failover</span> · Partition 0
      <div class="row narrow" style="margin-top: 12px">
        <div class="box k-idle">Stop leader</div>
        <div class="box k-muted">Follower</div>
        <div class="box k-muted">Follower</div>
      </div>
    </div>
    <span class="flow-arrow">→</span><div class="box k-read">Shipping<small>Consumer</small></div>
  </div>
</Lab>

<!--
01:30 to 01:48 · 2 minutes briefing and 16 minutes work. Save the next 2 minutes for slide 35.

Use terminal 4 to create failover. One partition means every order goes to the same leader. Verify three brokers and three in-sync replicas. Start the producer, reader and cluster watcher. Save the name of the actual leader before killing only that container. The example ID can differ from yours.

The controller can choose a new leader from the in-sync replicas. Clients retry while they discover it. Watch for a possible gap between sent timestamps, then match a new offset at the reader. Compare assigned replicas with Isr. URP counts under-replicated partitions.

Start the log watcher while the broker is down. If behind, skip detailed logs. Always restore the same container. Wait for three in-sync replicas, even if Docker already says Running. The returning broker can remain a follower. Stop all clients and watchers.

Return to the moment when only two brokers were online.
-->

---

# Why did checkout **keep writing**?

<Replicas failed />

<!--
01:48 to 01:50 · 2 minutes, instructor-led. Use the broker IDs as an example.

0:00 · Broker 3 is still assigned but offline. Broker 1 now leads. Broker 2 follows. They form the current ISR. The producer prints sent only after the delivery completes.

0:30 · With acks=0 the producer waits for no broker response. With acks=1 the leader writes locally, so failure before replication can lose the record. With acks=all, all current in-sync replicas must confirm. That means three when healthy and both survivors now. Two is the minimum, not a fixed acknowledgment count.

1:15 · Consider a second failure before recovery. Do not stop another broker. One replica cannot meet the minimum for this write. The three controllers would also lose their majority. Five controllers could lose two and still have a majority, but each partition still needs enough in-sync replicas.

1:50 · We have seen what this cluster buys us. Would we choose it for this store?
-->

---
layout: text-right
---

# Would you use Kafka for **100 orders a day**?

<div style="font-size: 21px; line-height: 1.9; margin-top: 24px">
  One packing queue<br>
  A nightly report<br>
  Several readers that need replay
</div>

::visual::

<img class="order-photo" src="./images/shoes.jpg" alt="The same shoes from order ORD-101" />

<!--
01:50 to 01:53 · 3 minutes. Return to the original order.

At 100 orders a day, I would start with the store's existing database if the warehouse can query paid orders and analytics only needs a nightly report. A queue can keep a packing task available until a worker accepts it. A direct API still makes sense for an answer checkout needs immediately.

Now change the requirement. Shipping must recover independently. New reporting services need to replay past events. Notifications must keep going through a warehouse outage. A retained log can serve all three. The number of orders alone cannot decide this.

There is a cost. Someone has to operate the cluster or pay a provider, choose keys, set retention and monitor lag. The business also needs to handle repeated processing. The last experiment showed why copies on three brokers help, and why we still have to watch them. If time is short, keep the database and replay examples.

Here are the tools you will see around Kafka.
-->

---

# The Kafka **ecosystem**

<div class="figure">
  <div class="matrix narrow" style="grid-template-columns: 1fr 170px 1fr; gap: 16px">
    <div class="box k-write">Kafka Connect<small>Move data in and out</small></div>
    <div class="box k-log" style="grid-row: span 2"><img src="./images/apachekafka.svg" alt="" style="width: 68px; margin: 0 auto 12px"/>Kafka</div>
    <div class="box k-read">Kafka Streams<small>Process events</small></div>
    <div class="box k-muted">Schema Registry<small>Store message schemas</small></div>
    <div class="box k-muted">Cruise Control<small>Balance broker workloads</small></div>
  </div>
</div>

<!--
01:53 to 01:54 · 1 minute.

Kafka Connect runs connectors between Kafka and other systems. Kafka Streams is a library for building applications such as a running sales total. A Schema Registry stores the message schemas clients use.

Cruise Control looks at load and can propose and execute moves of replicas and partition leadership across brokers. It can help when busy leaders accumulate on one broker. It cannot split the traffic of our single store-1 key between partitions.

We ran Kafka ourselves today. Teams can also choose a commercial service or a Kafka-compatible product.
-->

---

# Commercial **offerings**

<ul style="margin: auto 0; font-size: 25px; line-height: 1.7">
  <li>Confluent Cloud</li>
  <li>Redpanda</li>
  <li>WarpStream</li>
  <li>AutoMQ</li>
  <li>Aiven</li>
</ul>

<!--
01:54 to 01:55 · 1 minute.

Confluent Cloud is a managed service. Redpanda and WarpStream offer Kafka-compatible APIs. WarpStream uses diskless storage. AutoMQ offers diskless Kafka. Aiven offers diskless topics and led KIP-1150. That implementation is outside Apache Kafka 4.4.

Return to the payment. Shipping was an hour late, yet it could still read the event.
-->

---
layout: thanks
---

# **Thank you**

<div style="margin-top: 22px; font-size: 28px">Questions?</div>

<!--
01:55 to 02:00 · Take questions.

Checkout recorded the payment once. Analytics could count it immediately. Shipping picked it up when it returned, using its own saved position. Kafka stores events in a distributed, durable log. Each application can read that log at its own pace.

The optional access control exercise in `homework/01-access-control/` runs in its own sandbox and takes 10 to 15 minutes. For cleanup, stop clients and watchers first. Use `docker compose stop` to pause and keep your work. SETUP.md also covers removal and reset.

Leave this slide on screen during questions. Finish at 02:00.
-->
