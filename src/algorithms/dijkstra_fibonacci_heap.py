"""
dijkstra_fibonacci_heap.py

Dijkstra dùng Fibonacci Heap.

Lý thuyết:
    decrease_key O(1) amortized
    extract_min  O(log V) amortized

Vai trò:
    Bản mở rộng để so sánh lý thuyết.
    Không dùng cho web.
"""

from src.algorithms.common import (
    DijkstraMetrics,
    get_neighbors,
    init_dist_prev,
    make_result,
    now_ms,
    update_max_queue_size,
)
from src.data_structures.fibonacci_heap import FibonacciHeap


def dijkstra_fibonacci_heap(graph, start_id, end_id=None, early_stop=True):
    algorithm = "dijkstra_fibonacci_heap"
    metrics = DijkstraMetrics(algorithm=algorithm)

    start_time = now_ms()

    dist, prev = init_dist_prev(graph, start_id)
    visited = set()

    pq = FibonacciHeap()

    # handle[v] trỏ tới node của v trong Fibonacci Heap
    handle = {}

    handle[start_id] = pq.insert(0, start_id)

    metrics.push_count += 1
    update_max_queue_size(metrics, len(pq))

    while not pq.is_empty():
        current_dist, u, _ = pq.extract_min()

        metrics.extract_min_count += 1
        metrics.pop_count += 1

        if u in handle:
            del handle[u]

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

                if v in handle:
                    pq.decrease_key(handle[v], new_dist)
                    metrics.decrease_key_count += 1
                else:
                    handle[v] = pq.insert(new_dist, v)
                    metrics.push_count += 1

        update_max_queue_size(metrics, len(pq))

    metrics.runtime_ms = now_ms() - start_time
    metrics.notes["visited_set"] = visited

    return make_result(algorithm, graph, start_id, end_id, dist, prev, metrics)