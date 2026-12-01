import sys
from pathlib import Path
import unittest
import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from algorithms import bfs_steps, dijkstra_steps, bellman_ford_steps


def final_frame(generator):
    frames = list(generator)
    return frames[-1], frames


class AlgorithmTests(unittest.TestCase):
    def setUp(self):
        self.graph = nx.DiGraph()
        self.graph.add_weighted_edges_from([
            ("A", "B", 4), ("A", "C", 2), ("C", "B", 1),
            ("B", "D", 5), ("C", "D", 8), ("D", "E", 2)
        ])

    def test_bfs_minimum_hops(self):
        frame, _ = final_frame(bfs_steps(self.graph, "A", "D"))
        self.assertEqual(frame.path, ["A", "B", "D"])
        self.assertEqual(frame.distances["D"], 2)

    def test_dijkstra_minimum_weight(self):
        frame, _ = final_frame(dijkstra_steps(self.graph, "A", "D"))
        self.assertEqual(frame.path, ["A", "C", "B", "D"])
        self.assertEqual(frame.distances["D"], 8)

    def test_dijkstra_rejects_negative_edge(self):
        g = nx.DiGraph()
        g.add_weighted_edges_from([("A", "B", 2), ("B", "C", -1)])
        frame, _ = final_frame(dijkstra_steps(g, "A", "C"))
        self.assertEqual(frame.status, "error")

    def test_bellman_ford_negative_edge(self):
        g = nx.DiGraph()
        g.add_weighted_edges_from([("A", "B", 4), ("A", "C", 5), ("B", "C", -2), ("C", "D", 3)])
        frame, _ = final_frame(bellman_ford_steps(g, "A", "D"))
        self.assertEqual(frame.path, ["A", "B", "C", "D"])
        self.assertEqual(frame.distances["D"], 5)

    def test_bellman_ford_detects_reachable_negative_cycle(self):
        g = nx.DiGraph()
        g.add_weighted_edges_from([("A", "B", 1), ("B", "C", -2), ("C", "B", -2)])
        frame, _ = final_frame(bellman_ford_steps(g, "A", "C"))
        self.assertEqual(frame.status, "negative_cycle")

    def test_no_path(self):
        g = nx.DiGraph()
        g.add_nodes_from(["A", "B"])
        frame, _ = final_frame(dijkstra_steps(g, "A", "B"))
        self.assertEqual(frame.status, "no_path")

    def test_start_equals_target(self):
        frame, _ = final_frame(bfs_steps(self.graph, "A", "A"))
        self.assertEqual(frame.path, ["A"])
        self.assertEqual(frame.status, "success")


if __name__ == "__main__":
    unittest.main()
