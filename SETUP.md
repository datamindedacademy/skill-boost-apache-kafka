# Set up your Kafka workshop

Run the setup once before the session. The first run downloads Kafka, Kafbat UI and the Python dependencies. You can stop the cluster afterwards and start it again during the workshop.

## 1. Check your tools

Use a terminal on macOS, Linux or Windows with WSL2. You also need a browser and a code editor for the Python exercise.

| Tool | What you need |
| --- | --- |
| [Git](https://git-scm.com/downloads) | Clone the workshop repository. |
| [Docker Compose](https://docs.docker.com/compose/install/) | Use a current Docker Desktop or Docker Engine with the Compose plugin. The workshop uses `docker compose up --wait`. |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | The setup script uses `uv` to install Python 3.14 and the version of `kafka-python` in `uv.lock`. |

> [!TIP]
> **Windows:** enable [Docker Desktop integration for your WSL2 distribution](https://docs.docker.com/desktop/features/wsl/). Install Git and `uv` inside WSL2. Clone the repository under your Linux home directory and run all commands there.

**Terminal · Start Docker, then run these checks**

```bash
git --version
docker version
docker compose version
uv --version
```

Look for both **Client** and **Server** in `docker version`. Kafka and its command-line tools run in containers. You do not need to install Kafka or Java on your laptop.

The cluster uses four containers. If Docker has a memory limit, 6 GB is a good starting point. Keep these local ports free:

| Service | Address on your laptop |
| --- | --- |
| Kafbat UI | [http://localhost:8080](http://localhost:8080) |
| Kafka brokers | `localhost:29092`, `localhost:39092`, `localhost:49092` |

## 2. Download and start the workshop

**Terminal · Get the repository**

```bash
git clone https://github.com/datamindedacademy/skill-boost-apache-kafka.git
cd skill-boost-apache-kafka
```

If you already have a copy, open the directory that contains [compose.yaml](compose.yaml). This is the repository root.

<details>
<summary>Can I download everything now and start the cluster later?</summary>

```bash
docker compose pull --policy missing
uv sync --locked --python 3.14
```

This downloads `apache/kafka:4.4.0`, `kafbat/kafka-ui:v1.5.0` and the Python dependencies. Continue below when you are ready to test them together.

</details>

**Terminal · Start Kafka and test the connection**

```bash
./scripts/setup.sh
```

The [setup script](scripts/setup.sh) prepares `.venv`, starts three Kafka nodes and waits for Kafbat. It creates a temporary topic, sends a JSON order to each partition and reads all three back. It removes the test topic afterwards. You can repeat the check without changing your lab records or saved offsets.

## 3. Check the result

Look for these lines at the end of the setup output:

```text
Kafbat sees all nine partition replicas in sync.
Python sent and read back three orders across three partitions.
Ready for exercise 01. Open http://localhost:8080.
```

Open [Kafbat UI](http://localhost:8080) and select **workshop → Brokers**. You are ready when you see broker IDs 1, 2 and 3. On a fresh cluster, the topic list can be empty. You create `orders` in [Exercise 01](exercises/01-meet-your-cluster/).

> [!NOTE]
> Joining partway through? Use the [exercise index](exercises/README.md) to prepare just the lab you want. For example, `./scripts/setup.sh 04` also creates `orders` if it is missing.

## Troubleshooting

<details>
<summary>Docker cannot connect or does not recognize <code>--wait</code></summary>

Start Docker Desktop or the Docker Engine service. Run `docker version` again. If the server responds but `--wait` is unknown, update the Compose plugin. Use `docker compose` with a space.

</details>

<details>
<summary>A port is already in use</summary>

Run `docker ps` and look for the port number in the error. Stop the conflicting service if it belongs to you. A previous copy of the workshop can still be running in another directory. Run `docker compose down` from that copy, then retry setup here.

</details>

<details>
<summary>A container is unhealthy or Kafbat cannot see all the replicas</summary>

```bash
docker compose ps -a
docker compose logs --tail 40 kafka-1 kafka-2 kafka-3 kafka-ui
```

If a container exited because it ran out of memory, increase Docker's memory allocation. If you stopped a broker during Exercise 05, restart the cluster with `docker compose up -d --wait`. Give the replicas time to catch up, then repeat `./scripts/setup.sh`.

</details>

<details>
<summary>Python cannot connect or <code>uv</code> cannot find Kafka</summary>

Run `uv sync --locked --python 3.14` from the repository root. Use `uv run` for the Python scripts. A host client connects to the three `localhost` ports above. Addresses such as `kafka-1:19092` work only inside the Compose network.

</details>

<details>
<summary>A consumer shows no events or my offsets differ from the examples</summary>

Previous runs can leave events and saved offsets in Kafka. [Replay with a new group](exercises/README.md#send-and-read-events) to see the stored events. For a completely fresh run, use the reset instructions below.

</details>

## Stop, reset or remove the cluster

Stop your producers, consumers and watchers with Ctrl+C first. From the repository root, choose the option that fits what you want to keep.

**Pause and keep your data**

```bash
docker compose stop
```

Run `./scripts/setup.sh` to resume. To remove the containers and keep the data volumes, use `docker compose down`.

**Start the workshop over**

```bash
./scripts/reset.sh
```

Type `RESET` at the prompt. The script removes the workshop containers and data volumes, then runs setup for Exercise 01. Your Python edits and the homework sandbox stay intact.

**Remove the workshop and its data**

> [!WARNING]
> This deletes all topics, events and consumer offsets in the workshop cluster without prompting. It leaves the cluster offline.

```bash
docker compose -f compose.yaml down --volumes
```

**Remove the separate homework sandbox**

```bash
./homework/01-access-control/sandbox stop
```
