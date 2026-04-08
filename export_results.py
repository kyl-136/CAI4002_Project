import csv
import sys
from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json

graph = load_graph_from_json("campus_map.json")

# ── Scenarios ──────────────────────────────────────────────────────────────────
# Each entry: (difficulty_label, start, goal, edges_to_close)
# edges_to_close is a list of (from, to) pairs to block before running.
# Easy has none, average closes one key edge, challenging closes two.

SCENARIOS = [
    {
        "difficulty": "Easy",
        "start":  "Graham Center",
        "goal":   "SASC",
        "close":  [],
    },
    {
        "difficulty": "Easy",
        "start":  "Graham Center",
        "goal":   "Owa Ehan",
        "close":  [],
    },
    {
        "difficulty": "Average",
        "start":  "Graham Center",
        "goal":   "Recreation Center",
        "close":  [("Graham Center", "Primera Casa")],
    },
    {
        "difficulty": "Average",
        "start":  "Panther Residence Hall",
        "goal":   "SASC",
        "close":  [("MARC", "Panther Residence Hall")],
    },
    {
        "difficulty": "Challenging",
        "start":  "Main Entrance (SW 8th St)",
        "goal":   "FIU Stadium",
        "close":  [
            ("Main Entrance (SW 8th St)", "Recreation Center"),
            ("Recreation Center", "FIU Stadium"),
        ],
    },
    {
        "difficulty": "Challenging",
        "start":  "Green Library",
        "goal":   "Frost Art Museum",
        "close":  [
            ("Green Library", "Deuxieme Maison"),
            ("MARC", "Frost Art Museum"),
        ],
    },
]

MODES = ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]

# ── Helpers ────────────────────────────────────────────────────────────────────
def reset_graph():
    """Reload a fresh graph so closures from one scenario don't bleed into the next."""
    return load_graph_from_json("campus_map.json")


def apply_closures(g, edges_to_close):
    for a, b in edges_to_close:
        g.set_edge_closed(a, b, True)


def fmt_path(path):
    return " -> ".join(path) if path else "No path found"


# ── Run ────────────────────────────────────────────────────────────────────────
fieldnames = [
    "Difficulty", "Start", "Goal", "Closed Edges",
    "Mode", "Algorithm",
    "Distance (m)", "Nodes Explored", "Runtime (ms)", "Path"
]

writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
writer.writeheader()

for scenario in SCENARIOS:
    difficulty   = scenario["difficulty"]
    start        = scenario["start"]
    goal         = scenario["goal"]
    close        = scenario["close"]
    closed_label = "; ".join(f"{a} -> {b}" for a, b in close) if close else "None"

    for mode in MODES:
        # Fresh graph for every run so closures never stack
        g = reset_graph()
        apply_closures(g, close)

        for algo_name, algo_fn in [("Dijkstra", dijkstra), ("A*", a_star)]:
            r = algo_fn(g, start, goal, mode=mode)

            dist = f"{r['distance']:.2f}" if r["distance"] != float("inf") else "inf"
            writer.writerow({
                "Difficulty":     difficulty,
                "Start":          start,
                "Goal":           goal,
                "Closed Edges":   closed_label,
                "Mode":           mode,
                "Algorithm":      algo_name,
                "Distance (m)":   dist,
                "Nodes Explored": r["explored"],
                "Runtime (ms)":   f"{r['runtime'] * 1000:.4f}",
                "Path":           fmt_path(r["path"]),
            })