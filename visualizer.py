import math
import os
import random
import sys
import pygame

from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json
from ai_mode_predictor import RouteModePredictor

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
SCROLLBAR_COLOR   = (180, 190, 200)

DIFFICULTY_COLORS = {
    "easy":        (46,  204, 113),
    "average":     (230, 126, 34),
    "challenging": (192, 57,  43),
}

PANEL_WIDTH = 360
NODE_RADIUS = 11
EDGE_WIDTH  = 4
PATH_WIDTH  = 7
CLICK_NODE_RADIUS    = 16
EDGE_CLICK_THRESHOLD = 10
BH  = 34
GAP = 44

# ── Scenario pools ─────────────────────────────────────────────────────────────
EASY_PAIRS = [
    ("Graham Center", "SASC"),
    ("Graham Center", "Owa Ehan"),
    ("MARC", "Frost Art Museum"),
    ("Green Library", "Deuxieme Maison"),
    ("WPAC", "Frost Art Museum"),
]
AVERAGE_PAIRS = [
    ("Graham Center", "Recreation Center"),
    ("Panther Residence Hall", "SASC"),
    ("Green Library", "ECS Building"),
    ("Ryder Business Building", "MARC"),
    ("Primera Casa", "Wertheim Conservatory"),
]
CHALLENGING_PAIRS = [
    ("Main Entrance (SW 8th St)", "FIU Stadium"),
    ("Green Library", "Frost Art Museum"),
    ("Wertheim Conservatory", "WPAC"),
    ("CARTA", "WPAC"),
    ("Main Entrance (SW 8th St)", "MARC"),
]
SCENARIO_POOLS = {
    "easy": EASY_PAIRS,
    "average": AVERAGE_PAIRS,
    "challenging": CHALLENGING_PAIRS,
}

ALGORITHMS   = ["Dijkstra", "A*"]
MODES        = ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]
DIFFICULTIES = ["easy", "average", "challenging"]
WEATHER_OPTIONS     = ["sunny", "rainy", "hot"]
URGENCY_OPTIONS     = ["low", "medium", "high"]
YES_NO_OPTIONS      = ["no", "yes"]

# ── Pygame init ────────────────────────────────────────────────────────────────
pygame.init()
pygame.display.set_caption("Campus AI Pathfinding Visualizer")

# Get actual screen size so default window fits
_info = pygame.display.Info()
WIDTH  = min(1400, _info.current_w)
HEIGHT = min(820,  _info.current_h - 60)
IS_FULLSCREEN = False

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
clock  = pygame.time.Clock()

font_small  = pygame.font.SysFont("arial", 14)
font        = pygame.font.SysFont("arial", 17)
font_medium = pygame.font.SysFont("arial", 20)
font_large  = pygame.font.SysFont("arial", 26, bold=True)

# ── Load graph ─────────────────────────────────────────────────────────────────
base_dir      = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
json_path     = os.path.join(base_dir, "campus_map.json")
graph         = load_graph_from_json(json_path)
graph.save_snapshot()
mode_predictor = RouteModePredictor(os.path.join(base_dir, "route_mode_dataset.csv"))

# ── Derived layout values (recalculated on resize/fullscreen) ──────────────────
def get_layout():
    w, h = screen.get_size()
    map_w  = w - PANEL_WIDTH
    info_y = 56 + GAP * 12 + 6
    info_h = h - info_y - 8
    bx     = map_w + 20
    bw     = PANEL_WIDTH - 40
    return w, h, map_w, info_y, info_h, bx, bw

# ── Graph helpers ──────────────────────────────────────────────────────────────
def get_unique_edges(g):
    seen, edges = set(), []
    for fn, nbrs in g.adjacency.items():
        for edge in nbrs:
            k = tuple(sorted((fn, edge["to"])))
            if k not in seen:
                seen.add(k); edges.append((fn, edge["to"]))
    return edges

def is_edge_closed(g, a, b):
    for edge in g.adjacency.get(a, []):
        if edge["to"] == b:
            return edge["metadata"].get("closed", False)
    return False

def distance_point_to_segment(px, py, ax, ay, bx, by):
    dx, dy = bx-ax, by-ay
    if dx == 0 and dy == 0:
        return math.hypot(px-ax, py-ay)
    t = max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))

