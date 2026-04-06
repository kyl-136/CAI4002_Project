from graph import Graph
from algorithm import dijkstra, a_star

graph = Graph()

graph.add_node("Library Entrance", 0, 0)
graph.add_node("Courtyard", 2, 1)
graph.add_node("Science Hall Entrance", 5, 1)
graph.add_node("Shortcut Path", 3, 0)
graph.add_node("Admin Office", 6, 2)

graph.add_edge("Library Entrance", "Courtyard", 3)
graph.add_edge("Courtyard", "Science Hall Entrance", 4)
graph.add_edge("Library Entrance", "Shortcut Path", 2)
graph.add_edge("Shortcut Path", "Science Hall Entrance", 2)
graph.add_edge("Science Hall Entrance", "Admin Office", 2)

distance_d, path_d = dijkstra(graph, "Library Entrance", "Admin Office")
distance_a, path_a = a_star(graph, "Library Entrance", "Admin Office")

print("Dijkstra:", distance_d, path_d)
print("A*:", distance_a, path_a)