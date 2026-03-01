"""
Task 3: Demonstrate Distributed Map
- Create a Distributed Map
- Write 1000 values with keys 0..1000
- Show partition distribution across nodes
"""

import time
from hz_client import create_client


def main():
    print("=" * 60)
    print("Task 3: Distributed Map Demo")
    print("=" * 60)

    client = create_client()

    # Create distributed map
    distributed_map = client.get_map("my-distributed-map").blocking()

    # Write 1000 values with keys 0 to 1000
    print("\n[1] Writing 1000 values to Distributed Map...")
    start = time.time()
    for i in range(1001):  # 0 to 1000 inclusive
        distributed_map.put(str(i), f"value-{i}")
    elapsed = time.time() - start
    print(f"    Done! Wrote 1001 entries in {elapsed:.2f}s")

    # Show map size
    size = distributed_map.size()
    print(f"\n[2] Map size: {size}")

    # Read back some values to verify
    print("\n[3] Sample reads:")
    for key in ["0", "500", "1000"]:
        val = distributed_map.get(key)
        print(f"    key='{key}' -> value='{val}'")

    # Show partition distribution info
    print("\n[4] Partition distribution info:")
    print("    Open Management Center at http://localhost:8080")
    print("    Navigate to: Storage -> Maps -> my-distributed-map")
    print("    You will see how 1001 entries are distributed across 3 nodes.")

    print("\n" + "=" * 60)
    print("Map is ready. Now you can test node failures:")
    print("  - Stop one node:          docker stop hazelcast-node3")
    print("  - Verify data:            python3 task3_verify_data.py")
    print("  - Stop two sequentially:  docker stop hazelcast-node2 && sleep 10 && docker stop hazelcast-node3")
    print("  - Kill two simultaneously: docker kill hazelcast-node2 hazelcast-node3")
    print("=" * 60)

    client.shutdown()


if __name__ == "__main__":
    main()
