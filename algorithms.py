"""Step-by-step implementations of BFS, Dijkstra and Bellman-Ford."""
from dataclasses import dataclass, field
from math import inf
import heapq
from collections import deque


@dataclass
class Frame:
    title: str
    detail: str
    current_node: str | None = None
    current_edge: tuple | None = None
    visited: set = field(default_factory=set)
    distances: dict = field(default_factory=dict)
    parents: dict = field(default_factory=dict)
    improved_edges: set = field(default_factory=set)
    path: list = field(default_factory=list)
    status: str = "running"  # running, success, no_path, negative_cycle, error


def reconstruct_path(parents, start, target):
    if start == target:
        return [start]
    if target not in parents:
        return []
    path = []
    node = target
    while node is not None:
        path.append(node)
        if node == start:
            return list(reversed(path))
        node = parents.get(node)
    return []


def bfs_steps(graph, start, target):
    """BFS minimizes number of edges; edge weights do not affect exploration."""
    nodes = list(graph.nodes)
    if start not in graph or target not in graph:
        yield Frame("Invalid endpoint", "Start or destination is not in the graph.", status="error")
        return

    distances = {n: inf for n in nodes}
    parents = {}
    distances[start] = 0
    queue = deque([start])
    discovered = {start}
    visited = set()
    yield Frame("Initialize BFS", f"Set hop distance of {start} to 0 and add it to the queue.",
                current_node=start, visited=set(), distances=dict(distances), parents=dict(parents))

    while queue:
        node = queue.popleft()
        visited.add(node)
        yield Frame("Dequeue node", f"Remove {node} from the FIFO queue for processing.",
                    current_node=node, visited=set(visited), distances=dict(distances), parents=dict(parents))
        if node == target:
            break

        for neighbor in graph.neighbors(node):
            edge = (node, neighbor)
            if neighbor not in discovered:
                discovered.add(neighbor)
                parents[neighbor] = node
                distances[neighbor] = distances[node] + 1
                queue.append(neighbor)
                yield Frame("Discover neighbor",
                            f"{neighbor} is unvisited. Set its hop distance to {int(distances[neighbor])} and enqueue it.",
                            current_node=node, current_edge=edge, visited=set(visited),
                            distances=dict(distances), parents=dict(parents),
                            improved_edges={edge})
            else:
                yield Frame("Check neighbor",
                            f"{neighbor} was already discovered, so BFS does not update its parent.",
                            current_node=node, current_edge=edge, visited=set(visited),
                            distances=dict(distances), parents=dict(parents))

    path = reconstruct_path(parents, start, target)
    if start == target:
        path = [start]
    status = "success" if path else "no_path"
    detail = (f"Found a minimum-hop path with {len(path)-1} edge(s). Edge weights were ignored."
              if path else f"No path from {start} to {target} exists.")
    yield Frame("BFS complete", detail, current_node=target if path else None,
                visited=set(visited), distances=dict(distances), parents=dict(parents),
                path=path, status=status)


