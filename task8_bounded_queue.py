"""
Task 8: Bounded Queue
- Configure a bounded queue with max 10 elements
- 1 producer writes values 1..100
- 2 consumers read from the queue
- Demonstrate behavior when queue is full and no consumers are reading
"""

import threading
import time
from hz_client import create_client


def producer():
    """Producer writes values 1..100 to the bounded queue."""
    client = create_client()
    queue = client.get_queue("bounded-queue").blocking()

    print("[Producer] Starting to write values 1..100")
    for i in range(1, 101):
        queue.put(i)  # Blocks if queue is full until space available
        print(f"[Producer] Put: {i} (queue size: ~{queue.size()})")

    print("[Producer] Done writing all values.")
    client.shutdown()


def consumer(consumer_id, consumed_values, stop_event):
    """Consumer reads from the bounded queue."""
    client = create_client()
    queue = client.get_queue("bounded-queue").blocking()

    print(f"[Consumer-{consumer_id}] Started")
    while not stop_event.is_set():
        value = queue.poll(2)  # 2 second timeout
        if value is not None:
            consumed_values.append((consumer_id, value))
            print(f"[Consumer-{consumer_id}] Got: {value}")

    # Drain remaining
    while True:
        value = queue.poll(1)
        if value is None:
            break
        consumed_values.append((consumer_id, value))
        print(f"[Consumer-{consumer_id}] Got: {value} (draining)")

    print(f"[Consumer-{consumer_id}] Done.")
    client.shutdown()


def demo_with_consumers():
    """Demo: 1 producer + 2 consumers running concurrently."""
    print("=" * 60)
    print("Task 8a: Bounded Queue - 1 Producer + 2 Consumers")
    print("=" * 60)

    # Clear the queue first
    client = create_client()
    queue = client.get_queue("bounded-queue").blocking()
    while queue.poll(0) is not None:
        pass
    client.shutdown()

    stop_event = threading.Event()
    consumed_values = []

    # Start consumers first
    consumer_threads = []
    for i in range(2):
        t = threading.Thread(target=consumer, args=(i, consumed_values, stop_event))
        consumer_threads.append(t)
        t.start()

    time.sleep(1)

    # Start producer
    producer_thread = threading.Thread(target=producer)
    producer_thread.start()
    producer_thread.join()

    # Give consumers time to drain
    time.sleep(5)
    stop_event.set()

    for t in consumer_threads:
        t.join()

    # Analyze results
    print(f"\n{'=' * 60}")
    print("Results:")
    c0 = [v for cid, v in consumed_values if cid == 0]
    c1 = [v for cid, v in consumed_values if cid == 1]
    print(f"  Consumer-0 received {len(c0)} values")
    print(f"  Consumer-1 received {len(c1)} values")
    print(f"  Total consumed: {len(consumed_values)}")
    all_values = sorted([v for _, v in consumed_values])
    missing = [i for i in range(1, 101) if i not in all_values]
    duplicates = len(all_values) - len(set(all_values))
    if missing:
        print(f"  Missing values: {missing}")
    else:
        print(f"  All 100 values were consumed!")
    if duplicates:
        print(f"  Duplicate reads: {duplicates}")
    else:
        print(f"  No duplicates - each message consumed exactly once!")
    print(f"\nConclusion: Each message is consumed by exactly ONE consumer.")
    print(f"Values are distributed between the two consumers in a competing pattern.")
    print(f"{'=' * 60}")


def demo_full_queue():
    """Demo: What happens when queue is full and nobody reads."""
    print("\n" + "=" * 60)
    print("Task 8b: Bounded Queue - Full Queue, No Consumers")
    print("=" * 60)

    client = create_client()
    queue = client.get_queue("bounded-queue-full-test").blocking()

    # Drain any existing items
    while queue.poll(0) is not None:
        pass

    print("\nFilling the queue with 10 items (max capacity)...")
    for i in range(1, 11):
        success = queue.offer(i, 0)
        print(f"  offer({i}): {'success' if success else 'FAILED - queue full'}")

    print(f"\nQueue size: {queue.size()}")
    print(f"\nTrying to add item 11 (queue is full)...")

    # offer with short timeout
    start = time.time()
    success = queue.offer(11, 3)  # 3 second timeout
    elapsed = time.time() - start
    print(f"  offer(11) with 3s timeout: {'success' if success else 'FAILED'} (waited {elapsed:.2f}s)")

    print(f"\nTrying to add item 12 with offer(0) (no wait)...")
    success = queue.offer(12, 0)
    print(f"  offer(12) with 0s timeout: {'success' if success else 'FAILED - queue is full'}")

    print(f"\n{'=' * 60}")
    print("Conclusion:")
    print("  - When the bounded queue is full (10 items) and no consumer reads:")
    print("  - offer() with timeout blocks until timeout expires, then returns False")
    print("  - offer() without timeout immediately returns False")
    print("  - put() would block indefinitely until space becomes available")
    print(f"{'=' * 60}")

    client.shutdown()


def main():
    demo_with_consumers()
    demo_full_queue()


if __name__ == "__main__":
    main()
