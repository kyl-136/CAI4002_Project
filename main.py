from algorithm import dijkstra, a_star
from data_loader import *

graph = load_graph_from_json("campus_map.json")

# Result when paths are open and empty (no closure, no crowds)
distance_d, path_d = dijkstra(graph, "Library Entrance", "Admin Office")
distance_a, path_a = a_star(graph, "Library Entrance", "Admin Office")

print("Before closure")
print("Dijkstra:", distance_d, path_d)
print("A*:", distance_a, path_a)


# Block the shortcut path and show the result
graph.set_edge_closed("Library Entrance", "Shortcut Path", True)

distance_d, path_d = dijkstra(graph, "Library Entrance", "Admin Office")
distance_a, path_a = a_star(graph, "Library Entrance", "Admin Office")

print()
print("After closure")
print("Dijkstra:", distance_d, path_d)
print("A*:", distance_a, path_a)


# Increasing the path cost (i.e. there is a crowd of people on the shortcut) does the same thing
graph.set_edge_cost("Library Entrance", "Shortcut Path", 8)

distance_d, path_d = dijkstra(graph, "Library Entrance", "Admin Office")
distance_a, path_a = a_star(graph, "Library Entrance", "Admin Office")

print()
print("Increasing Path Cost")
print("Dijkstra:", distance_d, path_d)
print("A*:", distance_a, path_a)