"""
dijkstra_slow_pq.py

Dijkstra dùng Priority Queue trừu tượng,
nhưng PQ được cài bằng list thường.

Vai trò:
    Tách logic Dijkstra khỏi cách quản lý frontier.
    Đây là bước chuyển từ frontier thủ công sang Priority Queue.
"""

from src.algorithms.common import (
    DijkstraMetrics,
    get_neighbors,
    init_dist_prev,
    make_result,
    now_ms,
    update_max_queue_size,
)
from src.data_structures.slow_priority_queue import SlowPriorityQueue


def dijkstra_slow_pq(graph, start_id, end_id=None, early_stop=True):
    algorithm = "dijkstra_slow_pq"
    metrics = DijkstraMetrics(algorithm=algorithm)

    start_time = now_ms()

    dist, prev = init_dist_prev(graph, start_id)
    visited = set()

    pq = SlowPriorityQueue()
    pq.insert(start_id, 0)

    metrics.push_count += 1
    update_max_queue_size(metrics, len(pq))

    while not pq.is_empty():
        current_dist, u = pq.extract_min()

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

            new_dist = current_dist + weight

            if new_dist < dist[v]:
                dist[v] = new_dist
                prev[v] = u
                metrics.relax_success_count += 1

                if pq.contains(v):
                    pq.decrease_key(v, new_dist)
                    metrics.decrease_key_count += 1
                else:
                    pq.insert(v, new_dist)
                    metrics.push_count += 1

        update_max_queue_size(metrics, len(pq))

    metrics.runtime_ms = now_ms() - start_time
    metrics.notes["visited_set"] = visited

    return make_result(algorithm, graph, start_id, end_id, dist, prev, metrics)