def dijkstra_steps(graph, start, target):
    """Dijkstra computes minimum total weight for graphs with non-negative weights."""
    nodes = list(graph.nodes)
    if start not in graph or target not in graph:
        yield Frame("Invalid endpoint", "Start or destination is not in the graph.", status="error")
        return
    if any(data["weight"] < 0 for _, _, data in graph.edges(data=True)):
        yield Frame("Dijkstra cannot run",
                    "This graph contains a negative edge. Dijkstra's correctness requires non-negative weights. "
                    "Choose Bellman-Ford or load a non-negative graph.", status="error")
        return

    distances = {n: inf for n in nodes}
    parents = {}
    distances[start] = 0
    heap = [(0, start)]
    visited = set()
    yield Frame("Initialize Dijkstra", f"Set distance of {start} to 0; all other distances are infinity.",
                current_node=start, distances=dict(distances), parents=dict(parents))

    while heap:
        distance, node = heapq.heappop(heap)
        if distance != distances[node] or node in visited:
            continue
        visited.add(node)
        yield Frame("Extract minimum",
                    f"Remove {node} from the min-heap. Its shortest distance is now finalized at {distance:g}.",
                    current_node=node, visited=set(visited), distances=dict(distances), parents=dict(parents))
        if node == target:
            break
        for neighbor, data in graph[node].items():
            weight = data["weight"]
            edge = (node, neighbor)
            candidate = distance + weight
            yield Frame("Relax edge",
                        f"Check {node} → {neighbor}: {distance:g} + {weight:g} = {candidate:g}.",
                        current_node=node, current_edge=edge, visited=set(visited),
                        distances=dict(distances), parents=dict(parents))
            if candidate < distances[neighbor]:
                old = distances[neighbor]
                distances[neighbor] = candidate
                parents[neighbor] = node
                heapq.heappush(heap, (candidate, neighbor))
                yield Frame("Distance improved",
                            f"Update distance of {neighbor}: {old:g} → {candidate:g}; push it into the min-heap.",
                            current_node=node, current_edge=edge, visited=set(visited),
                            distances=dict(distances), parents=dict(parents),
                            improved_edges={edge})

    path = reconstruct_path(parents, start, target)
    if start == target:
        path = [start]
    status = "success" if path else "no_path"
    detail = (f"Minimum total weight is {distances[target]:g}."
              if path else f"No path from {start} to {target} exists.")
    yield Frame("Dijkstra complete", detail, current_node=target if path else None,
                visited=set(visited), distances=dict(distances), parents=dict(parents),
                path=path, status=status)


def bellman_ford_steps(graph, start, target):
    """Bellman-Ford supports negative weights and detects reachable negative cycles."""
    nodes = list(graph.nodes)
    if start not in graph or target not in graph:
        yield Frame("Invalid endpoint", "Start or destination is not in the graph.", status="error")
        return

    distances = {n: inf for n in nodes}
    parents = {}
    distances[start] = 0
    edges = list(graph.edges(data=True))
    yield Frame("Initialize Bellman-Ford",
                f"Set distance of {start} to 0. The algorithm will relax every edge up to |V| - 1 times.",
                current_node=start, distances=dict(distances), parents=dict(parents))

    for iteration in range(max(0, len(nodes) - 1)):
        changed = False
        yield Frame(f"Pass {iteration + 1}",
                    f"Beginning relaxation pass {iteration + 1} of at most {len(nodes)-1}.",
                    distances=dict(distances), parents=dict(parents))
        for u, v, data in edges:
            weight = data["weight"]
            if distances[u] == inf:
                continue
            candidate = distances[u] + weight
            edge = (u, v)
            yield Frame("Relax edge",
                        f"Check {u} → {v}: {distances[u]:g} + ({weight:g}) = {candidate:g}.",
                        current_node=u, current_edge=edge, distances=dict(distances),
                        parents=dict(parents))
            if candidate < distances[v]:
                old = distances[v]
                distances[v] = candidate
                parents[v] = u
                changed = True
                yield Frame("Distance improved",
                            f"Update distance of {v}: {old:g} → {candidate:g}.",
                            current_node=u, current_edge=edge, distances=dict(distances),
                            parents=dict(parents), improved_edges={edge})
        if not changed:
            yield Frame("Early termination",
                        "No distance changed during this pass, so further passes are unnecessary.",
                        distances=dict(distances), parents=dict(parents))
            break

    for u, v, data in edges:
        if distances[u] != inf and distances[u] + data["weight"] < distances[v]:
            yield Frame("Negative cycle detected",
                        f"An additional relaxation of {u} → {v} is still possible. "
                        "A reachable negative-weight cycle exists, so no finite shortest path is defined.",
                        current_node=u, current_edge=(u, v), distances=dict(distances),
                        parents=dict(parents), status="negative_cycle")
            return

    path = reconstruct_path(parents, start, target)
    if start == target:
        path = [start]
    status = "success" if path else "no_path"
    detail = (f"Minimum total weight is {distances[target]:g}."
              if path else f"No path from {start} to {target} exists.")
    yield Frame("Bellman-Ford complete", detail, current_node=target if path else None,
                distances=dict(distances), parents=dict(parents), path=path, status=status)


ALGORITHMS = {
    "BFS": bfs_steps,
    "Dijkstra": dijkstra_steps,
    "Bellman-Ford": bellman_ford_steps,
}
