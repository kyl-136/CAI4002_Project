from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json

graph = load_graph_from_json("campus_map.json")

tests = [
    ("Easy", "Graham Center", "SASC"),
    ("Average", "Graham Center", "Recreation Center"),
    ("Challenging", "Main Entrance (SW 8th St)", "FIU Stadium"),
    ("Closed Path", "Green Library", "ECS Building")
]

for label, start, goal in tests:
    print(f"\n===== {label} CASE =====")
    print(f"Start: {start}")
    print(f"Goal: {goal}")

    d = dijkstra(graph, start, goal)
    a = a_star(graph, start, goal)

    print("\nDijkstra:")
    print(f"  Distance: {d['distance']}")
    print(f"  Path: {' -> '.join(d['path'])}")
    print(f"  Nodes explored: {d['explored']}")
    print(f"  Runtime: {d['runtime']:.8f}")

    print("\nA*:")
    print(f"  Distance: {a['distance']}")
    print(f"  Path: {' -> '.join(a['path'])}")
    print(f"  Nodes explored: {a['explored']}")
    print(f"  Runtime: {a['runtime']:.8f}")