import os

from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json
from ai_mode_predictor import RouteModePredictor


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "campus_map.json")
DATASET_PATH = os.path.join(BASE_DIR, "route_mode_dataset.csv")

MODES = ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]


def fresh_graph():
    return load_graph_from_json(JSON_PATH)


def print_result(label, result):
    distance = result["distance"]
    path = " -> ".join(result["path"]) if result["path"] else "No path found"

    print(f"{label}")
    print(f"  Distance: {distance}")
    print(f"  Path: {path}")
    print(f"  Nodes explored: {result['explored']}")
    print(f"  Runtime: {result['runtime']:.6f}")
    print()


def compare_all_modes(start, goal):
    print("=" * 80)
    print(f"MODE COMPARISON: {start} -> {goal}")
    print("=" * 80)

    for mode in MODES:
        print(f"\n--- Mode: {mode} ---")

        g1 = fresh_graph()
        d = dijkstra(g1, start, goal, mode=mode)
        print_result("Dijkstra", d)

        g2 = fresh_graph()
        a = a_star(g2, start, goal, mode=mode)
        print_result("A*", a)


def run_ai_demo_case(start, goal, weather, urgency, accessibility_needed, prefers_indoor, avoid_shortcuts):
    predictor = RouteModePredictor(DATASET_PATH)

    predicted_mode = predictor.predict_mode(
        weather=weather,
        urgency=urgency,
        accessibility_needed=accessibility_needed,
        prefers_indoor=prefers_indoor,
        avoid_shortcuts=avoid_shortcuts,
    )

    g_base = fresh_graph()
    baseline = a_star(g_base, start, goal, mode="shortest")

    g_ai = fresh_graph()
    ai_result = a_star(g_ai, start, goal, mode=predicted_mode)

    route_changed = baseline["path"] != ai_result["path"]

    print("=" * 80)
    print("AI DEMO CASE")
    print("=" * 80)
    print(f"Start: {start}")
    print(f"Goal: {goal}")
    print(f"Weather: {weather}")
    print(f"Urgency: {urgency}")
    print(f"Accessibility needed: {accessibility_needed}")
    print(f"Prefers indoor: {prefers_indoor}")
    print(f"Avoid shortcuts: {avoid_shortcuts}")
    print(f"Predicted mode: {predicted_mode}")
    print()

    print_result("Baseline A* (shortest)", baseline)
    print_result(f"AI-selected A* ({predicted_mode})", ai_result)

    print(f"AI changed route: {'Yes' if route_changed else 'No'}")
    print()


def main():
    # 1. Compare all modes on some strong examples
    compare_all_modes("Primera Casa", "SASC")
    compare_all_modes("Graham Center", "Wertheim Conservatory")
    compare_all_modes("WPAC", "Primera Casa")
    compare_all_modes("Main Entrance (SW 8th St)", "FIU Stadium")

    # 2. AI-specific demo cases
    run_ai_demo_case(
        start="Primera Casa",
        goal="SASC",
        weather="rainy",
        urgency="low",
        accessibility_needed="yes",
        prefers_indoor="no",
        avoid_shortcuts="no",
    )

    run_ai_demo_case(
        start="Graham Center",
        goal="Wertheim Conservatory",
        weather="hot",
        urgency="medium",
        accessibility_needed="no",
        prefers_indoor="yes",
        avoid_shortcuts="no",
    )

    run_ai_demo_case(
        start="WPAC",
        goal="Primera Casa",
        weather="sunny",
        urgency="low",
        accessibility_needed="no",
        prefers_indoor="no",
        avoid_shortcuts="yes",
    )

    run_ai_demo_case(
        start="Main Entrance (SW 8th St)",
        goal="FIU Stadium",
        weather="rainy",
        urgency="low",
        accessibility_needed="yes",
        prefers_indoor="yes",
        avoid_shortcuts="no",
    )


if __name__ == "__main__":
    main()