import math
import os
import sys
import pygame

from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json

WIDTH = 1400
HEIGHT = 900
PANEL_WIDTH = 360
MAP_WIDTH = WIDTH - PANEL_WIDTH
BACKGROUND = (245, 247, 250)
PANEL_BG = (232, 236, 241)
PANEL_BORDER = (185, 192, 202)
NODE_COLOR = (52, 73, 94)
NODE_BORDER = (255, 255, 255)
TEXT_COLOR = (30, 41, 59)
EDGE_COLOR = (160, 170, 185)
CLOSED_EDGE_COLOR = (200, 60, 60)
PATH_COLOR = (52, 152, 219)
START_COLOR = (46, 204, 113)
GOAL_COLOR = (241, 196, 15)
BUTTON_COLOR = (255, 255, 255)
BUTTON_BORDER = (170, 180, 190)
BUTTON_HOVER = (245, 248, 252)
INFO_BG = (255, 255, 255)
TITLE_COLOR = (20, 30, 45)

NODE_RADIUS = 11
EDGE_WIDTH = 4
PATH_WIDTH = 7
CLICK_NODE_RADIUS = 16
EDGE_CLICK_THRESHOLD = 10

ALGORITHMS = ["Dijkstra", "A*"]
MODES = ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]

pygame.init()
pygame.display.set_caption("Campus AI Pathfinding Visualizer")
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

font_small = pygame.font.SysFont("arial", 16)
font = pygame.font.SysFont("arial", 20)
font_medium = pygame.font.SysFont("arial", 24)
font_large = pygame.font.SysFont("arial", 30, bold=True)

base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
json_path = os.path.join(base_dir, "campus_map.json")
graph = load_graph_from_json(json_path)

background_map = pygame.image.load(os.path.join(base_dir, "assets/fiumap.png")).convert()
background_map = pygame.transform.scale(background_map, (MAP_WIDTH, HEIGHT))

def get_unique_edges(g):
    seen = set()
    edges = []
    for from_node, neighbors in g.adjacency.items():
        for edge in neighbors:
            to_node = edge["to"]
            key = tuple(sorted((from_node, to_node)))
            if key in seen:
                continue
            seen.add(key)
            edges.append((from_node, to_node))
    return edges


def is_edge_closed(g, from_node, to_node):
    for edge in g.adjacency.get(from_node, []):
        if edge["to"] == to_node:
            return edge["metadata"].get("closed", False)
    return False


def clear_all_dynamic_closures(g, original_closed_edges):
    for from_node, to_node in get_unique_edges(g):
        should_be_closed = tuple(sorted((from_node, to_node))) in original_closed_edges
        g.set_edge_closed(from_node, to_node, should_be_closed)


def distance_point_to_segment(px, py, ax, ay, bx, by):
    dx = bx - ax
    dy = by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0, min(1, t))
    closest_x = ax + t * dx
    closest_y = ay + t * dy
    return math.hypot(px - closest_x, py - closest_y)


