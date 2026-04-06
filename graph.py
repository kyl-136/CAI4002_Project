# Define Nodes for A* graph
class Graph:
    def __init__(self):
        self.nodes = {}
        self.adjacency = {}

    def add_node(self, node_id, x, y, metadata=None):
        self.nodes[node_id] = {
            "x": x,
            "y": y,
            "metadata": metadata or {}
        }
        self.adjacency.setdefault(node_id, [])

    def add_edge(self, from_node, to_node, cost, bidirectional=True, metadata=None):
        self.adjacency[from_node].append({
            "to": to_node,
            "cost": cost,
            "metadata": metadata or {}
        })
        if bidirectional:
            self.adjacency[to_node].append({
                "to": from_node,
                "cost": cost,
                "metadata": metadata or {}
            })