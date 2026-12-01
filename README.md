# Graph Algorithm Visualizer

An interactive Python desktop application that visualizes **BFS, Dijkstra and Bellman-Ford** algorithms step by step.

## Features

- Manual selection of the algorithm.
- Step-by-step visualization of algorithm execution.
- Play/Pause, Previous and Next controls.
- Adjustable animation speed.
- Colour-coded nodes and edges.
- Live execution explanations and distance labels.
- Separate negative-weight graph for Bellman-Ford.

## Algorithms

| Algorithm    | Purpose                                      | Key Characteristics                                           |
| ------------ | -------------------------------------------- | ------------------------------------------------------------- |
| BFS          | Finds paths with the minimum number of edges | Ignores edge weights                                          |
| Dijkstra     | Finds the shortest weighted path             | Requires non-negative edge weights                            |
| Bellman-Ford | Finds the shortest weighted path             | Supports negative edges and detects reachable negative cycles |

The algorithm must be selected manually, allowing users to explore how different algorithms behave on the same graph.

## Requirements

- Python 3.10+
- NetworkX
- Matplotlib

## Installation and Setup

1. Clone the repository:

```bash
git clone <repository-url>
```

2. Navigate to the project folder:

```bash
cd Graph_Algorithm_Visualizer
```

3. Install dependencies:

```bash
py -m pip install -r requirements.txt
```

4. Run the application:

```bash
py visualizer.py
```

## How to Use

1. Select BFS, Dijkstra or Bellman-Ford.
2. Enter the start and goal nodes.
3. Click **Run** to generate the algorithm execution.
4. Use **Play/Pause**, **Previous** and **Next** to navigate through the steps.
5. Adjust the animation speed to explore the execution at your own pace.

## Project Structure

```text
Graph_Algorithm_Visualizer/
├── algorithms.py
├── graph_io.py
├── visualizer.py
├── sample_graph.txt
├── negative_demo_graph.txt
├── requirements.txt
├── README.md
├── .gitignore
├── screenshots/
└── tests/
    └── test_algorithms.py
```

## Running Tests

Run the unit tests using:

```bash
py -m unittest discover -s tests -v
```
