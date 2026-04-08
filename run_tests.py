import random
from algorithm import dijkstra, a_star
from data_loader import load_graph_from_json

graph = load_graph_from_json("campus_map.json")
locations = list(graph.nodes.keys())
num_tests = 10

# Define the difficulty levels for the scenarios
easy_scenarios = [
    ("Graham Center", "SASC"),
    ("Green Library", "ECS Building"),
]

average_scenarios = [
    ("Graham Center", "Recreation Center"),
    ("Panther Residence Hall", "SASC"),
]

challenging_scenarios = [
    ("Main Entrance (SW 8th St)", "FIU Stadium"),
    ("Green Library", "Frost Art Museum")
]

# Add edge blocking or cost adjustment for each difficulty level
def apply_challenges(scenarios, difficulty):
    obstacles = []  # Track obstacles encountered
    for start, goal in scenarios:
        if difficulty == "average":
            # Example of increasing cost or blocking road in average case
            graph.set_edge_cost("Graham Center", "SASC", 150)  # Increase cost between two nodes
            graph.set_edge_closed("Green Library", "ECS Building", True)  # Block a path
            obstacles.append(f"Obstacle: Blocked path: Green Library -> ECS Building")

        elif difficulty == "challenging":
            # Example of blocking more roads or setting higher costs in challenging case
            graph.set_edge_closed("Panther Residence Hall", "SASC", True)
            graph.set_edge_cost("Main Entrance (SW 8th St)", "FIU Stadium", 500)  # High cost for route
            graph.set_edge_closed("Green Library", "Frost Art Museum", True)
            obstacles.append(f"Obstacles: Blocked paths: Panther Residence Hall -> SASC, Green Library -> Frost Art Museum")

    return obstacles

# Run tests with difficulty levels and random scenarios
def run_random_tests():
    print("\n===== RANDOMIZED TESTING =====\n")
    
    print("Running random tests...\n")
    
    easy_obstacles = apply_challenges(easy_scenarios, "easy")
    average_obstacles = apply_challenges(average_scenarios, "average")
    challenging_obstacles = apply_challenges(challenging_scenarios, "challenging")

    # Easy case random tests
    print("\n==== EASY CASES ====")
    for _ in range(num_tests):
        start = random.choice(locations)
        goal = random.choice(locations)

        while start == goal:
            goal = random.choice(locations)

        d = dijkstra(graph, start, goal)
        a = a_star(graph, start, goal)

        print(f"\nRandom Test: {start} -> {goal}")
        print(f"  Dijkstra: Distance: {d['distance']}, Path: {' -> '.join(d['path'])}, Nodes Explored: {d['explored']}, Runtime: {d['runtime']}")
        print(f"  A*: Distance: {a['distance']}, Path: {' -> '.join(a['path'])}, Nodes Explored: {a['explored']}, Runtime: {a['runtime']}")
        if easy_obstacles:
            print(f"  Obstacles encountered: {easy_obstacles}")

    # Average case random tests
    print("\n==== AVERAGE CASES ====")
    for _ in range(num_tests):
        start = random.choice(locations)
        goal = random.choice(locations)

        while start == goal:
            goal = random.choice(locations)

        d = dijkstra(graph, start, goal)
        a = a_star(graph, start, goal)

        print(f"\nRandom Test: {start} -> {goal}")
        print(f"  Dijkstra: Distance: {d['distance']}, Path: {' -> '.join(d['path'])}, Nodes Explored: {d['explored']}, Runtime: {d['runtime']}")
        print(f"  A*: Distance: {a['distance']}, Path: {' -> '.join(a['path'])}, Nodes Explored: {a['explored']}, Runtime: {a['runtime']}")
        if average_obstacles:
            print(f"  Obstacles encountered: {average_obstacles}")

    # Challenging case random tests
    print("\n==== CHALLENGING CASES ====")
    for _ in range(num_tests):
        start = random.choice(locations)
        goal = random.choice(locations)

        while start == goal:
            goal = random.choice(locations)

        d = dijkstra(graph, start, goal)
        a = a_star(graph, start, goal)

        print(f"\nRandom Test: {start} -> {goal}")
        print(f"  Dijkstra: Distance: {d['distance']}, Path: {' -> '.join(d['path'])}, Nodes Explored: {d['explored']}, Runtime: {d['runtime']}")
        print(f"  A*: Distance: {a['distance']}, Path: {' -> '.join(a['path'])}, Nodes Explored: {a['explored']}, Runtime: {a['runtime']}")
        if challenging_obstacles:
            print(f"  Obstacles encountered: {challenging_obstacles}")

