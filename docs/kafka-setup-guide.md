# Kafka Local Setup Guide

A step-by-step guide to run a single-broker Kafka cluster locally using Docker.

---

## Prerequisites
- Docker Desktop installed and running (whale icon in the menu bar, not animating).

---

## Step 1: Make a project folder and enter it
```
mkdir ~/KAFKA && cd ~/KAFKA
```

## Step 2: Create the compose file
This writes `docker-compose.yml` directly, avoiding editor paste issues.
```
cat > docker-compose.yml << 'EOF'
services:
  kafka:
    image: confluentinc/cp-kafka:7.6.1
    container_name: kafka
    ports:
      - "9092:9092"
    environment:
      KAFKA_NODE_ID: 1
      KAFKA_PROCESS_ROLES: broker,controller
      KAFKA_LISTENERS: "PLAINTEXT://0.0.0.0:9092,CONTROLLER://0.0.0.0:9093"
      KAFKA_ADVERTISED_LISTENERS: "PLAINTEXT://localhost:9092"
      KAFKA_CONTROLLER_LISTENER_NAMES: "CONTROLLER"
      KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: "CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT"
      KAFKA_CONTROLLER_QUORUM_VOTERS: "1@localhost:9093"
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1
      KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS: 0
      CLUSTER_ID: "MkU3OEVBNTcwNTJENDM2Qk"
EOF
```

## Step 3: Start Kafka
```
docker compose up -d
```
`-d` runs it in the background.

## Step 4: Check it is running
```
docker ps
```
Look for a `kafka` row with status `Up`. Wait 5 seconds and run again to confirm it stays up.

## Step 5: Check the logs
```
docker logs kafka --tail 20
```
Success looks like: `Kafka Server started`. This means the broker booted and is accepting connections on port 9092.

## Step 6: Create a topic
```
docker exec -it kafka kafka-topics --create --topic test --bootstrap-server localhost:9092 --partitions 3
```
Success: `Created topic test.`

## Step 7: List topics (confirm)
```
docker exec -it kafka kafka-topics --list --bootstrap-server localhost:9092
```

---

## Useful commands

| Command | What it does |
|---|---|
| `docker compose down` | Stop and remove the Kafka container |
| `docker compose down -v` | Stop and also wipe stored data (clean slate) |
| `docker compose up -d` | Start Kafka in the background |
| `docker logs kafka` | View full broker logs |
| `docker ps` | List running containers |
| `docker exec -it kafka <command>` | Run a command inside the Kafka container |

---

## Key concepts (quick reference)

- **Image**: the pre-packaged blueprint (here, Confluent's Kafka build). Downloaded once.
- **Container**: a running instance of the image.
- **Broker**: the running Kafka process that stores and serves messages. A container "starting" is not the same as a broker being ready; the broker is ready only when the logs show `Kafka Server started`.
- **KRaft mode**: modern Kafka runs the broker and controller roles without a separate ZooKeeper service (`KAFKA_PROCESS_ROLES: broker,controller`).
- **Topic**: a named stream of messages, split into partitions.
- **Partition**: a subdivision of a topic that enables parallelism. 3 partitions means up to 3 consumers in a group can read in parallel.

---

## Troubleshooting notes (from setup)

- **`advertised.listeners cannot use ... 0.0.0.0`**: usually a YAML parse error earlier in the file, causing Kafka to fall back to defaults. Check `docker compose config` to see the actual parsed config.
- **Container name already in use**: remove the old one with `docker rm -f kafka`, then start again.
- **Container starts then exits**: read `docker logs kafka --tail 25` for the real exception.
- **`docker compose config`**: prints the fully parsed configuration that will be sent to the container. Best tool to confirm your file is valid.

---

## Phase 1 Notes — Producers, Consumers & Consumer Groups

Concepts learned building the first Python producer and consumer.

### Setup & infrastructure
- Kafka is software that runs inside a container; a container "starting" is not the same as the broker being ready. Confirm with `Kafka Server started` in the logs.
- A broker is only live once it boots cleanly and listens on port 9092.
- YAML parse errors in the compose file make Kafka fall back to bad defaults. `docker compose config` shows the real parsed config. The Confluent image handles local KRaft setup more reliably.

### Topics & partitions
- A topic is a named stream, split into partitions (this topic has 3).
- Each partition is an independent, ordered log.
- `--describe` shows partition count, replication factor, leader, and ISR (in-sync replicas).

### Offsets
- An offset is a message's position within a partition (its line number, starting at 0).
- Offsets are per-partition, not global, and never go backward.
- "partition 1, offset 4" points to exactly one message, permanently.

### Storage & replay
- Kafka stores messages on disk; reading does not delete them.
- Without `--from-beginning`, a consumer sees only new messages. With it (or `auto.offset.reset: earliest`), it reads from offset 0 — but only if the group has never read before.

### Keys & ordering
- Same key always goes to the same partition.
- Order is guaranteed only within a partition, not across the whole topic.
- Keying by user ID keeps that user's events together and in order.

### Producing (Python)
- `produce()` queues a message; `flush()` actually sends it.
- A delivery callback returns a receipt: which topic, partition, and offset the message landed in.
- Define functions before you use them.

### Consuming & consumer groups (Python)
- A consumer polls in a loop; keys and values come back as bytes (`b'...'`).
- Consumers in the same `group.id` share partitions — they split the work, not duplicate it.
- Adding consumers scales reads, but partition count is the ceiling: with 3 partitions, a 4th consumer sits idle.
- A group remembers its committed offset, so a restart resumes where it left off (why a used group can look "silent").