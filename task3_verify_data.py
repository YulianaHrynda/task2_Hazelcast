"""
Task 3 (continued): Verify data after node failure
- Connect to cluster and check if all 1001 entries are still available
"""

from hz_client import create_client


def main():
    print("=" * 60)
    print("Task 3: Verify Data After Node Failure")
    print("=" * 60)

    client = create_client()
    distributed_map = client.get_map("my-distributed-map").blocking()

    size = distributed_map.size()
    print(f"\nMap size: {size} (expected: 1001)")

    # Check for missing keys
    missing = []
    for i in range(1001):
        val = distributed_map.get(str(i))
        if val is None:
            missing.append(i)

    if missing:
        print(f"\nDATA LOSS DETECTED! Missing {len(missing)} keys.")
        if len(missing) <= 30:
            print(f"Missing keys: {missing}")
        else:
            print(f"Missing keys (first 30): {missing[:30]}")
    else:
        print("\nNo data loss! All 1001 entries are intact.")

    print("\n--- Explanation ---")
    print("By default, Hazelcast uses backup-count=1, meaning each partition")
    print("has 1 backup on another node. So:")
    print("  - Stopping 1 node: NO data loss (backups exist on other nodes)")
    print("  - Stopping 2 nodes sequentially: NO data loss (rebalancing happens)")
    print("  - Killing 2 nodes simultaneously: POSSIBLE data loss!")
    print("    (some partitions may have both primary and backup on the killed nodes)")
    print("\nTo prevent data loss with simultaneous failures:")
    print("  - Set backup-count=2 (so each partition has 2 backups)")
    print("  - With 3 nodes and backup-count=2, every node has a copy of every partition")

    client.shutdown()


if __name__ == "__main__":
    main()
