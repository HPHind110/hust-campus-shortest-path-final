"""
dijkstra_naive.py

Dijkstra phiên bản ngây thơ.

Ý tưởng:
    Mỗi vòng quét toàn bộ các đỉnh chưa visited
    để tìm đỉnh có dist nhỏ nhất.

Độ phức tạp:
    O(V^2 + E)

Vai trò benchmark:
    Baseline để so với các bản dùng Priority Queue / Heap.
"""

from src.algorithms.common import (
    DijkstraMetrics,
    get_vertices,
    get_neighbors,
    init_dist_prev,
    make_result,
    now_ms,
)


def dijkstra_naive(graph, start_id, end_id=None, early_stop=True):
    algorithm = "dijkstra_naive"
    metrics = DijkstraMetrics(algorithm=algorithm)

    start_time = now_ms()

    dist, prev = init_dist_prev(graph, start_id)
    vertices = get_vertices(graph)
    visited = set()

    while len(visited) < len(vertices):
        u = None
        best_dist = float("inf")

        # Extract-min bằng cách quét tuyến tính toàn bộ V
        for node in vertices:
            if node not in visited and dist[node] < best_dist:
                best_dist = dist[node]
                u = node

        metrics.extract_min_count += 1

        if u is None:
            break

        visited.add(u)

        if early_stop and end_id is not None and u == end_id:
            break

        for v, weight in get_neighbors(graph, u):
            metrics.relax_attempts += 1

            if v in visited:
                continue

            new_dist = dist[u] + weight

            if new_dist < dist[v]:
                dist[v] = new_dist
                prev[v] = u
                metrics.relax_success_count += 1

    metrics.runtime_ms = now_ms() - start_time
    metrics.notes["visited_set"] = visited

    return make_result(algorithm, graph, start_id, end_id, dist, prev, metrics)