def build_node_positions():
    w, h, map_w, *_ = get_layout()
    xs = [d["x"] for d in graph.nodes.values()]
    ys = [d["y"] for d in graph.nodes.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    scale = min((map_w - 120) / (max_x - min_x or 1),
                (h - 140)    / (max_y - min_y or 1))
    return {nid: (int(60 + (d["x"]-min_x)*scale),
                  int(h - 60 - (d["y"]-min_y)*scale))
            for nid, d in graph.nodes.items()}

node_positions = build_node_positions()

# ── Difficulty / obstacle logic ────────────────────────────────────────────────
def apply_difficulty_obstacles(difficulty, start, goal):
    graph.restore_snapshot()
    for a, b in get_unique_edges(graph):
        graph.set_edge_closed(a, b, False)
    if difficulty == "easy":
        return []
    clean      = dijkstra(graph, start, goal, mode="shortest")
    path       = clean["path"]
    path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)] if len(path) >= 2 else []
    obstacles  = []
    if difficulty == "average" and path_edges:
        a, b = random.choice(path_edges)
        graph.set_edge_closed(a, b, True)
        obstacles.append(f"Closed: {a} → {b}")
    elif difficulty == "challenging" and path_edges:
        n = min(2 if len(path_edges) <= 3 else 3, len(path_edges))
        for a, b in random.sample(path_edges, n):
            graph.set_edge_closed(a, b, True)
            obstacles.append(f"Closed: {a} → {b}")
    return obstacles

# ── State ──────────────────────────────────────────────────────────────────────
algorithm_index  = 1
mode_index       = 0
difficulty_index = 0
start_node       = None
goal_node        = None
result           = None
active_obstacles = []

weather_index       = 0
urgency_index       = 0
accessibility_index = 0
indoor_index        = 0
shortcut_index      = 0
ai_recommended_mode = None
ai_reason_text      = ""
baseline_result     = None
route_changed_by_ai = False

info_scroll_y      = 0
info_content_height = 0   # updated each frame by draw_panel

def run_selected_algorithm():
    global result
    if not start_node or not goal_node:
        result = None; return
    mode = MODES[mode_index]
    result = (dijkstra if ALGORITHMS[algorithm_index]=="Dijkstra" else a_star)(
        graph, start_node, goal_node, mode=mode)

def run_ai_recommendation():
    global mode_index, ai_recommended_mode, result, ai_reason_text
    global baseline_result, route_changed_by_ai
    predicted_mode      = mode_predictor.predict_mode(
        weather              = WEATHER_OPTIONS[weather_index],
        urgency              = URGENCY_OPTIONS[urgency_index],
        accessibility_needed = YES_NO_OPTIONS[accessibility_index],
        prefers_indoor       = YES_NO_OPTIONS[indoor_index],
        avoid_shortcuts      = YES_NO_OPTIONS[shortcut_index],
    )
    ai_recommended_mode = predicted_mode
    mode_index          = MODES.index(predicted_mode)
    parts = []
    if YES_NO_OPTIONS[accessibility_index] == "yes": parts.append("accessibility required")
    if YES_NO_OPTIONS[indoor_index]        == "yes": parts.append("indoor preferred")
    if YES_NO_OPTIONS[shortcut_index]      == "yes": parts.append("shortcuts avoided")
    if WEATHER_OPTIONS[weather_index]      == "rainy": parts.append("rainy weather")
    elif WEATHER_OPTIONS[weather_index]    == "hot":   parts.append("hot weather")
    if URGENCY_OPTIONS[urgency_index]      == "high":  parts.append("high urgency")
    ai_reason_text = ", ".join(parts) if parts else "general preference"
    if not start_node or not goal_node:
        baseline_result = None; result = None; route_changed_by_ai = False
        update_button_labels(); return
    baseline_result     = a_star(graph, start_node, goal_node, mode="shortest")
    result              = a_star(graph, start_node, goal_node, mode=predicted_mode)
    route_changed_by_ai = baseline_result["path"] != result["path"]
    update_button_labels()

