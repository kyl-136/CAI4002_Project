import csv
import sys
import os
from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json
from ai_mode_predictor import RouteModePredictor

BASE_DIR  = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
JSON_PATH = os.path.join(BASE_DIR, "campus_map.json")
CSV_PATH  = os.path.join(BASE_DIR, "route_mode_dataset.csv")

# ── Scenarios ──────────────────────────────────────────────────────────────────
SCENARIOS = [

    # ── Easy (5) — short paths, no closures ───────────────────────────────────
    {
        "difficulty": "Easy",
        "start": "Graham Center",
        "goal":  "SASC",
        "close": [],
    },
    {
        "difficulty": "Easy",
        "start": "Graham Center",
        "goal":  "Owa Ehan",
        "close": [],
    },
    {
        "difficulty": "Easy",
        "start": "MARC",
        "goal":  "Frost Art Museum",
        "close": [],
    },
    {
        "difficulty": "Easy",
        "start": "Green Library",
        "goal":  "Deuxieme Maison",
        "close": [],
    },
    {
        "difficulty": "Easy",
        "start": "WPAC",
        "goal":  "Frost Art Museum",
        "close": [],
    },

    # ── Average (6) — one closure each, forces a reroute ──────────────────────
    {
        "difficulty": "Average",
        "start": "Graham Center",
        "goal":  "Recreation Center",
        "close": [("Graham Center", "Primera Casa")],
    },
    {
        "difficulty": "Average",
        "start": "Panther Residence Hall",
        "goal":  "SASC",
        "close": [("MARC", "Panther Residence Hall")],
    },
    {
        "difficulty": "Average",
        "start": "Green Library",
        "goal":  "ECS Building",
        "close": [("Ryder Business Building", "ECS Building")],
    },
    {
        "difficulty": "Average",
        "start": "Ryder Business Building",
        "goal":  "MARC",
        "close": [("Deuxieme Maison", "Primera Casa")],
    },
    {
        "difficulty": "Average",
        "start": "Primera Casa",
        "goal":  "Wertheim Conservatory",
        "close": [("Graham Center", "Green Library")],
    },
    {
        "difficulty": "Average",
        "start": "SASC",
        "goal":  "ECS Building",
        "close": [("Graham Center", "Owa Ehan")],
    },

    # ── Challenging (7) — multiple closures, possible dead ends ───────────────
    {
        "difficulty": "Challenging",
        "start": "Main Entrance (SW 8th St)",
        "goal":  "FIU Stadium",
        "close": [
            ("Main Entrance (SW 8th St)", "Recreation Center"),
            ("Recreation Center", "FIU Stadium"),
        ],
    },
    {
        "difficulty": "Challenging",
        "start": "Green Library",
        "goal":  "Frost Art Museum",
        "close": [
            ("Green Library", "Deuxieme Maison"),
            ("MARC", "Frost Art Museum"),
        ],
    },
    {
        "difficulty": "Challenging",
        "start": "Wertheim Conservatory",
        "goal":  "WPAC",
        "close": [
            ("Wertheim Conservatory", "Owa Ehan"),
            ("ECS Building", "CARTA"),
        ],
    },
    {
        "difficulty": "Challenging",
        "start": "CARTA",
        "goal":  "WPAC",
        "close": [
            ("Main Entrance (SW 8th St)", "CARTA"),
            ("ECS Building", "CARTA"),
        ],
    },
    {
        "difficulty": "Challenging",
        "start": "Main Entrance (SW 8th St)",
        "goal":  "MARC",
        "close": [
            ("Main Entrance (SW 8th St)", "University Health Services"),
            ("Deuxieme Maison", "Primera Casa"),
        ],
    },
    {
        "difficulty": "Challenging",
        "start": "ECS Building",
        "goal":  "FIU Stadium",
        "close": [
            ("Ryder Business Building", "ECS Building"),
            ("Wertheim Conservatory", "ECS Building"),
        ],
    },
    {
        "difficulty": "Challenging",
        "start": "Ryder Business Building",
        "goal":  "WPAC",
        "close": [
            ("Deuxieme Maison", "Ryder Business Building"),
            ("Ryder Business Building", "University Health Services"),
            ("Panther Residence Hall", "WPAC"),
        ],
    },
]

MODES = ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]

# ── AI input combinations (7) ──────────────────────────────────────────────────
# (label, weather, urgency, accessibility_needed, prefers_indoor, avoid_shortcuts)
AI_CONDITIONS = [
    ("Cond 1: Fast routing",             "sunny", "high",   "no",  "no",  "no"),
    ("Cond 2: Accessibility + rain",     "rainy", "low",    "yes", "no",  "no"),
    ("Cond 3: Indoor heat",              "hot",   "medium", "no",  "yes", "no"),
    ("Cond 4: Avoid shortcuts",          "sunny", "low",    "no",  "no",  "yes"),
    ("Cond 5: Urgent rain accessibility","rainy", "high",   "yes", "yes", "no"),
    ("Cond 6: Heat indoor no shortcuts", "hot",   "high",   "no",  "yes", "yes"),
    ("Cond 7: Rain access shortcuts",    "rainy", "medium", "yes", "no",  "yes"),
]

