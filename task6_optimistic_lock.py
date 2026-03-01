"""
Task 6: Distributed Map with Optimistic Locking
- 3 clients concurrently increment the same key 10,000 times each
- Uses replace_if_same (compare-and-swap) for optimistic locking
- Should produce exactly 30,000
"""

import threading
import time
from hz_client import create_client


def increment_worker(worker_id, results):
    """Each worker connects as a separate client and increments with optimistic lock."""
    client = create_client()
    dmap = client.get_map("optimistic-map").blocking()

    start = time.time()
    for k in range(10_000):
        while True:
            old_value = dmap.get("key")
            new_value = old_value + 1
            if dmap.replace_if_same("key", old_value, new_value):
                break
    elapsed = time.time() - start

    results[worker_id] = elapsed
    print(f"  Worker {worker_id} finished in {elapsed:.2f}s")
    client.shutdown()


def main():
    print("=" * 60)
    print("Task 6: Distributed Map with OPTIMISTIC Locking")
    print("=" * 60)

    # Initialize the key
    client = create_client()
    dmap = client.get_map("optimistic-map").blocking()
    dmap.put("key", 0)
    print(f"\nInitial value: {dmap.get('key')}")

    # Launch 3 workers concurrently
    print("\nStarting 3 concurrent workers with OPTIMISTIC locking (10,000 increments each)...")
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
    print("\nConclusion: With optimistic locking (CAS), the result is exactly 30,000.")
    print("No data loss. May have retries but avoids holding locks.")

    client.shutdown()


if __name__ == "__main__":
    main()