def pick_random_scenario():
    global start_node, goal_node, active_obstacles
    difficulty  = DIFFICULTIES[difficulty_index]
    start_node, goal_node = random.choice(SCENARIO_POOLS[difficulty])
    active_obstacles = apply_difficulty_obstacles(difficulty, start_node, goal_node)
    run_selected_algorithm()

# ── Buttons ────────────────────────────────────────────────────────────────────
class Button:
    def __init__(self, slot, label, accent_color=None):
        self.slot         = slot
        self.label        = label
        self.accent_color = accent_color
        self.rect         = pygame.Rect(0, 0, 0, BH)
        self._update_rect()

    def _update_rect(self):
        _, _, _, _, _, bx, bw = get_layout()
        self.rect.x = bx
        self.rect.y = 56 + GAP * self.slot
        self.rect.w = bw

    def draw(self, hovered=False):
        self._update_rect()
        fill = BUTTON_HOVER if hovered else BUTTON_COLOR
        pygame.draw.rect(screen, fill,         self.rect, border_radius=8)
        pygame.draw.rect(screen, BUTTON_BORDER, self.rect, width=2, border_radius=8)
        if self.accent_color:
            ar = pygame.Rect(self.rect.x, self.rect.y+4, 5, self.rect.height-8)
            pygame.draw.rect(screen, self.accent_color, ar, border_radius=3)
        surf = font.render(self.label, True, TEXT_COLOR)
        screen.blit(surf, surf.get_rect(center=self.rect.center))

    def contains(self, pos):
        self._update_rect()
        return self.rect.collidepoint(pos)

algorithm_button       = Button(0,  "")
mode_button            = Button(1,  "")
difficulty_button      = Button(2,  "", accent_color=None)
weather_button         = Button(3,  "")
urgency_button         = Button(4,  "")
accessibility_button   = Button(5,  "")
indoor_button          = Button(6,  "")
shortcut_button        = Button(7,  "")
ai_button              = Button(8,  "AI Recommend Mode")
random_button          = Button(9,  "🎲  Random Scenario")
clear_blocks_button    = Button(10, "Clear obstructions")
reset_selection_button = Button(11, "Reset start / goal")

def update_button_labels():
    algorithm_button.label  = f"Algorithm: {ALGORITHMS[algorithm_index]}"
    mode_button.label       = (f"Mode: {MODES[mode_index]} (AI)"
                                if ai_recommended_mode and MODES[mode_index]==ai_recommended_mode
                                else f"Mode: {MODES[mode_index]}")
    diff = DIFFICULTIES[difficulty_index].capitalize()
    difficulty_button.label       = f"Difficulty: {diff}"
    difficulty_button.accent_color = DIFFICULTY_COLORS[DIFFICULTIES[difficulty_index]]
    weather_button.label           = f"Weather: {WEATHER_OPTIONS[weather_index]}"
    urgency_button.label           = f"Urgency: {URGENCY_OPTIONS[urgency_index]}"
    accessibility_button.label     = f"Accessible: {YES_NO_OPTIONS[accessibility_index]}"
    indoor_button.label            = f"Indoor: {YES_NO_OPTIONS[indoor_index]}"
    shortcut_button.label          = f"No Shortcuts: {YES_NO_OPTIONS[shortcut_index]}"

