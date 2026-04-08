import math
import os
import random
import sys
import pygame
 
from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json
 
# ── Window & layout ────────────────────────────────────────────────────────────
WIDTH        = 1400
HEIGHT       = 900
PANEL_WIDTH  = 360
MAP_WIDTH    = WIDTH - PANEL_WIDTH
 
# ── Colours ────────────────────────────────────────────────────────────────────
BACKGROUND        = (245, 247, 250)
PANEL_BG          = (232, 236, 241)
PANEL_BORDER      = (185, 192, 202)
NODE_COLOR        = (52,  73,  94)
NODE_BORDER       = (255, 255, 255)
TEXT_COLOR        = (30,  41,  59)
EDGE_COLOR        = (160, 170, 185)
CLOSED_EDGE_COLOR = (200, 60,  60)
PATH_COLOR        = (52,  152, 219)
START_COLOR       = (46,  204, 113)
GOAL_COLOR        = (241, 196, 15)
BUTTON_COLOR      = (255, 255, 255)
BUTTON_BORDER     = (170, 180, 190)
BUTTON_HOVER      = (245, 248, 252)
INFO_BG           = (255, 255, 255)
TITLE_COLOR       = (20,  30,  45)
 
DIFFICULTY_COLORS = {
    "easy":        (46,  204, 113),   # green
    "average":     (230, 126, 34),    # orange
    "challenging": (192, 57,  43),    # red
}
 
# ── Drawing constants ──────────────────────────────────────────────────────────
NODE_RADIUS        = 11
EDGE_WIDTH         = 4
PATH_WIDTH         = 7
CLICK_NODE_RADIUS  = 16
EDGE_CLICK_THRESHOLD = 10
 
# ── Scenario pools per difficulty ──────────────────────────────────────────────
EASY_PAIRS = [
    ("Graham Center",  "SASC"),
    ("Graham Center",  "Owa Ehan"),
    ("MARC",           "Frost Art Museum"),
    ("Green Library",  "Deuxieme Maison"),
    ("WPAC",           "Frost Art Museum"),
]
 
AVERAGE_PAIRS = [
    ("Graham Center",         "Recreation Center"),
    ("Panther Residence Hall", "SASC"),
    ("Green Library",          "ECS Building"),
    ("Ryder Business Building","MARC"),
    ("Primera Casa",           "Wertheim Conservatory"),
]
 
CHALLENGING_PAIRS = [
    ("Main Entrance (SW 8th St)", "FIU Stadium"),
    ("Green Library",              "Frost Art Museum"),
    ("Wertheim Conservatory",      "WPAC"),
    ("CARTA",                      "WPAC"),
    ("Main Entrance (SW 8th St)", "MARC"),
]
 
SCENARIO_POOLS = {
    "easy":        EASY_PAIRS,
    "average":     AVERAGE_PAIRS,
    "challenging": CHALLENGING_PAIRS,
}
 
ALGORITHMS = ["Dijkstra", "A*"]
MODES      = ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]
DIFFICULTIES = ["easy", "average", "challenging"]
 
# ── Pygame init ────────────────────────────────────────────────────────────────
pygame.init()
pygame.display.set_caption("Campus AI Pathfinding Visualizer")
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock  = pygame.time.Clock()
 
font_small  = pygame.font.SysFont("arial", 16)
font        = pygame.font.SysFont("arial", 20)
font_medium = pygame.font.SysFont("arial", 24)
font_large  = pygame.font.SysFont("arial", 30, bold=True)
 
