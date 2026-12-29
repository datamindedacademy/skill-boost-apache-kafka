# Present the Apache Kafka Skill Boost

## Before the session

1. Follow [SETUP.md](../SETUP.md) and run `./scripts/setup.sh` from the repository root. Look for `Ready for exercise 01`.
2. Open [Kafbat](http://localhost:8080), the [exercise index](../exercises/README.md) and an editor. Prepare six terminal tabs at the repository root.
3. In a separate terminal, start Slidev. Use Node.js 24 and npm. Run `npm ci` on first setup or after the lockfile changes.

```bash
cd slides/slidev
npm ci
npm run dev -- --port 3030
```

Open the [slides](http://localhost:3030/1). Press `P` for [presenter mode](http://localhost:3030/presenter/1). Share only the slides window. Use the arrow keys to advance. The notes in [slides.md](slidev/slides.md) include the timing, transitions and debriefs.

For an offline copy, run `npm run export -- --output slides-export.pdf` from `slides/slidev`. For a static site, run `npm run build`. The site goes into `dist/`.

## Running order

Use the first five minutes to verify setup. Tell the store story and explain the diagrams directly. The questions in the fundamentals are cues for the speaker. Save audience questions for the close.

| Clock | Slides | Focus | Briefing / work / debrief |
| --- | --- | --- | --- |
| 00:00 to 00:05 | 1 to 2 | Welcome and setup | |
| 00:05 to 00:08 | 3 to 8 | Shipping goes offline | |
| 00:08 to 00:16 | 9 to 15 | Event history, replay and cleanup | |
| 00:16 to 00:24 | 16 to 20 | Keys, ordering and group positions | |
| 00:24 to 00:35 | 21 to 28 | Brokers, controllers, bytes and permissions | |
| 00:35 to 00:45 | 29 | Meet your cluster | 1 / 8 / 1 min |
| 00:45 to 00:55 | 30 | Your first events | 1 / 8 / 1 min |
| 00:55 to 01:10 | 31 to 32 | Python applications and restart behavior | 1 / 12 / 2 min |
| 01:10 to 01:30 | 33 | Scaling consumers | 2 / 16 / 2 min |
| 01:30 to 01:50 | 34 to 35 | Broker failure and acknowledgments | 2 / 16 / 2 min |
| 01:50 to 02:00 | 36 to 39 | Store decision, ecosystem, commercial offerings and questions | |

## During the labs

Leave the handoff slide on screen. The timer on each slide covers participant work only. Start it after the briefing. Give a two-minute warning. Leave the “Something to think about” questions open.

| Lab | Evidence to point out | If time is short |
| --- | --- | --- |
| 01 | One event has three copies. The topic has nine partition replicas. | Shorten broker inspection. Keep the topic description. |
| 02 | Shipping resumes. A fresh group can replay the retained events. | Shorten CLI exploration. Keep both reads. |
| 03 | Match the payment by partition and offset. Use slide 32 at 01:08. | Run the [completed clients](../solutions/03-python-applications/) directly. |
| 04 | One member is idle. Shipping has its own offsets and lag. | Skip the second diagnosis about `earliest`. |
| 05 | Three assigned replicas, two in sync, then three again. Use slide 35 at 01:48. | Skip detailed logs. Keep failure and recovery. |

Preserve the 60 minutes of work. If the talk runs over, move the lab start times together. Allow up to 15 extra minutes when the session permits.

In lab 05, confirm three in-sync replicas before stopping the current leader. Restart the same container. Wait for three IDs under `Isr` and zero under-replicated partitions on `failover`. Discuss the second failure without causing it.

## Presenter references

- Slide 17: A hot key concentrates records in one partition. Slide 23: Moving leadership changes which broker handles requests. Slide 33: A consumer rebalance changes which member reads each partition.
- Slide 35: The controller majority and the minimum in-sync replicas for a write are separate requirements.
- Slide 37: [Cruise Control](https://github.com/cruise-control-for-kafka/cruise-control) can redistribute leaders and replicas.
- Slide 38: Aiven led [KIP-1150](https://cwiki.apache.org/confluence/spaces/KAFKA/pages/345377898/KIP-1150+Diskless+Topics) on diskless topics.
- Slide 39: Point to the [optional ACL homework](../homework/01-access-control/README.md) and [cleanup instructions](../SETUP.md#stop-reset-or-remove-the-cluster).

The [shoe photo](https://images.unsplash.com/photo-1560769629-975ec94e6a86) comes from Unsplash. The [Kafka mark](https://cdn.jsdelivr.net/npm/simple-icons@v15/icons/apachekafka.svg) comes from Simple Icons. The terminal output and Kafbat table come from the local workshop cluster.
