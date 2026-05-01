import hashlib
from bisect import bisect_left

class ConsistentHashRing:
    def __init__(self, nodes=None, v_nodes=100):
        """
        :param nodes: List of node names (e.g., ['node1', 'node2'])
        :param v_nodes: Number of virtual nodes per physical node
        """
        self.v_nodes = v_nodes
        self.ring = []        # Sorted list of virtual node hashes (integers)
        self.nodes = {}       # Mapping of {hash: node_name}
        
        if nodes:
            for node in nodes:
                self.add_node(node)

    def _hash(self, key: str) -> int:
        """
        Generates an integer hash for a given string.
        Hint: Use hashlib.md5, encode the string, and convert hex to int.
        """
        md5_hash = hashlib.md5(key.encode()).hexdigest()
        return int(md5_hash, 16)

    def add_node(self, node_name: str):
        """
        Adds a node to the ring with multiple virtual node points.
        """
        for i in range(self.v_nodes):
            # Create a unique string for each virtual node
            # Example: "node1:0", "node1:1", etc.
            v_node_key = f"{node_name}:{i}"
            v_node_hash = self._hash(v_node_key)

            self.nodes[v_node_hash] = node_name
            self.ring.append(v_node_hash)
        
        self.ring.sort()
        pass

    def get_node(self, key: str) -> str:
        """
        Finds the "closest" node on the ring for a given key.
        """
        if not self.ring:
            return None

        key_hash = self._hash(key)
        server_index = bisect_left(self.ring, key_hash)

        if server_index==len(self.ring):
            server_index = 0

        return self.nodes[self.ring[server_index]]