# ── Load graph ─────────────────────────────────────────────────────────────────
base_dir  = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
json_path = os.path.join(base_dir, "campus_map.json")
graph     = load_graph_from_json(json_path)
graph.save_snapshot()          # save clean state for resets
 
 
# ── Graph helpers ──────────────────────────────────────────────────────────────
def get_unique_edges(g):
    seen, edges = set(), []
    for from_node, neighbors in g.adjacency.items():
        for edge in neighbors:
            key = tuple(sorted((from_node, edge["to"])))
            if key not in seen:
                seen.add(key)
                edges.append((from_node, edge["to"]))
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
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))
 
 
# ── Coordinate transform ───────────────────────────────────────────────────────
def build_transform(g):
    xs = [d["x"] for d in g.nodes.values()]
    ys = [d["y"] for d in g.nodes.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    scale = min(
        (MAP_WIDTH - 120) / (max_x - min_x or 1),
        (HEIGHT - 120)    / (max_y - min_y or 1),
    )
    def to_screen(x, y):
        return (int(60 + (x - min_x) * scale),
                int(HEIGHT - 60 - (y - min_y) * scale))
    return to_screen
 
 
to_screen      = build_transform(graph)
node_positions = {nid: to_screen(d["x"], d["y"]) for nid, d in graph.nodes.items()}
 
original_closed_edges = {
    tuple(sorted((a, b)))
    for a, b in get_unique_edges(graph)
    if is_edge_closed(graph, a, b)
}
 
 
# ── Difficulty / obstacle logic ────────────────────────────────────────────────
def apply_difficulty_obstacles(difficulty, start, goal):
    """
    1. Restore graph to clean snapshot.
    2. For easy:       open every edge so the map is fully clean.
    3. For average:    compute the clean shortest path, then close 1 random
                       edge that lies ON that path — guaranteed to force a reroute.
    4. For challenging: same idea but close 2–3 path edges, occasionally making
                       the route impossible if the graph has no detour.
    Returns a human-readable list of obstacle descriptions.
    """
    graph.restore_snapshot()
 
    # Always open every edge first so the JSON-hardcoded closure on
    # Green Library → ECS never bleeds into average / challenging scenarios.
    for a, b in get_unique_edges(graph):
        graph.set_edge_closed(a, b, False)
 
    if difficulty == "easy":
        return []
 
    # Compute the clean shortest path BEFORE closing anything.
    clean = dijkstra(graph, start, goal, mode="shortest")
    path  = clean["path"]
 
    # Build the ordered list of edges on that path.
    path_edges = []
    if len(path) >= 2:
        path_edges = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
 
    obstacles = []
 
    if difficulty == "average" and path_edges:
        # Close exactly 1 randomly chosen edge from the path.
        chosen = random.choice(path_edges)
        graph.set_edge_closed(chosen[0], chosen[1], True)
        obstacles.append(f"Closed: {chosen[0]} → {chosen[1]}")
 
    elif difficulty == "challenging" and path_edges:
        # Close 2 edges when path is short, 3 when it's longer.
        # This sometimes leaves NO alternative route at all.
        num_to_close = 2 if len(path_edges) <= 3 else 3
        num_to_close = min(num_to_close, len(path_edges))
        chosen_edges = random.sample(path_edges, num_to_close)
        for a, b in chosen_edges:
            graph.set_edge_closed(a, b, True)
            obstacles.append(f"Closed: {a} → {b}")
 
    return obstacles
 
 
# ── State ──────────────────────────────────────────────────────────────────────
algorithm_index  = 1          # default A*
mode_index       = 0
difficulty_index = 0          # easy / average / challenging
start_node       = None
goal_node        = None
result           = None
active_obstacles = []         # displayed in the panel
 
 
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
 
 
def pick_random_scenario():
    """Pick a random start/goal for the current difficulty, apply path-aware obstacles, run."""
    global start_node, goal_node, active_obstacles
    difficulty = DIFFICULTIES[difficulty_index]
    pairs = SCENARIO_POOLS[difficulty]
    start_node, goal_node = random.choice(pairs)
    active_obstacles = apply_difficulty_obstacles(difficulty, start_node, goal_node)
    run_selected_algorithm()
 
 
# ── Buttons ────────────────────────────────────────────────────────────────────
class Button:
    def __init__(self, x, y, w, h, label, accent_color=None):
        self.rect         = pygame.Rect(x, y, w, h)
        self.label        = label
        self.accent_color = accent_color   # optional left-border accent
 
    def draw(self, is_hovered=False):
        fill = BUTTON_HOVER if is_hovered else BUTTON_COLOR
        pygame.draw.rect(screen, fill, self.rect, border_radius=10)
        pygame.draw.rect(screen, BUTTON_BORDER, self.rect, width=2, border_radius=10)
        if self.accent_color:
            accent_rect = pygame.Rect(self.rect.x, self.rect.y + 6,
                                      5, self.rect.height - 12)
            pygame.draw.rect(screen, self.accent_color, accent_rect, border_radius=3)
        text_surface = font.render(self.label, True, TEXT_COLOR)
        text_rect    = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
 
    def contains(self, pos):
        return self.rect.collidepoint(pos)
 
 
BX = MAP_WIDTH + 20
BW = PANEL_WIDTH - 40
BH = 44
GAP = 54
 
algorithm_button      = Button(BX, 70,          BW, BH, "")
mode_button           = Button(BX, 70 + GAP,    BW, BH, "")
difficulty_button     = Button(BX, 70 + GAP*2,  BW, BH, "", accent_color=None)
random_button         = Button(BX, 70 + GAP*3,  BW, BH, "🎲  Random Scenario")
clear_blocks_button   = Button(BX, 70 + GAP*4,  BW, BH, "Clear added obstructions")
reset_selection_button= Button(BX, 70 + GAP*5,  BW, BH, "Reset start / goal")
 
 
def update_button_labels():
    algorithm_button.label  = f"Algorithm: {ALGORITHMS[algorithm_index]}"
    mode_button.label       = f"Mode: {MODES[mode_index]}"
    diff                    = DIFFICULTIES[difficulty_index].capitalize()
    difficulty_button.label = f"Difficulty: {diff}"
    difficulty_button.accent_color = DIFFICULTY_COLORS[DIFFICULTIES[difficulty_index]]
 
 
# ── Drawing helpers ────────────────────────────────────────────────────────────
def wrap_text(text, use_font, max_width):
    words, lines, current = text.split(), [], ""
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
    screen.blit(use_font.render(text, True, color), (x, y))
 
 
def get_path_edges(path):
    if not path or len(path) < 2:
        return set()
    return {tuple(sorted((path[i], path[i+1]))) for i in range(len(path)-1)}
 
 
def draw_edges(path_edges):
    for from_node, to_node in get_unique_edges(graph):
        ax, ay = node_positions[from_node]
        bx, by = node_positions[to_node]
        edge_key = tuple(sorted((from_node, to_node)))
        closed   = is_edge_closed(graph, from_node, to_node)
 
        if edge_key in path_edges and not closed:
            color, width = PATH_COLOR, PATH_WIDTH
        elif closed:
            color, width = CLOSED_EDGE_COLOR, EDGE_WIDTH
        else:
            color, width = EDGE_COLOR, EDGE_WIDTH
 
        pygame.draw.line(screen, color, (ax, ay), (bx, by), width)
 
        if closed:
            mid = ((ax + bx) // 2, (ay + by) // 2)
            pygame.draw.circle(screen, CLOSED_EDGE_COLOR, mid, 6)
 
 
def draw_nodes():
    for node_id, data in graph.nodes.items():
        x, y  = node_positions[node_id]
        color = (START_COLOR if node_id == start_node
                 else GOAL_COLOR if node_id == goal_node
                 else NODE_COLOR)
        pygame.draw.circle(screen, color,       (x, y), NODE_RADIUS)
        pygame.draw.circle(screen, NODE_BORDER, (x, y), NODE_RADIUS, width=2)
        abbr = data["metadata"].get("abbr", node_id[:3].upper())
        screen.blit(font_small.render(abbr, True, TEXT_COLOR), (x + 12, y - 10))
 
 
def draw_legend():
    lx, ly = 24, HEIGHT - 120
    for color, label in [
        (START_COLOR,       "Start"),
        (GOAL_COLOR,        "Goal"),
        (PATH_COLOR,        "Current path"),
        (CLOSED_EDGE_COLOR, "Closed edge"),
    ]:
        pygame.draw.circle(screen, color, (lx + 8, ly + 8), 7)
        draw_text(label, font_small, TEXT_COLOR, lx + 24, ly)
        ly += 24
 
 
def draw_title():
    draw_text("Campus Map", font_large, TITLE_COLOR, 24, 20)
 
 
def draw_panel():
    pygame.draw.rect(screen, PANEL_BG, pygame.Rect(MAP_WIDTH, 0, PANEL_WIDTH, HEIGHT))
    pygame.draw.line(screen, PANEL_BORDER, (MAP_WIDTH, 0), (MAP_WIDTH, HEIGHT), 2)
    draw_text("Controls", font_large, TITLE_COLOR, MAP_WIDTH + 20, 24)
 
    mouse_pos = pygame.mouse.get_pos()
    for btn in (algorithm_button, mode_button, difficulty_button,
                random_button, clear_blocks_button, reset_selection_button):
        btn.draw(btn.contains(mouse_pos))
 
    # ── Info box ───────────────────────────────────────────────────────────────
    info_y  = 70 + GAP * 6 + 8
    info_h  = HEIGHT - info_y - 10
    info_rect = pygame.Rect(MAP_WIDTH + 20, info_y, PANEL_WIDTH - 40, info_h)
    pygame.draw.rect(screen, INFO_BG,      info_rect, border_radius=14)
    pygame.draw.rect(screen, BUTTON_BORDER, info_rect, width=2, border_radius=14)
 
    y = info_y + 16
 
    # How to use
    draw_text("How to use", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y);  y += 34
    for line in [
        "Left-click a node → set start.",
        "Left-click another node → set goal.",
        "Left-click a third node → replace start.",
        "Click an edge → toggle obstruction.",
        "Use 🎲 to auto-pick a scenario.",
    ]:
        for w in wrap_text(line, font_small, PANEL_WIDTH - 70):
            draw_text("• " + w, font_small, TEXT_COLOR, MAP_WIDTH + 35, y);  y += 22
        y += 2
 
    y += 10
    draw_text("Selection", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y);  y += 32
 
    for label, value, color in [
        ("Start", start_node or "None", START_COLOR if start_node else TEXT_COLOR),
        ("Goal",  goal_node  or "None", GOAL_COLOR  if goal_node  else TEXT_COLOR),
    ]:
        for w in wrap_text(f"{label}: {value}", font_small, PANEL_WIDTH - 70):
            draw_text(w, font_small, color, MAP_WIDTH + 35, y);  y += 22
        y += 4
 
    # Active obstacles
    if active_obstacles:
        y += 6
        draw_text("Obstacles", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y);  y += 30
        for obs in active_obstacles:
            for w in wrap_text(obs, font_small, PANEL_WIDTH - 70):
                draw_text("• " + w, font_small, CLOSED_EDGE_COLOR, MAP_WIDTH + 35, y)
                y += 20
        y += 4
 
    y += 10
    draw_text("Result", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y);  y += 32
 
    if result is None:
        draw_text("Pick a start and goal to run.", font_small, TEXT_COLOR, MAP_WIDTH + 35, y)
        return
 
    dist     = result["distance"]
    explored = result["explored"]
    rt_ms    = result["runtime"] * 1000
    path     = result["path"]
 
    if math.isinf(dist) or not path:
        draw_text("No path found.", font_small, CLOSED_EDGE_COLOR, MAP_WIDTH + 35, y);  y += 28
    else:
        draw_text(f"Distance: {dist:.1f} m",      font_small, TEXT_COLOR, MAP_WIDTH + 35, y);  y += 22
        draw_text(f"Nodes explored: {explored}",   font_small, TEXT_COLOR, MAP_WIDTH + 35, y);  y += 22
        draw_text(f"Runtime: {rt_ms:.3f} ms",      font_small, TEXT_COLOR, MAP_WIDTH + 35, y);  y += 28
 
        draw_text("Path", font_medium, TITLE_COLOR, MAP_WIDTH + 35, y);  y += 30
        for w in wrap_text(" → ".join(path), font_small, PANEL_WIDTH - 70):
            draw_text(w, font_small, TEXT_COLOR, MAP_WIDTH + 35, y);  y += 22
 
 
# ── Mouse helpers ──────────────────────────────────────────────────────────────
def get_node_under_mouse(pos):
    x, y = pos
    for nid, (nx, ny) in node_positions.items():
        if math.hypot(x - nx, y - ny) <= CLICK_NODE_RADIUS:
            return nid
    return None
 
 
def get_edge_under_mouse(pos):
    px, py = pos
    best_edge, best_dist = None, float("inf")
    for from_node, to_node in get_unique_edges(graph):
        ax, ay = node_positions[from_node]
        bx, by = node_positions[to_node]
        d = distance_point_to_segment(px, py, ax, ay, bx, by)
        if d < best_dist:
            best_dist, best_edge = d, (from_node, to_node)
    return best_edge if best_dist <= EDGE_CLICK_THRESHOLD else None
 
 
# ── Event handlers ─────────────────────────────────────────────────────────────
def handle_node_click(node_id):
    global start_node, goal_node
    if start_node is None:
        start_node = node_id
    elif goal_node is None:
        if node_id != start_node:
            goal_node = node_id
    else:
        start_node = node_id
        goal_node  = None
    run_selected_algorithm()
 
 
def handle_edge_click(edge):
    if not edge:
        return
    from_node, to_node = edge
    key             = tuple(sorted((from_node, to_node)))
    currently_closed = is_edge_closed(graph, from_node, to_node)
    # If it's a JSON-original closure that was re-opened, let user toggle it back
    graph.set_edge_closed(from_node, to_node, not currently_closed)
    run_selected_algorithm()
 
 
# ── Bootstrap ──────────────────────────────────────────────────────────────────
update_button_labels()
run_selected_algorithm()
 
# ── Main loop ──────────────────────────────────────────────────────────────────
running = True
while running:
    screen.fill(BACKGROUND)
    draw_title()
 
    path_edges = get_path_edges(result["path"]) if result and result.get("path") else set()
    draw_edges(path_edges)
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
 
            elif mode_button.contains(pos):
                mode_index = (mode_index + 1) % len(MODES)
                update_button_labels()
                run_selected_algorithm()
 
            elif difficulty_button.contains(pos):
                difficulty_index = (difficulty_index + 1) % len(DIFFICULTIES)
                update_button_labels()
                # Don't auto-apply obstacles — wait for Random or manual pick
 
            elif random_button.contains(pos):
                pick_random_scenario()
 
            elif clear_blocks_button.contains(pos):
                graph.restore_snapshot()
                active_obstacles.clear()
                run_selected_algorithm()
 
            elif reset_selection_button.contains(pos):
                start_node = None
                goal_node  = None
                result     = None
                active_obstacles.clear()
                graph.restore_snapshot()
 
            elif pos[0] < MAP_WIDTH:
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
            elif event.key == pygame.K_d:
                difficulty_index = (difficulty_index + 1) % len(DIFFICULTIES)
                update_button_labels()
            elif event.key == pygame.K_RETURN:
                pick_random_scenario()
            elif event.key == pygame.K_c:
                graph.restore_snapshot()
                active_obstacles.clear()
                run_selected_algorithm()
            elif event.key == pygame.K_r:
                start_node = None
                goal_node  = None
                result     = None
                active_obstacles.clear()
                graph.restore_snapshot()
 
    pygame.display.flip()
    clock.tick(60)
 
pygame.quit()
sys.exit()