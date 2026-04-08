import copy
 
 
class Graph:
    def __init__(self):
        self.nodes = {}
        self.adjacency = {}
        self._snapshot = None
 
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
 
    def save_snapshot(self):
        """Save the current edge state so it can be restored later."""
        self._snapshot = copy.deepcopy(self.adjacency)
 
    def restore_snapshot(self):
        """Restore edges to the last saved snapshot, undoing all dynamic changes."""
        if self._snapshot is not None:
            self.adjacency = copy.deepcopy(self._snapshot)