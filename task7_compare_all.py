"""
Task 7: Compare all locking approaches
- Runs no-lock, pessimistic, and optimistic back-to-back
- Compares final values and execution times
"""

import threading
import time
from hz_client import create_client


def run_no_locks(iterations=10_000):
    """Run increment without any locking."""
    client = create_client()
    dmap = client.get_map("compare-nolock").blocking()
    dmap.put("key", 0)
    client.shutdown()

    def worker():
        c = create_client()
        m = c.get_map("compare-nolock").blocking()
        for _ in range(iterations):
            v = m.get("key")
            v += 1
            m.put("key", v)
        c.shutdown()

    threads = [threading.Thread(target=worker) for _ in range(3)]
    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start

    c = create_client()
    final = c.get_map("compare-nolock").blocking().get("key")
    c.shutdown()
    return final, elapsed


def run_pessimistic(iterations=10_000):
    """Run increment with pessimistic locking (lock/unlock)."""
    client = create_client()
    dmap = client.get_map("compare-pessimistic").blocking()
    dmap.put("key", 0)
    client.shutdown()

    def worker():
        c = create_client()
        m = c.get_map("compare-pessimistic").blocking()
        for _ in range(iterations):
            m.lock("key")
            try:
                v = m.get("key")
                v += 1
                m.put("key", v)
            finally:
                m.unlock("key")
        c.shutdown()

    threads = [threading.Thread(target=worker) for _ in range(3)]
    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start

    c = create_client()
    final = c.get_map("compare-pessimistic").blocking().get("key")
    c.shutdown()
    return final, elapsed


def run_optimistic(iterations=10_000):
    """Run increment with optimistic locking (CAS / replace_if_same)."""
    client = create_client()
    dmap = client.get_map("compare-optimistic").blocking()
    dmap.put("key", 0)
    client.shutdown()

    def worker():
        c = create_client()
        m = c.get_map("compare-optimistic").blocking()
        for _ in range(iterations):
            while True:
                old = m.get("key")
                if m.replace_if_same("key", old, old + 1):
                    break
        c.shutdown()

    threads = [threading.Thread(target=worker) for _ in range(3)]
    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start

    c = create_client()
    final = c.get_map("compare-optimistic").blocking().get("key")
    c.shutdown()
    return final, elapsed


def main():
    print("=" * 60)
    print("Task 7: Comparison of All Locking Approaches")
    print("=" * 60)

    expected = 30_000

    print("\n[1/3] Running WITHOUT locks...")
    no_lock_val, no_lock_time = run_no_locks()

    print("[2/3] Running with PESSIMISTIC locking...")
    pess_val, pess_time = run_pessimistic()

    print("[3/3] Running with OPTIMISTIC locking...")
    opt_val, opt_time = run_optimistic()

    # Print comparison table
    print(f"\n{'=' * 60}")
    print(f"{'Approach':<25} {'Final Value':>12} {'Lost':>8} {'Time (s)':>10}")
    print(f"{'-' * 60}")
    print(f"{'No Locks':<25} {no_lock_val:>12} {expected - no_lock_val:>8} {no_lock_time:>10.2f}")
    print(f"{'Pessimistic (lock)':<25} {pess_val:>12} {expected - pess_val:>8} {pess_time:>10.2f}")
    print(f"{'Optimistic (CAS)':<25} {opt_val:>12} {expected - opt_val:>8} {opt_time:>10.2f}")
    print(f"{'=' * 60}")

    print(f"\nExpected value: {expected}")
    print(f"\nConclusions:")
    print(f"  1. Without locks: significant data loss ({expected - no_lock_val} lost updates)")
    print(f"  2. Pessimistic locking: exact result ({pess_val}), time = {pess_time:.2f}s")
    print(f"  3. Optimistic locking:  exact result ({opt_val}), time = {opt_time:.2f}s")
    if pess_time < opt_time:
        print(f"  4. Pessimistic was FASTER by {opt_time - pess_time:.2f}s")
    else:
        print(f"  4. Optimistic was FASTER by {pess_time - opt_time:.2f}s")


if __name__ == "__main__":
    main()
