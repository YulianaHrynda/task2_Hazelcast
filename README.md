# Task 2 — Hazelcast Distributed Map & Queue

## Prerequisites

- Python 3.10+
- Docker & Docker Compose
- pip

## Setup

### 1. Install Python dependency

```bash
pip install hazelcast-python-client==5.3.0
```

### 2. Start Hazelcast cluster (3 nodes + Management Center)

```bash
docker compose up -d
```

Wait ~20 seconds for the cluster to form, then verify:

```bash
docker logs hazelcast-node1 2>&1 | grep "Members {size:"
```

You should see `Members {size:3, ...}`.

Management Center is available at **http://localhost:8080**

## Running the tasks

**Important:** Run all commands from the project root directory.

### Task 3 — Distributed Map (write 1001 entries + node failure tests)

```bash
# Write 1001 entries
python3 task3_distributed_map.py

# --- Test: stop 1 node ---
docker stop hazelcast-node3
python3 task3_verify_data.py          # expect: no data loss
docker start hazelcast-node3 && sleep 20

# Re-populate data
python3 task3_distributed_map.py

# --- Test: stop 2 nodes sequentially ---
docker stop hazelcast-node2
sleep 15
docker stop hazelcast-node3
python3 task3_verify_data.py          # expect: possible data loss
docker start hazelcast-node2 hazelcast-node3 && sleep 20

# Re-populate data
python3 task3_distributed_map.py

# --- Test: kill 2 nodes simultaneously ---
docker kill hazelcast-node2 hazelcast-node3
python3 task3_verify_data.py          # expect: data loss
docker start hazelcast-node2 hazelcast-node3 && sleep 20
```

### Task 4 — Concurrent increment WITHOUT locks

```bash
python3 task4_no_locks.py
```

Expected: final value << 30000 (data loss due to race conditions).

### Task 5 — Pessimistic locking

```bash
python3 task5_pessimistic_lock.py
```

Expected: final value = 30000, slower execution.

### Task 6 — Optimistic locking (CAS)

```bash
python3 task6_optimistic_lock.py
```

Expected: final value = 30000.

### Task 7 — Compare all three approaches

```bash
python3 task7_compare_all.py
```

Prints a comparison table with final values, lost updates, and timings.

### Task 8 — Bounded Queue (max 10 elements)

```bash
python3 task8_bounded_queue.py
```

Runs two demos:
- **8a:** 1 producer (writes 1..100) + 2 consumers — each message consumed exactly once
- **8b:** Full queue with no consumers — `offer()` blocks/fails

## Stopping everything

```bash
docker compose down
```