# Run tests with difficulty levels and random scenarios
def run_tests(difficulty):
    print(f"\nRunning tests for difficulty: {difficulty}")

    # Generate random test cases with obstacles based on difficulty
    random_scenarios = generate_random_tests(num_tests, difficulty)

    # Apply challenges (obstacles) for each scenario
    easy_obstacles = apply_challenges(easy_scenarios, "easy")
    average_obstacles = apply_challenges(average_scenarios, "average")
    challenging_obstacles = apply_challenges(challenging_scenarios, "challenging")

    # Random tests for easy cases
    print("\n==== RANDOM EASY CASES ====")
    for (start, goal), obstacles in random_scenarios:
        print(f"\nRandom Test: {start} -> {goal}")
        
        # Run Dijkstra and A* for each mode
        for mode in ["shortest", "accessible", "indoor_preferred", "avoid_shortcuts"]:
            print(f"\n--- Mode: {mode} ---")
            d = dijkstra(graph, start, goal, mode=mode)
            a = a_star(graph, start, goal, mode=mode)

            print("\nDijkstra:")
            print("Distance:", d["distance"])
            print("Path:", " -> ".join(d["path"]) if d["path"] else "No path found")
            print("Nodes explored:", d["explored"])
            print("Runtime:", d["runtime"])

            print("\nA*:")  # Same for A* as Dijkstra
            print("Distance:", a["distance"])
            print("Path:", " -> ".join(a["path"]) if a["path"] else "No path found")
            print("Nodes explored:", a["explored"])
            print("Runtime:", a["runtime"])

            if obstacles:
                print(f"Obstacles encountered: {', '.join(obstacles)}")

        # Visualize the final result with obstacles
        visualize_graph(start, goal, d["path"], obstacles, difficulty)  # Visualize for each random test

    # Proceed to run predefined tests for easy, average, and challenging cases
    print("\n==== PREDEFINED TESTING ====")
    # Easy cases
    print("==== EASY CASES ====")
    for start, goal in easy_scenarios:
        d = dijkstra(graph, start, goal)
        a = a_star(graph, start, goal)
        print(f"Easy: {start} -> {goal}, Dijkstra: Distance: {d['distance']}, Path: {' -> '.join(d['path'])}, Nodes Explored: {d['explored']}, Runtime: {d['runtime']}")
        print(f"  A*: Distance: {a['distance']}, Path: {' -> '.join(a['path'])}, Nodes Explored: {a['explored']}, Runtime: {a['runtime']}")

    # Average cases
    print("\n==== AVERAGE CASES ====")
    for start, goal in average_scenarios:
        d = dijkstra(graph, start, goal)
        a = a_star(graph, start, goal)
        print(f"Average: {start} -> {goal}, Dijkstra: Distance: {d['distance']}, Path: {' -> '.join(d['path'])}, Nodes Explored: {d['explored']}, Runtime: {d['runtime']}")
        print(f"  A*: Distance: {a['distance']}, Path: {' -> '.join(a['path'])}, Nodes Explored: {a['explored']}, Runtime: {a['runtime']}")

    # Challenging cases
    print("\n==== CHALLENGING CASES ====")
    for start, goal in challenging_scenarios:
        d = dijkstra(graph, start, goal)
        a = a_star(graph, start, goal)
        print(f"Challenging: {start} -> {goal}, Dijkstra: Distance: {d['distance']}, Path: {' -> '.join(d['path'])}, Nodes Explored: {d['explored']}, Runtime: {d['runtime']}")
        print(f"  A*: Distance: {a['distance']}, Path: {' -> '.join(a['path'])}, Nodes Explored: {a['explored']}, Runtime: {a['runtime']}")