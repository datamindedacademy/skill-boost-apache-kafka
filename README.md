# Skill Boost: Introduction to Apache Kafka

[![Dataminded Academy](https://raw.githubusercontent.com/datamindedacademy/branding/main/assets/badge.svg)](https://github.com/datamindedacademy)

**2 hours** · 5 hands-on exercises · Apache Kafka 4.4

A customer pays for an order while the shipping service is offline. When the service comes back an hour later, how does it find out which order to ship?

Run a three-broker Kafka cluster on your laptop and follow the payment from checkout to shipping. Let analytics read the same events at its own pace. Then stop the broker that accepts new orders and see what happens to the next payment.

This workshop is for data and software engineers who know Docker. You can start without any Kafka or messaging experience.

## Before the workshop

Follow the [setup guide](SETUP.md) on macOS, Linux or Windows with WSL2. Once you have Git, Docker Compose and `uv`, run this from the repository root:

```bash
./scripts/setup.sh
```

The script starts Kafka and tests a round trip with three sample orders. When you see `Ready for exercise 01`, open [Kafbat UI](http://localhost:8080) and [Exercise 01](exercises/01-meet-your-cluster/).

> [!TIP]
> Keep the [exercise index and Kafka cheat sheet](exercises/README.md) open. It includes commands for replaying events, inspecting consumer groups and starting any lab independently.

## Workshop schedule

| Time | Session | What you will investigate |
| --- | --- | --- |
| 00:00 to 00:05 | Setup check | Can your laptop send and read an order? |
| 00:05 to 00:35 | Kafka fundamentals | When does a shared event log help? When is a database, queue or batch job enough? |
| 00:35 to 00:45 | [01. Meet your Kafka cluster](exercises/01-meet-your-cluster/) | Where does Kafka store copies of an order? |
| 00:45 to 00:55 | [02. Your first events](exercises/02-first-events/) | Can shipping read a payment it missed? |
| 00:55 to 01:10 | [03. Python applications](exercises/03-python-applications/) | How does the key affect partitioning and event order? |
| 01:10 to 01:30 | [04. Scaling consumers](exercises/04-scaling-consumers/) | Will four consumers share the work of three partitions? |
| 01:30 to 01:50 | [05. Broker failure](exercises/05-broker-failure/) | Can checkout keep writing when the leader goes offline? |
| 01:50 to 02:00 | Recap and questions | Would you choose Kafka for this store? |

## After the workshop

- [Access control homework](homework/01-access-control/) · 10 to 15 minutes. Find out why the daily sales report fails even though the team can see the topic.
- [Stop, reset or remove the cluster](SETUP.md#stop-reset-or-remove-the-cluster).
- [Apache Kafka 4.4 documentation](https://kafka.apache.org/44/getting-started/).

## License

[MIT](LICENSE).
