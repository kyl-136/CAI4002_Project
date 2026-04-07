import json
from graph import Graph

def load_graph_from_json(filename):
    with open(filename, "r") as f:
        data = json.load(f)

    graph = Graph()

    for node in data["nodes"]:
        node_metadata = dict(node.get("metadata", {}))
        if "abbr" in node:
            node_metadata["abbr"] = node["abbr"]
        if "type" in node:
            node_metadata["type"] = node["type"]

        graph.add_node(
            node["id"],
            node["x"],
            node["y"],
            node_metadata
        )

    for edge in data["edges"]:
        graph.add_edge(
            edge["from"],
            edge["to"],
            edge["cost"],
            edge.get("bidirectional", True),
            edge.get("metadata", {})
        )

    return graph