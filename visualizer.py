"""Matplotlib desktop interface for the graph algorithm visualizer."""
from pathlib import Path
import argparse
import math
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, RadioButtons, TextBox, Slider
from algorithms import ALGORITHMS, Frame
from graph_io import load_graph


COLORS = {
    "default": "#D8DEE9",
    "visited": "#4DB6AC",
    "current": "#FFD166",
    "path": "#67D391",
    "edge": "#7B8794",
    "active_edge": "#F4A261",
    "improved_edge": "#E76F51",
}


class GraphVisualizer:
    def __init__(self, graph, negative_graph=None):
        self.standard_graph = graph
        self.negative_graph = negative_graph if negative_graph is not None else graph
        self.graph = graph
        self.start = "A"
        self.target = "F" if "F" in graph else list(graph.nodes)[-1]
        self.algorithm = "Dijkstra"
        self.frames = []
        self.frame_index = 0
        self.timer = None
        self.playing = False
        self.current_frame = None
        self.path_edges = set()
        self.pos = nx.spring_layout(graph, seed=17, k=1.15, iterations=100)

        self.fig = plt.figure(figsize=(14, 8), facecolor="#101820")
        self.fig.canvas.manager.set_window_title("Graph Algorithm Visualizer")
        self.ax_graph = self.fig.add_axes([0.035, 0.13, 0.65, 0.80], facecolor="#17232E")
        self.ax_info = self.fig.add_axes([0.72, 0.42, 0.25, 0.50], facecolor="#17232E")
        self.ax_info.axis("off")
        self.ax_algo = self.fig.add_axes([0.73, 0.20, 0.22, 0.18], facecolor="#17232E")
        self.ax_start = self.fig.add_axes([0.74, 0.11, 0.085, 0.045])
        self.ax_target = self.fig.add_axes([0.86, 0.11, 0.085, 0.045])
        self.ax_run = self.fig.add_axes([0.73, 0.035, 0.09, 0.05])
        self.ax_prev = self.fig.add_axes([0.83, 0.035, 0.045, 0.05])
        self.ax_play = self.fig.add_axes([0.88, 0.035, 0.045, 0.05])
        self.ax_next = self.fig.add_axes([0.93, 0.035, 0.045, 0.05])
        self.ax_speed = self.fig.add_axes([0.12, 0.045, 0.42, 0.025])

        self.algo_radio = RadioButtons(self.ax_algo, ("BFS", "Dijkstra", "Bellman-Ford"), active=1,
                                       activecolor="#67D391")
        self.algo_radio.on_clicked(self.select_algorithm)
        self.start_box = TextBox(self.ax_start, "Start ", initial=self.start, color="#263746", hovercolor="#31485A")
        self.target_box = TextBox(self.ax_target, "Goal ", initial=self.target, color="#263746", hovercolor="#31485A")
        self.start_box.on_submit(self.endpoint_changed)
        self.target_box.on_submit(self.endpoint_changed)
        self.run_button = Button(self.ax_run, "Run", color="#67D391", hovercolor="#8BE0AD")
        self.prev_button = Button(self.ax_prev, "◀", color="#263746", hovercolor="#3B5367")
        self.play_button = Button(self.ax_play, "Play", color="#263746", hovercolor="#3B5367")
        self.next_button = Button(self.ax_next, "▶", color="#263746", hovercolor="#3B5367")
        self.run_button.on_clicked(self.run_algorithm)
        self.prev_button.on_clicked(self.previous_step)
        self.play_button.on_clicked(self.toggle_play)
        self.next_button.on_clicked(self.next_step)
        self.speed_slider = Slider(self.ax_speed, "Animation speed", 100, 1200, valinit=550,
                                   valstep=50, color="#67D391")
        self.speed_slider.on_changed(self.change_speed)

        self.timer = self.fig.canvas.new_timer(interval=550)
        self.timer.add_callback(self._timer_tick)
        self._style_widgets()
        self._draw_initial()
        self.run_algorithm(None)
        self.fig.suptitle("GRAPH ALGORITHM VISUALIZER", color="#F2F5F7",
                          fontsize=18, fontweight="bold", x=0.36, y=0.97)
        self.fig.text(0.36, 0.925, "Explore how BFS, Dijkstra and Bellman-Ford traverse a weighted graph",
                      color="#AAB7C4", ha="center", fontsize=9)
        self.fig.text(0.035, 0.075, "Green = final path   •   Teal = visited   •   Yellow = current   •   Orange = edge being checked",
                      color="#B7C4CE", fontsize=8)
        self.fig.text(0.73, 0.155, "Choose algorithm", color="#F2F5F7", fontsize=9, weight="bold")
        self.fig.text(0.73, 0.095, "Endpoints", color="#F2F5F7", fontsize=8)
        self.fig.text(0.035, 0.025, "Edit graph data in sample_graph.txt and relaunch with --file <path>.",
                      color="#8495A5", fontsize=8)
        self.fig.canvas.draw_idle()

    def _style_widgets(self):
        for ax in [self.ax_start, self.ax_target]:
            ax.set_facecolor("#263746")
            for spine in ax.spines.values():
                spine.set_edgecolor("#536575")
        for text in [self.start_box.text_disp, self.target_box.text_disp]:
            text.set_color("#FFFFFF")
        self.algo_radio.labels[0].set_color("#E8EEF2")
        self.algo_radio.labels[1].set_color("#E8EEF2")
        self.algo_radio.labels[2].set_color("#E8EEF2")

    def _draw_initial(self):
        self.ax_graph.clear()
        self.ax_graph.set_facecolor("#17232E")
        self.ax_graph.set_title("GRAPH CANVAS", color="#DCE5EB", fontsize=10, pad=12, loc="left")
        nx.draw_networkx_edges(self.graph, self.pos, ax=self.ax_graph, edge_color=COLORS["edge"],
                               width=1.8, arrows=self.graph.is_directed(),
                               arrowsize=17, connectionstyle="arc3,rad=0.04")
        nx.draw_networkx_nodes(self.graph, self.pos, ax=self.ax_graph, node_color=COLORS["default"],
                               edgecolors="#FFFFFF", linewidths=1.5, node_size=1050)
        nx.draw_networkx_labels(self.graph, self.pos, ax=self.ax_graph, font_size=11,
                                font_weight="bold", font_color="#14212B")
        edge_labels = {(u, v): f"{d['weight']:g}" for u, v, d in self.graph.edges(data=True)}
        nx.draw_networkx_edge_labels(self.graph, self.pos, edge_labels=edge_labels, ax=self.ax_graph,
                                     font_size=8, font_color="#F2F5F7",
                                     bbox=dict(alpha=0.75, color="#17232E", pad=1))
        self.ax_graph.axis("off")
        self.fig.canvas.draw_idle()

    
    def select_algorithm(self, label):
        self.algorithm = label
        self.stop_playback()

        # Select the appropriate graph preset
        if label == "Bellman-Ford":
            self.graph = self.negative_graph
            graph_message = "Directed graph with negative edge weights loaded."
        else:
            self.graph = self.standard_graph
            graph_message = "Standard non-negative graph loaded."

        # Ensure the endpoints exist in the selected graph
        if self.start not in self.graph:
            self.start = list(self.graph.nodes)[0]

        if self.target not in self.graph:
            self.target = list(self.graph.nodes)[-1]

        # Update endpoint input boxes
        self.start_box.set_val(self.start)
        self.target_box.set_val(self.target)

        # Recalculate graph layout
        if label == "Bellman-Ford":
            # Fixed zigzag layout for clearer connections
            self.pos = {
                "A": (0, 0),
                "B": (1.5, 1.5),
                "C": (3, 0),
                "D": (4.5, 1.5),
                "E": (6, 0),
                "F": (7.5, 1.5)
            }
        else:
            # Original layout for BFS and Dijkstra
            self.pos = nx.spring_layout(
                self.graph,
                seed=17,
                k=1.15,
                iterations=100
            )

        # Show the new graph immediately
        self._draw_initial()

        self.frames = []
        self.frame_index = 0

        self._show_message(
            f"{label} selected. {graph_message} Press Run to start."
        )


    def endpoint_changed(self, _):
        self.start = self.start_box.text.strip()
        self.target = self.target_box.text.strip()
        self.stop_playback()
        self._show_message("Endpoints updated. Press Run to execute the selected algorithm.")

    def _show_message(self, message):
        self.ax_info.clear()
        self.ax_info.axis("off")
        self.ax_info.text(0, 1, "ALGORITHM STATUS", color="#67D391", fontsize=10,
                          fontweight="bold", va="top")
        self.ax_info.text(0, 0.84, message, color="#F2F5F7", fontsize=10,
                          va="top", wrap=True)
        self.fig.canvas.draw_idle()

    def run_algorithm(self, _):
        self.stop_playback()
        if self.start not in self.graph or self.target not in self.graph:
            self._show_message("Invalid start or goal. Enter node labels that exist in the graph.")
            return
        generator = ALGORITHMS[self.algorithm](self.graph, self.start, self.target)
        self.frames = list(generator)
        self.frame_index = 0
        if not self.frames:
            self._show_message("No algorithm states were generated.")
            return
        self.render_frame()

    def render_frame(self):
        frame = self.frames[self.frame_index]
        self.current_frame = frame
        self.ax_graph.clear()
        self.ax_graph.set_facecolor("#17232E")
        self.ax_graph.set_title(f"GRAPH CANVAS   |   STEP {self.frame_index + 1}/{len(self.frames)}",
                                color="#DCE5EB", fontsize=10, pad=12, loc="left")

        path_nodes = set(frame.path)
        node_colors = []
        for node in self.graph.nodes:
            if node in path_nodes:
                node_colors.append(COLORS["path"])
            elif node == frame.current_node:
                node_colors.append(COLORS["current"])
            elif node in frame.visited:
                node_colors.append(COLORS["visited"])
            else:
                node_colors.append(COLORS["default"])

        path_edges = set()
        if len(frame.path) > 1:
            path_edges = set(zip(frame.path[:-1], frame.path[1:]))
        edge_colors, edge_widths = [], []
        for u, v in self.graph.edges:
            if (u, v) in path_edges or (not self.graph.is_directed() and (v, u) in path_edges):
                edge_colors.append(COLORS["path"]); edge_widths.append(4.0)
            elif frame.current_edge == (u, v) or (not self.graph.is_directed() and frame.current_edge == (v, u)):
                edge_colors.append(COLORS["active_edge"]); edge_widths.append(3.2)
            elif (u, v) in frame.improved_edges or (not self.graph.is_directed() and (v, u) in frame.improved_edges):
                edge_colors.append(COLORS["improved_edge"]); edge_widths.append(3.0)
            else:
                edge_colors.append(COLORS["edge"]); edge_widths.append(1.8)

        nx.draw_networkx_edges(self.graph, self.pos, ax=self.ax_graph, edge_color=edge_colors,
                               width=edge_widths, arrows=self.graph.is_directed(),
                               arrowsize=17, connectionstyle="arc3,rad=0.04")
        nx.draw_networkx_nodes(self.graph, self.pos, ax=self.ax_graph, node_color=node_colors,
                               edgecolors="#FFFFFF", linewidths=1.5, node_size=1050)
        nx.draw_networkx_labels(self.graph, self.pos, ax=self.ax_graph, font_size=11,
                                font_weight="bold", font_color="#14212B")
        edge_labels = {(u, v): f"{d['weight']:g}" for u, v, d in self.graph.edges(data=True)}
        nx.draw_networkx_edge_labels(self.graph, self.pos, edge_labels=edge_labels, ax=self.ax_graph,
                                     font_size=8, font_color="#F2F5F7",
                                     bbox=dict(alpha=0.75, color="#17232E", pad=1))
        self.ax_graph.axis("off")
        self._render_info(frame)
        self.fig.canvas.draw_idle()

    def _render_info(self, frame):
        self.ax_info.clear()
        self.ax_info.axis("off")

        # Header
        self.ax_info.text(
            0, 1,
            f"{self.algorithm.upper()} / EXECUTION",
            color="#67D391",
            fontsize=10,
            fontweight="bold",
            va="top"
        )

        self.ax_info.text(
            0, 0.89,
            frame.title,
            color="#F2F5F7",
            fontsize=12,
            fontweight="bold",
            va="top"
        )

        self.ax_info.text(
            0, 0.77,
            frame.detail,
            color="#C6D0D8",
            fontsize=8,
            va="top",
            wrap=True
        )

        # Distance section
        self.ax_info.text(
            0, 0.59,
            "NODE DISTANCES",
            color="#67D391",
            fontsize=9,
            fontweight="bold",
            va="top"
        )

        nodes = list(self.graph.nodes)
        columns = 2 if len(nodes) > 5 else 1
        rows = (len(nodes) + columns - 1) // columns

        for index, node in enumerate(nodes):
            col = index // rows
            row = index % rows

            x = 0.02 + col * 0.49
            y = 0.49 - row * 0.055

            value = frame.distances.get(node, math.inf)
            shown = "∞" if value == math.inf else f"{value:g}"

            self.ax_info.text(
                x, y,
                f"{node}: {shown}",
                color="#E4EBF0",
                fontsize=9,
                va="top"
            )

        # Final path and actual path weight
        if frame.path:
            path_text = " → ".join(frame.path)

            path_weight = sum(
                self.graph[u][v]["weight"]
                for u, v in zip(frame.path[:-1], frame.path[1:])
            )

            self.ax_info.text(
                0, 0.235,
                "FINAL PATH",
                color="#67D391",
                fontsize=9,
                fontweight="bold",
                va="top"
            )

            self.ax_info.text(
                0, 0.18,
                path_text,
                color="#F2F5F7",
                fontsize=9,
                va="top",
                wrap=True
            )

            self.ax_info.text(
                0, 0.105,
                f"Total path weight: {path_weight:g}",
                color="#67D391",
                fontsize=9,
                fontweight="bold",
                va="top"
            )

            if self.algorithm == "BFS":
                self.ax_info.text(
                    0, 0.005,
                    "BFS minimizes hops, not weight.",
                    color="#F4C77A",
                    fontsize=8,
                    va="bottom"
                )

        # Final status
        if frame.status == "success":
            status = "PATH FOUND"
            color = "#67D391"
        elif frame.status == "negative_cycle":
            status = "NEGATIVE CYCLE DETECTED"
            color = "#FF8A80"
        elif frame.status == "no_path":
            status = "NO PATH FOUND"
            color = "#FF8A80"
        elif frame.status == "error":
            status = "ALGORITHM CANNOT RUN"
            color = "#FF8A80"
        else:
            status = "IN PROGRESS"
            color = "#F4C77A"

        self.ax_info.text(
            0, 0.065,
            f"RESULT: {status}",
            color=color,
            fontsize=8,
            fontweight="bold",
            va="top"
        )

    def next_step(self, _):
        if self.frames and self.frame_index < len(self.frames) - 1:
            self.frame_index += 1
            self.render_frame()
        else:
            self.stop_playback()

    def previous_step(self, _):
        self.stop_playback()
        if self.frames and self.frame_index > 0:
            self.frame_index -= 1
            self.render_frame()

    
    def toggle_play(self, _):
        if not self.frames:
            self.run_algorithm(None)

        if not self.frames:
            return

        if self.playing:
            self.stop_playback()
            return

        if self.frame_index >= len(self.frames) - 1:
            self.frame_index = 0
            self.render_frame()

        self.playing = True
        self.play_button.label.set_text("Pause")
        self.timer.start()
        self.fig.canvas.draw_idle()


    def _timer_tick(self):
        if not self.playing:
            return True

        if self.frame_index >= len(self.frames) - 1:
            self.stop_playback()
            return True

        self.frame_index += 1
        self.render_frame()

        if self.frame_index >= len(self.frames) - 1:
            self.stop_playback()

        return True


    def stop_playback(self):
        self.playing = False
        if self.timer:
            self.timer.stop()
        if hasattr(self, "play_button"):
            self.play_button.label.set_text("Play")
            self.fig.canvas.draw_idle()

    def change_speed(self, value):
        if self.timer:
            self.timer.interval = int(value)

    def show(self):
        plt.show()


def main():
    parser = argparse.ArgumentParser(
        description="Interactive BFS, Dijkstra and Bellman-Ford visualizer."
    )

    parser.add_argument(
        "--file",
        default=str(Path(__file__).with_name("sample_graph.txt")),
        help="Graph data file to load."
    )

    args = parser.parse_args()

    # Load the standard graph
    graph = load_graph(args.file)

    # Load the negative-weight graph for Bellman-Ford
    negative_graph_path = Path(__file__).with_name(
        "negative_demo_graph.txt"
    )

    negative_graph = load_graph(negative_graph_path)

    # Launch the visualizer
    GraphVisualizer(
        graph,
        negative_graph
    ).show()


if __name__ == "__main__":
    main()

