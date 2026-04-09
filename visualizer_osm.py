import math
import os
import pygame

from algorithm import dijkstra, a_star
from data_loader import load_graph_from_osm, load_places_from_json, snap_places_to_graph


WIDTH = 1400
HEIGHT = 900
PANEL_WIDTH = 360
MAP_WIDTH = WIDTH - PANEL_WIDTH

BACKGROUND = (245, 247, 250)
PANEL_BG = (232, 236, 241)
PANEL_BORDER = (185, 192, 202)
TEXT_COLOR = (30, 41, 59)
TITLE_COLOR = (20, 30, 45)

NETWORK_COLOR = (180, 188, 198)
PATH_COLOR = (52, 152, 219)
START_COLOR = (46, 204, 113)
GOAL_COLOR = (241, 196, 15)
PLACE_COLOR = (52, 73, 94)
PLACE_BORDER = (255, 255, 255)
BUTTON_COLOR = (255, 255, 255)
BUTTON_BORDER = (170, 180, 190)
BUTTON_HOVER = (245, 248, 252)
INFO_BG = (255, 255, 255)
CLOSED_EDGE_COLOR = (200, 60, 60)

NETWORK_WIDTH = 2
PATH_WIDTH = 6
PLACE_RADIUS = 8
CLICK_RADIUS = 16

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

base_dir = os.path.dirname(os.path.abspath(__file__))
osm_path = os.path.join(base_dir, "assets", "correctedOSMmap.osm")
places_path = os.path.join(base_dir, "campus_map2.json")

graph = load_graph_from_osm(osm_path)
places = load_places_from_json(places_path)
snapped_places = snap_places_to_graph(graph, places)

algorithm_index = 1
mode_index = 0
start_place = None
goal_place = None
result = None

background_map = pygame.image.load(os.path.join(base_dir, "assets/correctedFIUmap.png")).convert()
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


# def build_transform(g):
#     xs = [data["x"] for data in g.nodes.values()]
#     ys = [data["y"] for data in g.nodes.values()]
#
#     min_x, max_x = min(xs), max(xs)
#     min_y, max_y = min(ys), max(ys)
#
#     padding = 30
#     usable_width = MAP_WIDTH - 2 * padding
#     usable_height = HEIGHT - 2 * padding
#
#     graph_width = max_x - min_x if max_x != min_x else 1
#     graph_height = max_y - min_y if max_y != min_y else 1
#
#     scale = min(usable_width / graph_width, usable_height / graph_height)
#
#     def to_screen(x, y):
#         sx = padding + (x - min_x) * scale
#         sy = HEIGHT - padding - (y - min_y) * scale
#         return int(sx), int(sy)
#
#     return to_screen

# background_map = pygame.image.load(os.path.join(base_dir, "assets", "fiumap.png")).convert()

# Start with these values and tune them until the walkways line up
OSM_SCALE = 0.9
OSM_OFFSET_X = 520
OSM_OFFSET_Y = 440

def to_screen(x, y):
    sx = x * OSM_SCALE + OSM_OFFSET_X
    sy = OSM_OFFSET_Y - y * OSM_SCALE
    return int(sx), int(sy)


# to_screen = build_transform(graph)

node_positions = {
    node_id: to_screen(data["x"], data["y"])
    for node_id, data in graph.nodes.items()
}

place_positions = {
    place_name: to_screen(place["x"], place["y"])
    for place_name, place in snapped_places.items()
}


def run_selected_algorithm():
    global result

    if not start_place or not goal_place:
        result = None
        return

    start_node = snapped_places[start_place]["node_id"]
    goal_node = snapped_places[goal_place]["node_id"]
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
reset_selection_button = Button(MAP_WIDTH + 20, 220, PANEL_WIDTH - 40, 48, "Reset start / goal")


def update_button_labels():
    algorithm_button.label = f"Algorithm: {ALGORITHMS[algorithm_index]}"
    mode_button.label = f"Mode: {MODES[mode_index]}"


def get_place_under_mouse(pos):
    px, py = pos

    for place_name, (x, y) in place_positions.items():
        if math.hypot(px - x, py - y) <= CLICK_RADIUS:
            return place_name

    return None


def get_path_edges(path):
    if not path or len(path) < 2:
        return set()

    return {
        tuple(sorted((path[i], path[i + 1])))
        for i in range(len(path) - 1)
    }


