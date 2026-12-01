"""Load editable graph files for the visualizer."""
import networkx as nx


def load_graph(path):
    directed = False
    vertices = []
    edges = []
    section = None

    with open(path, "r", encoding="utf-8") as file:
        for line_number, raw in enumerate(file, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            upper = line.upper()
            if upper.startswith("DIRECTED"):
                value = line.split(maxsplit=1)[1].strip().lower()
                if value not in {"true", "false"}:
                    raise ValueError(f"Line {line_number}: DIRECTED must be true or false.")
                directed = value == "true"
            elif upper == "VERTICES":
                section = "vertices"
            elif upper == "EDGES":
                section = "edges"
            elif section == "vertices":
                vertices.extend(line.split())
            elif section == "edges":
                parts = line.split()
                if len(parts) != 3:
                    raise ValueError(f"Line {line_number}: expected 'source target weight'.")
                try:
                    weight = float(parts[2])
                except ValueError:
                    raise ValueError(f"Line {line_number}: edge weight must be numeric.")
                edges.append((parts[0], parts[1], weight))
            else:
                raise ValueError(f"Line {line_number}: expected DIRECTED, VERTICES or EDGES section.")

    graph = nx.DiGraph() if directed else nx.Graph()
    graph.add_nodes_from(vertices)
    for u, v, weight in edges:
        if u == v:
            raise ValueError("Self-loops are not supported in this starter version.")
        if not (float("-inf") < weight < float("inf")):
            raise ValueError("Edge weights must be finite.")
        graph.add_edge(u, v, weight=weight)
    if not graph.nodes:
        raise ValueError("The graph contains no vertices.")
    return graph
