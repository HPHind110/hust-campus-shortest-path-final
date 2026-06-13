"""
dijkstra_lazy_heap.py

Dijkstra dùng Min Heap không có decrease_key.

Ý tưởng:
    Khi dist[v] giảm, không sửa bản ghi cũ trong heap.
    Ta push thêm bản ghi mới (new_dist, v).

    Nếu sau này pop ra bản ghi cũ:
        current_dist > dist[u]
    thì bỏ qua.
"""

from src.algorithms.common import (
    DijkstraMetrics,
    get_neighbors,
    init_dist_prev,
    make_result,
    now_ms,
    update_max_queue_size,
)
from src.data_structures.simple_min_heap import SimpleMinHeap


def dijkstra_lazy_heap(graph, start_id, end_id=None, early_stop=True):
    algorithm = "dijkstra_lazy_heap"
    metrics = DijkstraMetrics(algorithm=algorithm)

    start_time = now_ms()

    dist, prev = init_dist_prev(graph, start_id)
    visited = set()

    pq = SimpleMinHeap()
    pq.push((0, start_id))

    metrics.push_count += 1
    update_max_queue_size(metrics, len(pq))

    while not pq.is_empty():
        current_dist, u = pq.pop_min()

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

                pq.push((new_dist, v))
                metrics.push_count += 1

        update_max_queue_size(metrics, len(pq))

    metrics.runtime_ms = now_ms() - start_time
    metrics.notes["visited_set"] = visited

    return make_result(algorithm, graph, start_id, end_id, dist, prev, metrics)