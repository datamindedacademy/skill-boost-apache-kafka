# 01. Access control: why does the sales report fail?

**10 to 15 minutes** · Docker Compose · One terminal

The analytics team has a new account for its daily sales report. The team can see `orders` in Kafka, but the report fails before it reads the first order. Can you get the report working without giving the team permission to publish orders?

Start at the repository root. This homework runs in a separate container with one Kafka node. You can leave the workshop cluster running or turn it off.

## 1. Reproduce the error

**Terminal · Start the [sandbox](sandbox)**

```bash
cd homework/01-access-control
./sandbox start
```

The sandbox creates a fresh `orders` topic and publishes one order, `ORD-301`. Running `./sandbox start` again resets only this sandbox.

> [!IMPORTANT]
> Stay in `homework/01-access-control` for the rest of the exercise. The name after `./sandbox` selects the account for each Kafka command.

| Account | What you will do |
| --- | --- |
| `analytics` | Run the daily report and test what the team can do. |
| `admin` | Inspect permissions and grant access. |

**`analytics` · List the topics**

```bash
./sandbox analytics kafka-topics --list
```

You can see `orders`. Now try the team's consumer. It uses `reports` as its group ID so it can resume where the previous report left off.

**`analytics` · Run the report**

```bash
./sandbox analytics kafka-console-consumer --topic orders --group reports \
  --from-beginning --max-messages 1 --timeout-ms 10000
```

> [!TIP]
> Find `GroupAuthorizationException` in the output. Which name appears after `Not authorized to access group`?

<details>
<summary>Did the login fail?</summary>

Kafka accepted the username and password. That is authentication. Kafka then checked whether `analytics` could join `reports`. That is authorization. The login worked, but Kafka refused to let the consumer join the group.

The [Compose file](compose.yaml) runs Kafka's KRaft `StandardAuthorizer`. The [startup script](start.sh) generates disposable SASL/PLAIN credentials for `admin` and `analytics`. The broker and CLI tools run inside the same container, with no external network or published ports.

</details>

## 2. Find the missing permission

Can `analytics` read the order directly if it asks for a specific partition and offset?

**`analytics` · Read partition 0 at offset 0**

```bash
./sandbox analytics kafka-console-consumer --topic orders --partition 0 --offset 0 \
  --max-messages 1 --timeout-ms 10000
```

This time you see `ORD-301`. Compare the two consumer commands. Which one asks Kafka to join a group?

Kafka calls the account in an access control list (ACL) the *principal*. Switch to `admin` to inspect the rules for `User:analytics`.

**`admin` · List the permissions for `analytics`**

```bash
./sandbox admin kafka-acls --list --principal User:analytics
```

Look for `resourceType`, `name` and `operation`. Which resource already has a `READ` rule? Which one is missing?

<details>
<summary>Why did the direct lookup work?</summary>

The rule allows `analytics` to read the topic `orders`. The direct lookup reads partition 0 at offset 0 without joining `reports`. The daily report also needs permission to join that group and save its progress.

</details>

## 3. Give the report access to its group

Which argument makes this permission apply to the group instead of the topic?

**`admin` · Grant `Read` on the group `reports`**

```bash
./sandbox admin kafka-acls --add --allow-principal User:analytics \
  --operation Read --group reports
```

**`analytics` · Run the original report again**

```bash
./sandbox analytics kafka-console-consumer --topic orders --group reports \
  --from-beginning --max-messages 1 --timeout-ms 10000
```

1. Look for `ORD-301` and `Processed a total of 1 messages`.
2. As `admin`, repeat the ACL list command from step 2. Can you find both rules?

## 4. Make sure analytics still cannot place orders

Only the checkout service should publish orders. Did the new rule give the analytics team permission to do that too?

**`analytics` · Try to publish `ORD-302`**

```bash
printf '%s\n' 'ORD-302|{"order_id":"ORD-302","event_type":"ORDER_CREATED","amount":29.95}' | \
  ./sandbox analytics kafka-console-producer --topic orders --sync \
    --reader-property parse.key=true --reader-property 'key.separator=|' \
    --command-property enable.idempotence=false
```

Look for this line near the end of the error:

```text
Caused by: org.apache.kafka.common.errors.TopicAuthorizationException: Not authorized to access topics: [orders]
```

Kafka rejected `ORD-302`. But `analytics` just read `ORD-301` from the same topic. Why did one command work and the other fail?

<details>
<summary>Why can <code>analytics</code> read orders but not publish them?</summary>

Kafka checks permissions for each operation. Compare the rules for `analytics` before and after step 3:

![The analytics account can read orders throughout. Only group access to reports changes from denied to allowed. Writing to orders remains denied.](permissions.svg)

The rule you added lets `analytics` join `reports`. Publishing an order requires `WRITE` on `orders`, which the account still lacks.

</details>

<details>
<summary>Why does the producer command set <code>enable.idempotence=false</code>?</summary>

For this one test, `enable.idempotence=false` lets the producer try the topic write directly. Otherwise, Kafka can reject the request for a producer ID first and report a cluster authorization error.

</details>

### Optional challenge

The team wants to run a second report. Repeat the consumer command from step 3 with `--group reports-test`. Does the rule for `reports` cover it?

<details>
<summary>Check your prediction</summary>

`GroupAuthorizationException` returns. The ACL says `patternType=LITERAL`, so the group name must match `reports` exactly.

</details>

## Something to think about

The store expands to several countries. Each country's analytics team should only have access to orders from its own country. All orders currently go to the same `orders` topic. How would you approach this?
