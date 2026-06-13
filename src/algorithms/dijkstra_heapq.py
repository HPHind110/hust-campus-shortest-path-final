"""
dijkstra_heapq.py

Dijkstra dùng heapq của Python.

Đây là bản gần với production trong repo:
    - Không decrease_key.
    - Push thêm bản ghi mới khi dist giảm.
    - Bỏ qua bản ghi cũ khi pop ra.

Vai trò benchmark:
    Bản production chuẩn, nhanh và gọn.
"""

import heapq

from src.algorithms.common import (
    DijkstraMetrics,
    get_neighbors,
    init_dist_prev,
    make_result,
    now_ms,
    update_max_queue_size,
)


def dijkstra_heapq(graph, start_id, end_id=None, early_stop=True):
    algorithm = "dijkstra_heapq"
    metrics = DijkstraMetrics(algorithm=algorithm)

    start_time = now_ms()

    dist, prev = init_dist_prev(graph, start_id)
    visited = set()

    pq = [(0, start_id)]

    metrics.push_count += 1
    update_max_queue_size(metrics, len(pq))

    while pq:
        current_dist, u = heapq.heappop(pq)

        metrics.extract_min_count += 1
        metrics.pop_count += 1

        if current_dist > dist[u]:
            metrics.stale_skip_count += 1
            continue

        if u in visited:
            continue

        visited.add(u)

        if early_stop and end_id is not None and u == end_id:
            break

        for v, weight in get_neighbors(graph, u):
            metrics.relax_attempts += 1

            if v in visited:
                continue

            new_dist = current_dist + weight

            if new_dist < dist[v]:
                dist[v] = new_dist
                prev[v] = u
                metrics.relax_success_count += 1

                heapq.heappush(pq, (new_dist, v))
                metrics.push_count += 1

        update_max_queue_size(metrics, len(pq))

    metrics.runtime_ms = now_ms() - start_time
    metrics.notes["visited_set"] = visited

    return make_result(algorithm, graph, start_id, end_id, dist, prev, metrics)