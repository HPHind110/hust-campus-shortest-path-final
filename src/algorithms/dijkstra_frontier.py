"""
dijkstra_frontier.py

Dijkstra dùng frontier list.

frontier:
    Các đỉnh đã được phát hiện, có dist hữu hạn,
    nhưng chưa được chốt.

Khác naive:
    Không quét toàn bộ V mỗi lần, chỉ quét frontier.

Nhưng:
    Chọn min trong frontier vẫn là quét list.
"""

from src.algorithms.common import (
    DijkstraMetrics,
    get_neighbors,
    init_dist_prev,
    make_result,
    now_ms,
)


def dijkstra_frontier(graph, start_id, end_id=None, early_stop=True):
    algorithm = "dijkstra_frontier"
    metrics = DijkstraMetrics(algorithm=algorithm)

    start_time = now_ms()

    dist, prev = init_dist_prev(graph, start_id)
    visited = set()

    frontier = [start_id]
    metrics.push_count += 1
    metrics.max_queue_size = 1

    while frontier:
        best_index = 0

        for i in range(1, len(frontier)):
            if dist[frontier[i]] < dist[frontier[best_index]]:
                best_index = i

        u = frontier.pop(best_index)

        metrics.extract_min_count += 1
        metrics.pop_count += 1

        if u in visited:
            continue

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

                # Giữ đúng tinh thần bản notebook: dùng list membership.
                if v not in frontier:
                    frontier.append(v)
                    metrics.push_count += 1

        if len(frontier) > metrics.max_queue_size:
            metrics.max_queue_size = len(frontier)

    metrics.runtime_ms = now_ms() - start_time
    metrics.notes["visited_set"] = visited

    return make_result(algorithm, graph, start_id, end_id, dist, prev, metrics)