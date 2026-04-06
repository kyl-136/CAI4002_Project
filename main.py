from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json

graph = load_graph_from_json("campus_map.json")

tests = [
    ("Easy", "Graham Center", "SASC"),
    ("Average", "Graham Center", "Recreation Center"),
    ("Challenging", "Main Entrance (SW 8th St)", "FIU Stadium")
]

for label, start, goal in tests:
    d = dijkstra(graph, start, goal)
    a = a_star(graph, start, goal)

    print(f"\n=== {label} Case ===")
    print(f"Start: {start}")
    print(f"Goal: {goal}")

    print("\nDijkstra:")
    print("Distance:", d["distance"])
    print("Path:", " -> ".join(d["path"]))
    print("Nodes explored:", d["explored"])
    print("Runtime:", d["runtime"])

    print("\nA*:")
    print("Distance:", a["distance"])
    print("Path:", " -> ".join(a["path"]))
    print("Nodes explored:", a["explored"])
    print("Runtime:", a["runtime"])