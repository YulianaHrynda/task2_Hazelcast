"""
Task 4: Distributed Map without locks
- 3 clients concurrently increment the same key 10,000 times each
- Expected: 30,000 but will be much less due to race conditions
"""

import threading
import time
from hz_client import create_client


def increment_worker(worker_id, results):
    """Each worker connects as a separate client and increments 10,000 times."""
    client = create_client()
    dmap = client.get_map("no-lock-map").blocking()

    start = time.time()
    for k in range(10_000):
        value = dmap.get("key")
        value += 1
        dmap.put("key", value)
    elapsed = time.time() - start

    results[worker_id] = elapsed
    print(f"  Worker {worker_id} finished in {elapsed:.2f}s")
    client.shutdown()


def main():
    print("=" * 60)
    print("Task 4: Distributed Map WITHOUT Locks")
    print("=" * 60)

    # Initialize the key
    client = create_client()
    dmap = client.get_map("no-lock-map").blocking()
    dmap.put("key", 0)
    print(f"\nInitial value: {dmap.get('key')}")

    # Launch 3 workers concurrently
    print("\nStarting 3 concurrent workers (10,000 increments each)...")
    results = {}
    threads = []

    total_start = time.time()
    for i in range(3):
        t = threading.Thread(target=increment_worker, args=(i, results))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()
    total_elapsed = time.time() - total_start

    # Read final value
    final_value = dmap.get("key")

    print(f"\n{'=' * 40}")
    print(f"Expected value:  30000")
    print(f"Actual value:    {final_value}")
    print(f"Lost updates:    {30000 - final_value}")
    print(f"Total time:      {total_elapsed:.2f}s")
    print(f"{'=' * 40}")
    print("\nConclusion: Without locks, there is significant data loss")
    print("due to race conditions (read-modify-write is not atomic).")

    client.shutdown()


if __name__ == "__main__":
    main()
