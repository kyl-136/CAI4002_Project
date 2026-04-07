from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json

graph = load_graph_from_json("campus_map.json")

tests = [
    ("Easy", "Graham Center", "SASC"),
    ("Average", "Graham Center", "Recreation Center"),
    ("Challenging", "Main Entrance (SW 8th St)", "FIU Stadium"),
    ("Closed Path Check", "Green Library", "ECS Building")
]

print("Scenario,Algorithm,Start,Goal,Distance,Path,Nodes Explored,Runtime")

for label, start, goal in tests:
    d = dijkstra(graph, start, goal)
    a = a_star(graph, start, goal)

    d_path = " -> ".join(d["path"])
    a_path = " -> ".join(a["path"])

    print(f'{label},Dijkstra,{start},{goal},{d["distance"]},"{d_path}",{d["explored"]},{d["runtime"]}')
    print(f'{label},A*,{start},{goal},{a["distance"]},"{a_path}",{a["explored"]},{a["runtime"]}')