# ── Drawing helpers ────────────────────────────────────────────────────────────
def wrap_text(text, use_font, max_width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = w if not cur else cur+" "+w
        if use_font.size(test)[0] <= max_width:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def get_path_edges(path):
    if not path or len(path)<2: return set()
    return {tuple(sorted((path[i],path[i+1]))) for i in range(len(path)-1)}

def draw_edges(path_edges):
    np = node_positions
    for fn, tn in get_unique_edges(graph):
        ax, ay = np[fn]; bx, by = np[tn]
        key    = tuple(sorted((fn,tn)))
        closed = is_edge_closed(graph, fn, tn)
        if key in path_edges and not closed: color, w = PATH_COLOR, PATH_WIDTH
        elif closed:                          color, w = CLOSED_EDGE_COLOR, EDGE_WIDTH
        else:                                 color, w = EDGE_COLOR, EDGE_WIDTH
        pygame.draw.line(screen, color, (ax,ay), (bx,by), w)
        if closed:
            pygame.draw.circle(screen, CLOSED_EDGE_COLOR, ((ax+bx)//2,(ay+by)//2), 6)

def draw_nodes():
    np = node_positions
    for nid, data in graph.nodes.items():
        x, y = np[nid]
        color = START_COLOR if nid==start_node else GOAL_COLOR if nid==goal_node else NODE_COLOR
        pygame.draw.circle(screen, color,       (x,y), NODE_RADIUS)
        pygame.draw.circle(screen, NODE_BORDER, (x,y), NODE_RADIUS, width=2)
        abbr = data["metadata"].get("abbr", nid[:3].upper())
        screen.blit(font_small.render(abbr, True, TEXT_COLOR), (x+12, y-10))

def draw_legend():
    W, H, *_ = get_layout()
    lx, ly = 24, H - 90
    for color, label in [(START_COLOR,"Start"),(GOAL_COLOR,"Goal"),
                         (PATH_COLOR,"Current path"),(CLOSED_EDGE_COLOR,"Closed edge")]:
        pygame.draw.circle(screen, color, (lx+8, ly+8), 7)
        screen.blit(font_small.render(label, True, TEXT_COLOR), (lx+24, ly))
        ly += 22

def draw_title():
    screen.blit(font_large.render("Campus Map", True, TITLE_COLOR), (24, 18))

def draw_panel():
    global info_scroll_y, info_content_height
    W, H, map_w, info_y, info_h, bx, bw = get_layout()

    # Panel background
    pygame.draw.rect(screen, PANEL_BG, pygame.Rect(map_w, 0, PANEL_WIDTH, H))
    pygame.draw.line(screen, PANEL_BORDER, (map_w, 0), (map_w, H), 2)
    screen.blit(font_large.render("Controls", True, TITLE_COLOR), (map_w+20, 16))

    # Buttons
    mp = pygame.mouse.get_pos()
    for btn in (algorithm_button, mode_button, difficulty_button,
                weather_button, urgency_button, accessibility_button,
                indoor_button, shortcut_button, ai_button,
                random_button, clear_blocks_button, reset_selection_button):
        btn.draw(btn.contains(mp))

    # ── Scrollable info box ────────────────────────────────────────────────────
    info_rect  = pygame.Rect(map_w+10, info_y, PANEL_WIDTH-20, info_h)
    pygame.draw.rect(screen, INFO_BG,      info_rect, border_radius=10)
    pygame.draw.rect(screen, BUTTON_BORDER, info_rect, width=1, border_radius=10)

    CONTENT_W  = PANEL_WIDTH - 36        # leave room for scrollbar
    CONTENT_H  = 1200                    # tall enough for all content
    surf       = pygame.Surface((CONTENT_W, CONTENT_H))
    surf.fill(INFO_BG)

    def stext(text, fnt, color, x, y):
        surf.blit(fnt.render(text, True, color), (x, y))

    def swrap(text, fnt, color, x, y, gap=2):
        for w in wrap_text(text, fnt, CONTENT_W - 16):
            surf.blit(fnt.render(w, True, color), (x, y))
            y += fnt.get_height() + gap
        return y

    y = 8
    LX = 10

    # Selection
    stext("Selection", font_medium, TITLE_COLOR, LX, y);  y += font_medium.get_height() + 4
    for label, value, color in [
        ("Start", start_node or "None", START_COLOR if start_node else TEXT_COLOR),
        ("Goal",  goal_node  or "None", GOAL_COLOR  if goal_node  else TEXT_COLOR),
    ]:
        y = swrap(f"{label}: {value}", font_small, color, LX, y) + 2

    # AI recommendation
    if ai_recommended_mode:
        y += 6
        stext("AI Recommendation", font_medium, TITLE_COLOR, LX, y); y += font_medium.get_height()+4
        stext(f"Mode: {ai_recommended_mode}", font_small, TEXT_COLOR, LX, y); y += font_small.get_height()+2
        y = swrap(f"Why: {ai_reason_text}", font_small, TEXT_COLOR, LX, y) + 2
        if baseline_result is not None and result is not None:
            c = (46,204,113) if route_changed_by_ai else TEXT_COLOR
            stext(f"Route changed: {'Yes' if route_changed_by_ai else 'No'}", font_small, c, LX, y)
            y += font_small.get_height() + 2

    # Obstacles
    if active_obstacles:
        y += 6
        stext("Obstacles", font_medium, TITLE_COLOR, LX, y); y += font_medium.get_height()+4
        for obs in active_obstacles[:3]:
            y = swrap("• "+obs, font_small, CLOSED_EDGE_COLOR, LX, y) + 2

    # Result
    y += 6
    stext("Result", font_medium, TITLE_COLOR, LX, y); y += font_medium.get_height()+4

    if result is None:
        stext("Pick a start and goal.", font_small, TEXT_COLOR, LX, y); y += font_small.get_height()
    else:
        dist    = result["distance"]
        explored = result["explored"]
        rt_ms   = result["runtime"]*1000
        path    = result["path"]
        if math.isinf(dist) or not path:
            stext("No path found.", font_small, CLOSED_EDGE_COLOR, LX, y); y += font_small.get_height()
        else:
            stext(f"Distance: {dist:.1f} m",    font_small, TEXT_COLOR, LX, y); y += font_small.get_height()+2
            stext(f"Nodes explored: {explored}", font_small, TEXT_COLOR, LX, y); y += font_small.get_height()+2
            stext(f"Runtime: {rt_ms:.3f} ms",   font_small, TEXT_COLOR, LX, y); y += font_small.get_height()+4
            stext("Path:", font_small, TITLE_COLOR, LX, y); y += font_small.get_height()+2
            y = swrap(" → ".join(path), font_small, TEXT_COLOR, LX, y, gap=1) + 2

    info_content_height = y + 8

    # Clamp scroll
    max_scroll      = max(0, info_content_height - info_h + 10)
    info_scroll_y   = max(0, min(info_scroll_y, max_scroll))

    # Blit content with scroll offset
    screen.set_clip(info_rect)
    screen.blit(surf, (map_w+12, info_y - info_scroll_y))
    screen.set_clip(None)

    # Scrollbar
    if max_scroll > 0:
        sb_track_h = info_h - 8
        sb_h       = max(24, int(info_h * info_h / info_content_height))
        sb_y       = info_y + 4 + int((info_h - sb_h - 8) * info_scroll_y / max_scroll)
        sb_x       = map_w + PANEL_WIDTH - 9
        pygame.draw.rect(screen, (210,215,220), pygame.Rect(sb_x, info_y+4, 5, sb_track_h), border_radius=2)
        pygame.draw.rect(screen, SCROLLBAR_COLOR, pygame.Rect(sb_x, sb_y, 5, sb_h), border_radius=2)

# ── Mouse helpers ──────────────────────────────────────────────────────────────
def get_node_under_mouse(pos):
    x, y = pos
    for nid, (nx, ny) in node_positions.items():
        if math.hypot(x-nx, y-ny) <= CLICK_NODE_RADIUS:
            return nid
    return None

def get_edge_under_mouse(pos):
    px, py = pos
    best_edge, best_dist = None, float("inf")
    for fn, tn in get_unique_edges(graph):
        ax, ay = node_positions[fn]; bx, by = node_positions[tn]
        d = distance_point_to_segment(px, py, ax, ay, bx, by)
        if d < best_dist:
            best_dist, best_edge = d, (fn, tn)
    return best_edge if best_dist <= EDGE_CLICK_THRESHOLD else None

def handle_node_click(nid):
    global start_node, goal_node
    if   start_node is None:        start_node = nid
    elif goal_node  is None and nid != start_node: goal_node = nid
    else:                           start_node = nid; goal_node = None
    run_selected_algorithm()

def handle_edge_click(edge):
    if not edge: return
    fn, tn = edge
    graph.set_edge_closed(fn, tn, not is_edge_closed(graph, fn, tn))
    run_selected_algorithm()

def reset_all():
    global start_node, goal_node, result, ai_recommended_mode, ai_reason_text
    global baseline_result, route_changed_by_ai, active_obstacles, info_scroll_y
    start_node = goal_node = result = ai_recommended_mode = baseline_result = None
    ai_reason_text = ""; route_changed_by_ai = False
    active_obstacles = []; info_scroll_y = 0
    graph.restore_snapshot()

def clear_obstructions():
    global active_obstacles, ai_reason_text, ai_recommended_mode, baseline_result
    global route_changed_by_ai, info_scroll_y
    graph.restore_snapshot()
    active_obstacles = []; ai_reason_text = ""; ai_recommended_mode = None
    baseline_result = None; route_changed_by_ai = False; info_scroll_y = 0
    run_selected_algorithm()

# ── Bootstrap ──────────────────────────────────────────────────────────────────
update_button_labels()
run_selected_algorithm()

# ── Main loop ──────────────────────────────────────────────────────────────────
running = True
while running:
    W, H, map_w, info_y, info_h, *_ = get_layout()
    screen.fill(BACKGROUND)
    draw_title()
    pe = get_path_edges(result["path"]) if result and result.get("path") else set()
    draw_edges(pe)
    draw_nodes()
    draw_legend()
    draw_panel()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.VIDEORESIZE:
            if not IS_FULLSCREEN:
                screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                node_positions.update(build_node_positions())

        elif event.type == pygame.MOUSEWHEEL:
            mx, my = pygame.mouse.get_pos()
            if mx > map_w and my > info_y:
                max_scroll     = max(0, info_content_height - info_h + 10)
                info_scroll_y  = max(0, min(info_scroll_y - event.y * 20, max_scroll))

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            if   algorithm_button.contains(pos):
                algorithm_index = (algorithm_index+1) % len(ALGORITHMS)
                update_button_labels(); run_selected_algorithm()
            elif mode_button.contains(pos):
                mode_index = (mode_index+1) % len(MODES)
                update_button_labels(); run_selected_algorithm()
            elif difficulty_button.contains(pos):
                difficulty_index = (difficulty_index+1) % len(DIFFICULTIES)
                update_button_labels()
            elif weather_button.contains(pos):
                weather_index = (weather_index+1) % len(WEATHER_OPTIONS)
                update_button_labels()
            elif urgency_button.contains(pos):
                urgency_index = (urgency_index+1) % len(URGENCY_OPTIONS)
                update_button_labels()
            elif accessibility_button.contains(pos):
                accessibility_index = (accessibility_index+1) % len(YES_NO_OPTIONS)
                update_button_labels()
            elif indoor_button.contains(pos):
                indoor_index = (indoor_index+1) % len(YES_NO_OPTIONS)
                update_button_labels()
            elif shortcut_button.contains(pos):
                shortcut_index = (shortcut_index+1) % len(YES_NO_OPTIONS)
                update_button_labels()
            elif ai_button.contains(pos):
                run_ai_recommendation()
            elif random_button.contains(pos):
                pick_random_scenario()
            elif clear_blocks_button.contains(pos):
                clear_obstructions()
            elif reset_selection_button.contains(pos):
                reset_all()
            elif pos[0] < map_w:
                cn = get_node_under_mouse(pos)
                if cn:  handle_node_click(cn)
                else:
                    ce = get_edge_under_mouse(pos)
                    if ce: handle_edge_click(ce)

        elif event.type == pygame.KEYDOWN:
            if   event.key == pygame.K_F11:
                IS_FULLSCREEN = not IS_FULLSCREEN
                screen = pygame.display.set_mode(
                    (0,0) if IS_FULLSCREEN else (min(1400,_info.current_w), min(820,_info.current_h-60)),
                    pygame.FULLSCREEN if IS_FULLSCREEN else pygame.RESIZABLE)
                node_positions.update(build_node_positions())
            elif event.key == pygame.K_SPACE:
                algorithm_index = (algorithm_index+1) % len(ALGORITHMS)
                update_button_labels(); run_selected_algorithm()
            elif event.key == pygame.K_TAB:
                mode_index = (mode_index+1) % len(MODES)
                update_button_labels(); run_selected_algorithm()
            elif event.key == pygame.K_d:
                difficulty_index = (difficulty_index+1) % len(DIFFICULTIES)
                update_button_labels()
            elif event.key == pygame.K_RETURN:
                pick_random_scenario()
            elif event.key == pygame.K_c:
                clear_obstructions()
            elif event.key == pygame.K_r:
                reset_all()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()