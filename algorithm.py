import heapq
import math

import heapq

# Path Reconstruction
def reconstruct_path(previous, start, goal):
    path = []
    current = goal

    while current is not None:
        path.append(current)
        current = previous[current]

    path.reverse()

    if not path or path[0] != start:
        return []

    return path

# Main Djikstra algorithm
def dijkstra(graph, start, goal):
    distances = {node: float("inf") for node in graph.nodes}
    previous = {node: None for node in graph.nodes}
    distances[start] = 0

    pq = [(0, start)]

    while pq:
        current_distance, current_node = heapq.heappop(pq)

        if current_node == goal:
            break

        if current_distance > distances[current_node]:
            continue

        for edge in graph.adjacency[current_node]:
            neighbor = edge["to"]
            cost = edge["cost"]

            if edge["metadata"].get("closed", False):
                continue

            new_distance = current_distance + cost

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current_node
                heapq.heappush(pq, (new_distance, neighbor))

    return distances[goal], reconstruct_path(previous, start, goal)

# Heuristics for A*
def heuristic(graph, node_a, node_b):
    x1, y1 = graph.nodes[node_a]["x"], graph.nodes[node_a]["y"]
    x2, y2 = graph.nodes[node_b]["x"], graph.nodes[node_b]["y"]
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

#Main A* algorithm
def a_star(graph, start, goal):
    g_score = {node: float("inf") for node in graph.nodes}
    f_score = {node: float("inf") for node in graph.nodes}
    previous = {node: None for node in graph.nodes}

    g_score[start] = 0
    f_score[start] = heuristic(graph, start, goal)

    pq = [(f_score[start], start)]

    while pq:
        _, current = heapq.heappop(pq)

        if current == goal:
            break

        for edge in graph.adjacency[current]:
            neighbor = edge["to"]

            if edge["metadata"].get("closed", False):
                continue

            tentative_g = g_score[current] + edge["cost"]

            if tentative_g < g_score[neighbor]:
                previous[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(graph, neighbor, goal)
                heapq.heappush(pq, (f_score[neighbor], neighbor))

    return g_score[goal], reconstruct_path(previous, start, goal)