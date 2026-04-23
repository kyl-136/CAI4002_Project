# FIU Campus AI Pathfinder

## Team Members

- Alberto Guerra
- Kenneth Ye
- Carlos Montero
- Javier Rojo

## Project Overview

This project models the FIU Modesto A. Maidique Campus (MMC) as a weighted graph and finds optimal walking paths between buildings using two classic pathfinding algorithms:

- **Dijkstra's Algorithm**
- **A\* Search Algorithm**

The project includes an interactive visual interface built with Pygame where users can select start/goal buildings, toggle road closures, switch algorithms and traversal modes, and generate randomized scenarios by difficulty level.

## AI Extensiion

In addition to traditional pathfinding, the system includes a machine learning layer that predicts the most appropriate routing mode based on user context. This allows the system to move beyond simple shortest-path optimization and adapt routes based on real-world conditions such as weather, urgency, accessibility needs, and user preferences.

## File Structure

├── main.py # Entry point — launches the visualizer
├── visualizer.py # Interactive Pygame GUI
├── algorithm.py # Dijkstra and A\* implementations
├── graph.py # Graph data structure with snapshot/restore support
├── data_loader.py # Loads campus_map.json into a Graph object
│
├── ai_mode_predictor.py # AI model for predicting routing mode
├── train_mode_model.py # Model training and evaluation script
│
├── export_results.py # Exports CSV results for all test scenarios
├── run_tests.py # Runs algorithm + AI comparison tests
│
├── campus_map.json # FIU MMC map — nodes and edges
├── route_mode_dataset.csv # Training dataset for AI model
│
└── README.md # Project documentation

## How It Works

### Graph Representation

- **Nodes** — 18 FIU MMC buildings (Graham Center, Green Library, ECS, etc.)
- **Edges** — Pedestrian paths with walking distances in meters as edge weights
- **Coordinates** — X/Y positions in meters relative to Graham Center (origin 0, 0)
- All edges are bidirectional by default

### Algorithms

Both algorithms support four traversal modes:
| Mode | Behavior |
|---|---|
| `shortest` | Pure minimum distance |
| `accessible` | Skips non-accessible paths |
| `indoor_preferred` | Adds penalty to outdoor segments |
| `avoid_shortcuts` | Adds penalty to shortcut-type edges |

Each algorithm returns: shortest distance, full path, number of nodes explored, and runtime.

### AI Mode Selection

A Decision Tree classifier is used to predict the best routing mode based on user inputs:

Inputs:

Weather (sunny, rainy, hot)
Urgency (low, medium, high)
Accessibility needed (yes/no)
Prefers indoor (yes/no)
Avoid shortcuts (yes/no)

Output:

One of four routing modes:
shortest
accessible
indoor_preferred
avoid_shortcuts

The predicted mode is applied to the A\* algorithm, allowing routes to adapt to user needs instead of always optimizing for distance.

### Difficulty & Obstacles

When using the Random Scenario feature, obstacles are generated dynamically:

- **Easy** — No closures, fully open map
- **Average** — 1 random edge on the computed shortest path is closed, forcing a reroute
- **Challenging** — 2–3 edges on the path are closed; occasionally no alternative route exists

Obstacles are always placed on the path the algorithm would have taken, guaranteeing they affect the result every time.

## How to Run

### Requirements

- Python 3.8+
- pip install pandas scikit-learn pygame

### Setup

```bash
# Clone the repository
git clone https://github.com/kyl-136/CAI4002_Project

# Install dependencies
pip install pandas scikit-learn pygame

# Launch the visualizer
python main.py
```

## Using the Visualizer

| Action                   | How                                             |
| ------------------------ | ----------------------------------------------- |
| Set start node           | Left-click any building                         |
| Set goal node            | Left-click a second building                    |
| Replace start            | Left-click a third building                     |
| Toggle a road closure    | Left-click any edge (path)                      |
| Cycle algorithm          | Click **Algorithm** button or press `Space`     |
| Cycle mode               | Click **Mode** button or press `Tab`            |
| Cycle difficulty         | Click **Difficulty** button or press `D`        |
| Generate random scenario | Click **🎲 Random Scenario** or press `Enter`   |
| Clear added closures     | Click **Clear added obstructions** or press `C` |
| Use AI mode Predictor    | Click **AI Recommend Mode** button              |
| Reset selection          | Click **Reset start / goal** or press `R`       |

### Color Legend

- 🟢 **Green node** — Start
- 🟡 **Yellow node** — Goal
- 🔵 **Blue edge** — Current path
- 🔴 **Red edge** — Closed / blocked path

## Test Scenarios

The following predefined scenarios are used for evaluation (also available via `export_results.py`):

| Difficulty        | Start                     | Goal              |
| ----------------- | ------------------------- | ----------------- |
| Easy              | Graham Center             | SASC              |
| Average           | Graham Center             | Recreation Center |
| Challenging       | Main Entrance (SW 8th St) | FIU Stadium       |
| Closed Path Check | Green Library             | ECS Building      |

## Output Metrics

For every run the system reports:

- **Distance** — total walking distance in meters
- **Path** — ordered list of buildings from start to goal
- **Nodes explored** — how many nodes each algorithm visited
- **Runtime** — execution time in milliseconds

## GitHub

[https://github.com/kyl-136/CAI4002_Project](https://github.com/kyl-136/CAI4002_Project)