def draw_network(path_edges):
    for from_node, to_node in get_unique_edges(graph):
        ax, ay = node_positions[from_node]
        bx, by = node_positions[to_node]
        key = tuple(sorted((from_node, to_node)))

        color = PATH_COLOR if key in path_edges else NETWORK_COLOR
        width = PATH_WIDTH if key in path_edges else NETWORK_WIDTH

        pygame.draw.line(screen, color, (ax, ay), (bx, by), width)


def draw_places():
    for place_name, place in snapped_places.items():
        x, y = place_positions[place_name]
        color = PLACE_COLOR

        if place_name == start_place:
            color = START_COLOR
        elif place_name == goal_place:
            color = GOAL_COLOR

        pygame.draw.circle(screen, color, (x, y), PLACE_RADIUS)
        pygame.draw.circle(screen, PLACE_BORDER, (x, y), PLACE_RADIUS, width=2)

        abbr = place.get("abbr", place_name[:3].upper())
        label_surface = font_small.render(abbr, True, TEXT_COLOR)
        screen.blit(label_surface, (x + 10, y - 10))


def draw_title():
    draw_text("FIU OSM Walkway Network", font_large, TITLE_COLOR, 24, 20)


def draw_panel():
    panel_rect = pygame.Rect(MAP_WIDTH, 0, PANEL_WIDTH, HEIGHT)
    pygame.draw.rect(screen, PANEL_BG, panel_rect)
    pygame.draw.line(screen, PANEL_BORDER, (MAP_WIDTH, 0), (MAP_WIDTH, HEIGHT), 2)

    draw_text("Controls", font_large, TITLE_COLOR, MAP_WIDTH + 20, 24)

    mouse_pos = pygame.mouse.get_pos()
    algorithm_button.draw(algorithm_button.contains(mouse_pos))
    mode_button.draw(mode_button.contains(mouse_pos))
    reset_selection_button.draw(reset_selection_button.contains(mouse_pos))

    info_rect = pygame.Rect(MAP_WIDTH + 20, 300, PANEL_WIDTH - 40, 550)
    pygame.draw.rect(screen, INFO_BG, info_rect, border_radius=14)
    pygame.draw.rect(screen, BUTTON_BORDER, info_rect, width=2, border_radius=14)

    y = 320
    draw_text("How to use", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y)
    y += 38

    instructions = [
        "Click a labeled campus place to choose a start.",
        "Click another place to choose a goal.",
        "Click a third place to replace the start.",
        "Switch algorithm or mode anytime.",
        "This map is routed from OpenStreetMap walkway data."
    ]

    for line in instructions:
        for wrapped in wrap_text(line, font_small, PANEL_WIDTH - 70):
            draw_text("• " + wrapped, font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
            y += 24
        y += 2

    y += 16
    draw_text("Current selection", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y)
    y += 36

    start_text = start_place if start_place else "None"
    goal_text = goal_place if goal_place else "None"

    for wrapped in wrap_text(f"Start: {start_text}", font_small, PANEL_WIDTH - 70):
        draw_text(wrapped, font_small, START_COLOR if start_place else TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 22

    y += 6
    for wrapped in wrap_text(f"Goal: {goal_text}", font_small, PANEL_WIDTH - 70):
        draw_text(wrapped, font_small, GOAL_COLOR if goal_place else TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 22

    y += 20
    draw_text("Result", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y)
    y += 36

    if result is None and (not start_place or not goal_place):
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
        draw_text(f"Distance: {distance:.2f} m", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 24
        draw_text(f"Nodes explored: {explored}", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 24
        draw_text(f"Runtime: {runtime_ms:.3f} ms", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        y += 30
        draw_text(f"Path nodes: {len(path)}", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)


def handle_place_click(place_name):
    global start_place, goal_place

    if start_place is None:
        start_place = place_name
    elif goal_place is None:
        if place_name != start_place:
            goal_place = place_name
    else:
        start_place = place_name
        goal_place = None

    run_selected_algorithm()


def draw_legend():
    legend_x = 24
    legend_y = HEIGHT - 110

    items = [
        (START_COLOR, "Start"),
        (GOAL_COLOR, "Goal"),
        (PATH_COLOR, "Current route"),
        (PLACE_COLOR, "Campus place")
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

    path_edges = get_path_edges(result["path"]) if result and result.get("path") else set()
    draw_network(path_edges)
    draw_places()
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

            if reset_selection_button.contains(pos):
                start_place = None
                goal_place = None
                result = None
                continue

            if pos[0] < MAP_WIDTH:
                place_name = get_place_under_mouse(pos)
                if place_name:
                    handle_place_click(place_name)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()