"""Shared Hazelcast client factory."""

import hazelcast


def create_client():
    """Create a Hazelcast client connected to the local Docker cluster."""
    return hazelcast.HazelcastClient(
        cluster_name="dev",
        cluster_members=["127.0.0.1:5701", "127.0.0.1:5702", "127.0.0.1:5703"],
        smart_routing=False,
    )
