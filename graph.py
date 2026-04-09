import math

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
        self.adjacency.setdefault(from_node, [])
        self.adjacency[from_node].append({
            "to": to_node,
            "cost": cost,
            "metadata": metadata or {}
        })
        if bidirectional:
            self.adjacency.setdefault(to_node, [])
            self.adjacency[to_node].append({
                "to": from_node,
                "cost": cost,
                "metadata": metadata or {}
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

    def nearest_node(self, x, y):
        best_node = None
        best_distance = float("inf")

        for node_id, data in self.nodes.items():
            dx = data["x"] - x
            dy = data["y"] - y
            dist = math.hypot(dx, dy)

            if dist < best_distance:
                best_distance = dist
                best_node = node_id

        return best_node, best_distance