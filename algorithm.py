import heapq
import math
import time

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


def edge_allowed(edge, mode="shortest"):
    metadata = edge["metadata"]

    if metadata.get("closed", False):
        return False

    if mode == "accessible" and not metadata.get("accessible", True):
        return False

    return True


def adjusted_cost(edge, mode="shortest"):
    cost = edge["cost"]
    metadata = edge["metadata"]

    if mode == "indoor_preferred" and not metadata.get("indoor", False):
        cost += 40

    if mode == "avoid_shortcuts" and metadata.get("type") == "shortcut":
        cost += 30

    return cost


def dijkstra(graph, start, goal, mode="shortest"):
    distances = {node: float("inf") for node in graph.nodes}
    previous = {node: None for node in graph.nodes}
    distances[start] = 0

    pq = [(0, start)]
    explored = 0
    start_time = time.perf_counter()

    while pq:
        current_distance, current_node = heapq.heappop(pq)

        if current_distance > distances[current_node]:
            continue

        explored += 1

        if current_node == goal:
            break

        for edge in graph.adjacency[current_node]:
            if not edge_allowed(edge, mode):
                continue

            neighbor = edge["to"]
            cost = adjusted_cost(edge, mode)
            new_distance = current_distance + cost

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current_node
                heapq.heappush(pq, (new_distance, neighbor))

    end_time = time.perf_counter()

    return {
        "distance": distances[goal],
        "path": reconstruct_path(previous, start, goal),
        "explored": explored,
        "runtime": end_time - start_time,
        "mode": mode
    }


def heuristic(graph, node_a, node_b):
    x1, y1 = graph.nodes[node_a]["x"], graph.nodes[node_a]["y"]
    x2, y2 = graph.nodes[node_b]["x"], graph.nodes[node_b]["y"]
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def a_star(graph, start, goal, mode="shortest"):
    g_score = {node: float("inf") for node in graph.nodes}
    f_score = {node: float("inf") for node in graph.nodes}
    previous = {node: None for node in graph.nodes}

    g_score[start] = 0
    f_score[start] = heuristic(graph, start, goal)

    pq = [(f_score[start], start)]
    explored = 0
    start_time = time.perf_counter()

    while pq:
        current_f, current = heapq.heappop(pq)

        if current_f > f_score[current]:
            continue

        explored += 1

        if current == goal:
            break

        for edge in graph.adjacency[current]:
            if not edge_allowed(edge, mode):
                continue

            neighbor = edge["to"]
            cost = adjusted_cost(edge, mode)
            tentative_g = g_score[current] + cost

            if tentative_g < g_score[neighbor]:
                previous[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(graph, neighbor, goal)
                heapq.heappush(pq, (f_score[neighbor], neighbor))

    end_time = time.perf_counter()

    return {
        "distance": g_score[goal],
        "path": reconstruct_path(previous, start, goal),
        "explored": explored,
        "runtime": end_time - start_time,
        "mode": mode
    }