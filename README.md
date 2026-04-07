# FIU Campus Shortest Path Finder

## Team Members
- Alberto Guerra
- Kenneth Ye
- Carlos Montero
- Javier Rojo

## Project Overview
This project models the FIU campus as a graph and finds the shortest path between buildings using:
- Dijkstra’s Algorithm
- A* Search Algorithm

## How It Works
- Nodes = buildings (Graham Center, Green Library, etc.)
- Edges = walkable paths
- Weights = walking distances
- The system can handle closed paths and reroute automatically

## How to Run
1. Clone the repository
2. Open it in VS Code
3. Run: pip install requirements.txt in terminal
4. Run: python main.py in terminal

## What It Shows
The program runs 3 test scenarios:
- Easy
- Average
- Challenging

For each scenario, it outputs:
- Shortest path
- Total distance
- Nodes explored
- Runtime

## Example
Green Library → ECS Building reroutes because the direct path is closed.