import copy

class Graph:
    def __init__(self):
        self.nodes = {}
        self.adjacency = {}
        self.render_edges = []

    def add_node(self, node_id, x, y, metadata=None):
        self.nodes[node_id] = {
            "x": x,
            "y": y,
            "metadata": metadata or {}
        }
        self.adjacency.setdefault(node_id, [])

    def add_edge(self, from_node, to_node, cost, bidirectional=True, metadata=None):
        self.render_edges.append((from_node, to_node))

        forward_metadata = copy.deepcopy(metadata or {})
        self.adjacency[from_node].append({
            "to": to_node,
            "cost": cost,
            "metadata": forward_metadata
        })

        if bidirectional:
            reverse_metadata = copy.deepcopy(metadata or {})
            if "route" in reverse_metadata:
                reverse_metadata["route"] = list(reversed(reverse_metadata["route"]))

            self.adjacency[to_node].append({
                "to": from_node,
                "cost": cost,
                "metadata": reverse_metadata
            })

    def set_edge_closed(self, from_node, to_node, closed=True):
        for edge in self.adjacency.get(from_node, []):
            if edge["to"] == to_node:
                edge["metadata"]["closed"] = closed

        for edge in self.adjacency.get(to_node, []):
            if edge["to"] == from_node:
                edge["metadata"]["closed"] = closed

    def set_edge_cost(self, from_node, to_node, new_cost):
        for edge in self.adjacency.get(from_node, []):
            if edge["to"] == to_node:
                edge["cost"] = new_cost

        for edge in self.adjacency.get(to_node, []):
            if edge["to"] == from_node:
                edge["cost"] = new_cost