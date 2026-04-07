from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json

graph = load_graph_from_json("campus_map.json")

tests = [
    ("Easy", "Graham Center", "SASC"),
    ("Average", "Graham Center", "Recreation Center"),
    ("Challenging", "Main Entrance (SW 8th St)", "FIU Stadium")
]

modes = ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]

for label, start, goal in tests:
    print(f"\n=== {label} Case ===")
    print(f"Start: {start}")
    print(f"Goal: {goal}")

    for mode in modes:
        d = dijkstra(graph, start, goal, mode=mode)
        a = a_star(graph, start, goal, mode=mode)

        print(f"\n--- Mode: {mode} ---")

        print("\nDijkstra:")
        print("Distance:", d["distance"])
        print("Path:", " -> ".join(d["path"]) if d["path"] else "No path found")
        print("Nodes explored:", d["explored"])
        print("Runtime:", d["runtime"])

        print("\nA*:")
        print("Distance:", a["distance"])
        print("Path:", " -> ".join(a["path"]) if a["path"] else "No path found")
        print("Nodes explored:", a["explored"])
        print("Runtime:", a["runtime"])