# ── Helpers ────────────────────────────────────────────────────────────────────
def fresh_graph():
    return load_graph_from_json(JSON_PATH)


def apply_closures(g, edges_to_close):
    for a, b in edges_to_close:
        g.set_edge_closed(a, b, True)


def fmt_path(path):
    return " -> ".join(path) if path else "No path found"


def fmt_dist(d):
    return f"{d:.2f}" if d != float("inf") else "inf"


# ── Field definitions ──────────────────────────────────────────────────────────
original_fields = [
    "Section", "Difficulty", "Start", "Goal", "Closed Edges",
    "Mode", "Algorithm",
    "Distance (m)", "Nodes Explored", "Runtime (ms)", "Path"
]

ai_fields = [
    "Section", "Difficulty", "Start", "Goal", "Closed Edges",
    "Condition", "Weather", "Urgency", "Accessibility Needed",
    "Prefers Indoor", "Avoid Shortcuts", "Predicted Mode",
    "Baseline Distance (m)", "AI Distance (m)",
    "Baseline Nodes Explored", "AI Nodes Explored",
    "Baseline Runtime (ms)", "AI Runtime (ms)",
    "Route Changed", "Baseline Path", "AI Path"
]

all_fields = list(dict.fromkeys(original_fields + ai_fields))

writer = csv.DictWriter(sys.stdout, fieldnames=all_fields, extrasaction="ignore")
writer.writeheader()

predictor = RouteModePredictor(CSV_PATH)

# ── Section 1: Algorithm comparison (Dijkstra vs A*, all modes) ───────────────
for scenario in SCENARIOS:
    difficulty   = scenario["difficulty"]
    start        = scenario["start"]
    goal         = scenario["goal"]
    close        = scenario["close"]
    closed_label = "; ".join(f"{a} -> {b}" for a, b in close) if close else "None"

    for mode in MODES:
        g = fresh_graph()
        apply_closures(g, close)

        for algo_name, algo_fn in [("Dijkstra", dijkstra), ("A*", a_star)]:
            r = algo_fn(g, start, goal, mode=mode)
            writer.writerow({
                "Section":        "Algorithm Comparison",
                "Difficulty":     difficulty,
                "Start":          start,
                "Goal":           goal,
                "Closed Edges":   closed_label,
                "Mode":           mode,
                "Algorithm":      algo_name,
                "Distance (m)":   fmt_dist(r["distance"]),
                "Nodes Explored": r["explored"],
                "Runtime (ms)":   f"{r['runtime'] * 1000:.4f}",
                "Path":           fmt_path(r["path"]),
            })

# ── Section 2: AI comparison (baseline A* shortest vs AI-selected A*) ─────────
for scenario in SCENARIOS:
    difficulty   = scenario["difficulty"]
    start        = scenario["start"]
    goal         = scenario["goal"]
    close        = scenario["close"]
    closed_label = "; ".join(f"{a} -> {b}" for a, b in close) if close else "None"

    for cond_label, weather, urgency, accessibility, indoor, shortcuts in AI_CONDITIONS:
        predicted_mode = predictor.predict_mode(
            weather=weather,
            urgency=urgency,
            accessibility_needed=accessibility,
            prefers_indoor=indoor,
            avoid_shortcuts=shortcuts,
        )

        g_base = fresh_graph()
        apply_closures(g_base, close)
        baseline = a_star(g_base, start, goal, mode="shortest")

        g_ai = fresh_graph()
        apply_closures(g_ai, close)
        ai_result = a_star(g_ai, start, goal, mode=predicted_mode)

        route_changed = "Yes" if baseline["path"] != ai_result["path"] else "No"

        writer.writerow({
            "Section":                 "AI Comparison",
            "Difficulty":              difficulty,
            "Start":                   start,
            "Goal":                    goal,
            "Closed Edges":            closed_label,
            "Condition":               cond_label,
            "Weather":                 weather,
            "Urgency":                 urgency,
            "Accessibility Needed":    accessibility,
            "Prefers Indoor":          indoor,
            "Avoid Shortcuts":         shortcuts,
            "Predicted Mode":          predicted_mode,
            "Baseline Distance (m)":   fmt_dist(baseline["distance"]),
            "AI Distance (m)":         fmt_dist(ai_result["distance"]),
            "Baseline Nodes Explored": baseline["explored"],
            "AI Nodes Explored":       ai_result["explored"],
            "Baseline Runtime (ms)":   f"{baseline['runtime'] * 1000:.4f}",
            "AI Runtime (ms)":         f"{ai_result['runtime'] * 1000:.4f}",
            "Route Changed":           route_changed,
            "Baseline Path":           fmt_path(baseline["path"]),
            "AI Path":                 fmt_path(ai_result["path"]),
        })