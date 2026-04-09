import os

from algorithm import dijkstra, a_star
from data_loader import load_graph_from_osm, load_places_from_json, snap_places_to_graph


base_dir = os.path.dirname(os.path.abspath(__file__))

osm_path = os.path.join(base_dir, "assets", "map.osm")
places_path = os.path.join(base_dir, "campus_map.json")

graph = load_graph_from_osm(osm_path)
places = load_places_from_json(places_path)
snapped_places = snap_places_to_graph(graph, places)

tests = [
    ("Easy", "Graham Center", "SASC"),
    ("Average", "Graham Center", "Recreation Center"),
    ("Challenging", "Main Entrance (SW 8th St)", "FIU Stadium")
]

modes = ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]

for label, start_name, goal_name in tests:
    if start_name not in snapped_places or goal_name not in snapped_places:
        print(f"\n=== {label} Case ===")
        print("Skipped because one or both places could not be snapped to the OSM graph.")
        continue

    start = snapped_places[start_name]["node_id"]
    goal = snapped_places[goal_name]["node_id"]

    print(f"\n=== {label} Case ===")
    print(f"Start: {start_name}")
    print(f"Goal: {goal_name}")

    for mode in modes:
        d = dijkstra(graph, start, goal, mode=mode)
        a = a_star(graph, start, goal, mode=mode)

        print(f"\n--- Mode: {mode} ---")

        print("\nDijkstra:")
        print("Distance:", f"{d['distance']:.2f} meters" if d["path"] else "No path found")
        print("Path nodes:", len(d["path"]))
        print("Nodes explored:", d["explored"])
        print("Runtime:", d["runtime"])

        print("\nA*:")
        print("Distance:", f"{a['distance']:.2f} meters" if a["path"] else "No path found")
        print("Path nodes:", len(a["path"]))
        print("Nodes explored:", a["explored"])
        print("Runtime:", a["runtime"])