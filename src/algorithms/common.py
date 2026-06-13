"""
common.py

Các hàm và class dùng chung cho nhiều phiên bản Dijkstra benchmark.

Mục tiêu:
    - Các thuật toán trả kết quả cùng một format.
    - Benchmark dễ gom số liệu.
    - Không phụ thuộc graph là dict hay class Graph của repo.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import time


@dataclass
class DijkstraMetrics:
    algorithm: str

    runtime_ms: float = 0.0

    visited_count: int = 0
    extract_min_count: int = 0

    relax_attempts: int = 0
    relax_success_count: int = 0

    push_count: int = 0
    pop_count: int = 0
    decrease_key_count: int = 0

    stale_skip_count: int = 0
    max_queue_size: int = 0

    notes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DijkstraBenchmarkResult:
    algorithm: str

    start_id: Any
    end_id: Optional[Any]

    dist: Dict[Any, float]
    prev: Dict[Any, Optional[Any]]

    path: List[Any]
    total_distance: float
    found: bool

    metrics: DijkstraMetrics


def now_ms():
    return time.perf_counter() * 1000


def get_vertices(graph):
    """
    Lấy danh sách đỉnh từ nhiều kiểu graph khác nhau.

    Hỗ trợ:
        - graph là dict: graph[u] = [(v, w), ...]
        - graph có get_vertices()
        - graph có vertices
    """
    if hasattr(graph, "get_vertices"):
        return list(graph.get_vertices())

    if hasattr(graph, "vertices"):
        return list(graph.vertices.keys())

    return list(graph.keys())


def get_neighbors(graph, node):
    """
    Lấy danh sách hàng xóm của node.

    Hỗ trợ:
        - graph.getNeighbors(node)
        - graph.get_neighbors(node)
        - graph[node]
    """
    if hasattr(graph, "getNeighbors"):
        return graph.getNeighbors(node)

    if hasattr(graph, "get_neighbors"):
        return graph.get_neighbors(node)

    return graph.get(node, [])


def init_dist_prev(graph, start_id):
    vertices = get_vertices(graph)

    dist = {}
    prev = {}

    for node in vertices:
        dist[node] = float("inf")
        prev[node] = None

    if start_id not in dist:
        raise ValueError(f"Start vertex '{start_id}' does not exist in graph.")

    dist[start_id] = 0
    return dist, prev


def build_path(prev, start_id, end_id):
    """
    Truy vết đường đi từ end_id về start_id qua prev.
    """
    if end_id is None:
        return []

    path = []
    current = end_id

    while current is not None:
        path.append(current)

        if current == start_id:
            break

        current = prev.get(current)

    path.reverse()

    if not path or path[0] != start_id:
        return []

    return path


def make_result(algorithm, graph, start_id, end_id, dist, prev, metrics):
    """
    Đóng gói kết quả benchmark.

    Nếu end_id = None:
        chỉ trả dist/prev, path rỗng.
    """
    if end_id is None:
        total_distance = float("inf")
        path = []
        found = False
    else:
        if end_id not in dist:
            raise ValueError(f"End vertex '{end_id}' does not exist in graph.")

        total_distance = dist[end_id]
        path = build_path(prev, start_id, end_id)
        found = total_distance != float("inf") and len(path) > 0

    metrics.visited_count = len(metrics.notes.get("visited_set", []))
    metrics.notes.pop("visited_set", None)

    return DijkstraBenchmarkResult(
        algorithm=algorithm,
        start_id=start_id,
        end_id=end_id,
        dist=dist,
        prev=prev,
        path=path,
        total_distance=total_distance,
        found=found,
        metrics=metrics,
    )


def update_max_queue_size(metrics, queue_size):
    if queue_size > metrics.max_queue_size:
        metrics.max_queue_size = queue_size