def build_transform(g):
    xs = [data["x"] for data in g.nodes.values()]
    ys = [data["y"] for data in g.nodes.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    usable_width = MAP_WIDTH - 120
    usable_height = HEIGHT - 120

    graph_width = max_x - min_x if max_x != min_x else 1
    graph_height = max_y - min_y if max_y != min_y else 1

    scale_x = usable_width / graph_width
    scale_y = usable_height / graph_height
    scale = min(scale_x, scale_y)

    def to_screen(x, y):
        sx = 60 + (x - min_x) * scale
        sy = HEIGHT - 60 - (y - min_y) * scale
        return int(sx), int(sy)

    return to_screen


node_positions = {
    node_id: (int(data["x"]), int(data["y"]))
    for node_id, data in graph.nodes.items()
}

original_closed_edges = {
    tuple(sorted((a, b)))
    for a, b in get_unique_edges(graph)
    if is_edge_closed(graph, a, b)
}

algorithm_index = 1
mode_index = 0
start_node = None
goal_node = None
result = None


def run_selected_algorithm():
    global result
    if not start_node or not goal_node:
        result = None
        return
    mode = MODES[mode_index]
    if ALGORITHMS[algorithm_index] == "Dijkstra":
        result = dijkstra(graph, start_node, goal_node, mode=mode)
    else:
        result = a_star(graph, start_node, goal_node, mode=mode)


def wrap_text(text, use_font, max_width):
    words = text.split()
    lines = []
    current = ""

    for word in words:
        test = word if not current else current + " " + word
        if use_font.size(test)[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def draw_text(text, use_font, color, x, y):
    surface = use_font.render(text, True, color)
    screen.blit(surface, (x, y))


class Button:
    def __init__(self, x, y, w, h, label):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label

    def draw(self, is_hovered=False):
        fill = BUTTON_HOVER if is_hovered else BUTTON_COLOR
        pygame.draw.rect(screen, fill, self.rect, border_radius=10)
        pygame.draw.rect(screen, BUTTON_BORDER, self.rect, width=2, border_radius=10)
        text_surface = font.render(self.label, True, TEXT_COLOR)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def contains(self, pos):
        return self.rect.collidepoint(pos)


algorithm_button = Button(MAP_WIDTH + 20, 80, PANEL_WIDTH - 40, 48, "")
mode_button = Button(MAP_WIDTH + 20, 150, PANEL_WIDTH - 40, 48, "")
clear_blocks_button = Button(MAP_WIDTH + 20, 220, PANEL_WIDTH - 40, 48, "Clear added obstructions")
reset_selection_button = Button(MAP_WIDTH + 20, 290, PANEL_WIDTH - 40, 48, "Reset start / goal")


def update_button_labels():
    algorithm_button.label = f"Algorithm: {ALGORITHMS[algorithm_index]}"
    mode_button.label = f"Mode: {MODES[mode_index]}"


def get_node_under_mouse(pos):
    x, y = pos
    for node_id, (nx, ny) in node_positions.items():
        if math.hypot(x - nx, y - ny) <= CLICK_NODE_RADIUS:
            return node_id
    return None


def get_edge_under_mouse(pos):
    px, py = pos
    closest_edge = None
    closest_distance = float("inf")

    for from_node, to_node in get_unique_edges(graph):
        points = get_edge_draw_points(from_node, to_node)

        for i in range(len(points) - 1):
            ax, ay = points[i]
            bx, by = points[i + 1]
            dist = distance_point_to_segment(px, py, ax, ay, bx, by)

            if dist < closest_distance:
                closest_distance = dist
                closest_edge = (from_node, to_node)

    if closest_distance <= EDGE_CLICK_THRESHOLD:
        return closest_edge
    return None


def get_path_segments(path):
    if not path or len(path) < 2:
        return []
    return [
        (path[i], path[i + 1])
        for i in range(len(path) - 1)
    ]

def get_edge_draw_points(from_node, to_node):
    ax, ay = node_positions[from_node]
    bx, by = node_positions[to_node]

    route_points = []

    for edge in graph.adjacency.get(from_node, []):
        if edge["to"] == to_node:
            route_points = edge["metadata"].get("route", [])
            break

    points = [(ax, ay)]

    for point in route_points:
        px, py = point
        points.append((int(px), int(py)))

    points.append((bx, by))
    return points


def draw_edges(path_segments):
    path_segment_set = set(path_segments)
    drawn = set()

    for from_node, neighbors in graph.adjacency.items():
        for edge in neighbors:
            to_node = edge["to"]
            undirected_key = tuple(sorted((from_node, to_node)))

            if undirected_key in drawn:
                continue
            drawn.add(undirected_key)

            closed = edge["metadata"].get("closed", False)
            color = CLOSED_EDGE_COLOR if closed else EDGE_COLOR
            width = EDGE_WIDTH

            draw_from = from_node
            draw_to = to_node

            if not closed:
                if (from_node, to_node) in path_segment_set:
                    color = PATH_COLOR
                    width = PATH_WIDTH
                    draw_from, draw_to = from_node, to_node
                elif (to_node, from_node) in path_segment_set:
                    color = PATH_COLOR
                    width = PATH_WIDTH
                    draw_from, draw_to = to_node, from_node

            points = get_edge_draw_points(draw_from, draw_to)

            if len(points) >= 2:
                pygame.draw.lines(screen, color, False, points, width)

            if closed:
                mid_index = len(points) // 2
                mid_x, mid_y = points[mid_index]
                pygame.draw.circle(screen, CLOSED_EDGE_COLOR, (mid_x, mid_y), 6)


def draw_nodes():
    for node_id, data in graph.nodes.items():
        x, y = node_positions[node_id]
        color = NODE_COLOR

        if node_id == start_node:
            color = START_COLOR
        elif node_id == goal_node:
            color = GOAL_COLOR

        pygame.draw.circle(screen, color, (x, y), NODE_RADIUS)
        pygame.draw.circle(screen, NODE_BORDER, (x, y), NODE_RADIUS, width=2)

        abbr = data["metadata"].get("abbr", node_id[:3].upper())
        label_surface = font_small.render(abbr, True, TEXT_COLOR)
        screen.blit(label_surface, (x + 12, y - 10))


def draw_title():
    draw_text("Campus Map", font_large, TITLE_COLOR, 24, 20)

def get_mouse_cartesian_coords():
    mx, my = pygame.mouse.get_pos()

    if mx >= MAP_WIDTH:
        return None

    center_x = MAP_WIDTH // 2
    center_y = HEIGHT // 2

    cart_x = mx - center_x
    cart_y = center_y - my

    return cart_x + 520, cart_y - 450


def draw_mouse_coordinates():
    coords = get_mouse_cartesian_coords()
    if coords is None:
        text = "Mouse: outside map"
    else:
        x, y = coords
        text = f"Mouse: ({x}, {y})"

    padding_x = 12
    padding_y = 10
    text_surface = font.render(text, True, TEXT_COLOR)
    text_rect = text_surface.get_rect()
    box_rect = pygame.Rect(
        20,
        58,
        text_rect.width + padding_x * 2,
        text_rect.height + padding_y * 2
    )

    pygame.draw.rect(screen, INFO_BG, box_rect, border_radius=10)
    pygame.draw.rect(screen, BUTTON_BORDER, box_rect, width=2, border_radius=10)
    screen.blit(text_surface, (box_rect.x + padding_x, box_rect.y + padding_y))


def draw_panel():
    panel_rect = pygame.Rect(MAP_WIDTH, 0, PANEL_WIDTH, HEIGHT)
    pygame.draw.rect(screen, PANEL_BG, panel_rect)
    pygame.draw.line(screen, PANEL_BORDER, (MAP_WIDTH, 0), (MAP_WIDTH, HEIGHT), 2)

    draw_text("Controls", font_large, TITLE_COLOR, MAP_WIDTH + 20, 24)

    mouse_pos = pygame.mouse.get_pos()
    algorithm_button.draw(algorithm_button.contains(mouse_pos))
    mode_button.draw(mode_button.contains(mouse_pos))
    clear_blocks_button.draw(clear_blocks_button.contains(mouse_pos))
    reset_selection_button.draw(reset_selection_button.contains(mouse_pos))

    info_rect = pygame.Rect(MAP_WIDTH + 20, 370, PANEL_WIDTH - 40, 480)
    pygame.draw.rect(screen, INFO_BG, info_rect, border_radius=14)
    pygame.draw.rect(screen, BUTTON_BORDER, info_rect, width=2, border_radius=14)

    y = 390
    draw_text("How to use", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y)
    y += 38

    instructions = [
        "Left click a node to choose a start.",
        "Left click another node to choose a goal.",
        "Left click a third node to replace the start.",
        "Click an edge to toggle an obstruction.",
        "Switch algorithm or mode anytime."
    ]

    for line in instructions:
        for wrapped in wrap_text(line, font_small, PANEL_WIDTH - 70):
            draw_text("• " + wrapped, font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
            y += 24
        y += 2

    y += 16
    draw_text("Current selection", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y)
    y += 36

    start_text = start_node if start_node else "None"
    goal_text = goal_node if goal_node else "None"

    for wrapped in wrap_text(f"Start: {start_text}", font_small, PANEL_WIDTH - 70):
        draw_text(wrapped, font_small, START_COLOR if start_node else TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 22

    y += 6
    for wrapped in wrap_text(f"Goal: {goal_text}", font_small, PANEL_WIDTH - 70):
        draw_text(wrapped, font_small, GOAL_COLOR if goal_node else TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 22

    y += 20
    draw_text("Result", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y)
    y += 36

    if result is None and (not start_node or not goal_node):
        draw_text("Pick a start and goal to run.", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        return

    if result is None:
        draw_text("No result available.", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        return

    distance = result["distance"]
    explored = result["explored"]
    runtime_ms = result["runtime"] * 1000
    path = result["path"]

    if math.isinf(distance) or not path:
        draw_text("No path found.", font_small, CLOSED_EDGE_COLOR, MAP_WIDTH + 35, y)
        y += 28
    else:
        draw_text(f"Distance: {distance:.2f}", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 24
        draw_text(f"Nodes explored: {explored}", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 24
        draw_text(f"Runtime: {runtime_ms:.3f} ms", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 30

        draw_text("Path", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y)
        y += 34

        path_text = " -> ".join(path)
        for wrapped in wrap_text(path_text, font_small, PANEL_WIDTH - 70):
            draw_text(wrapped, font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
            y += 22


def handle_node_click(node_id):
    global start_node, goal_node
    if start_node is None:
        start_node = node_id
    elif goal_node is None:
        if node_id != start_node:
            goal_node = node_id
    else:
        start_node = node_id
        goal_node = None
    run_selected_algorithm()


def handle_edge_click(edge):
    if not edge:
        return

    from_node, to_node = edge
    key = tuple(sorted((from_node, to_node)))
    currently_closed = is_edge_closed(graph, from_node, to_node)

    if currently_closed and key in original_closed_edges:
        graph.set_edge_closed(from_node, to_node, False)
    else:
        graph.set_edge_closed(from_node, to_node, not currently_closed)

    run_selected_algorithm()


def draw_legend():
    legend_x = 24
    legend_y = HEIGHT - 120

    items = [
        (START_COLOR, "Start"),
        (GOAL_COLOR, "Goal"),
        (PATH_COLOR, "Current path"),
        (CLOSED_EDGE_COLOR, "Closed edge")
    ]

    for i, (color, label) in enumerate(items):
        y = legend_y + i * 24
        pygame.draw.circle(screen, color, (legend_x + 8, y + 8), 7)
        draw_text(label, font_small, TEXT_COLOR, legend_x + 24, y)


update_button_labels()
run_selected_algorithm()

running = True
while running:
    screen.fill(BACKGROUND)
    screen.blit(background_map, (0, 0))
    draw_title()
    draw_mouse_coordinates()

    path_segments = get_path_segments(result["path"]) if result and result.get("path") else []
    draw_edges(path_segments)
    draw_nodes()
    draw_legend()
    draw_panel()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            if algorithm_button.contains(pos):
                algorithm_index = (algorithm_index + 1) % len(ALGORITHMS)
                update_button_labels()
                run_selected_algorithm()
                continue

            if mode_button.contains(pos):
                mode_index = (mode_index + 1) % len(MODES)
                update_button_labels()
                run_selected_algorithm()
                continue

            if clear_blocks_button.contains(pos):
                clear_all_dynamic_closures(graph, original_closed_edges)
                run_selected_algorithm()
                continue

            if reset_selection_button.contains(pos):
                start_node = None
                goal_node = None
                result = None
                continue

            if pos[0] < MAP_WIDTH:
                clicked_node = get_node_under_mouse(pos)
                if clicked_node:
                    handle_node_click(clicked_node)
                else:
                    clicked_edge = get_edge_under_mouse(pos)
                    if clicked_edge:
                        handle_edge_click(clicked_edge)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                algorithm_index = (algorithm_index + 1) % len(ALGORITHMS)
                update_button_labels()
                run_selected_algorithm()
            elif event.key == pygame.K_TAB:
                mode_index = (mode_index + 1) % len(MODES)
                update_button_labels()
                run_selected_algorithm()
            elif event.key == pygame.K_c:
                clear_all_dynamic_closures(graph, original_closed_edges)
                run_selected_algorithm()
            elif event.key == pygame.K_r:
                start_node = None
                goal_node = None
                result = None

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()