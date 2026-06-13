"""
dijkstra_sorted_frontier.py

Dijkstra giữ frontier luôn sorted theo dist.

Ý tưởng:
    frontier[0] luôn là node có dist nhỏ nhất.

Vấn đề:
    insert vào giữa list tốn O(V)
    remove bản cũ cũng tốn O(V)
    pop(0) cũng tốn O(V)

Vai trò:
    Cho thấy sorted list nghe hợp lý nhưng chưa tối ưu thật sự.
"""

from src.algorithms.common import (
    DijkstraMetrics,
    get_neighbors,
    init_dist_prev,
    make_result,
    now_ms,
)


def insert_sorted(frontier, item):
    """
    item = (distance, node)

    Tìm vị trí bằng binary search, nhưng insert vào list vẫn O(V).
    """
    left = 0
    right = len(frontier)

    while left < right:
        mid = (left + right) // 2

        if frontier[mid][0] < item[0]:
            left = mid + 1
        else:
            right = mid

    frontier.insert(left, item)


def remove_from_frontier(frontier, node):
    """
    Xóa node khỏi frontier nếu tồn tại.
    """
    for i, (_, current_node) in enumerate(frontier):
        if current_node == node:
            frontier.pop(i)
            return True

    return False


def dijkstra_sorted_frontier(graph, start_id, end_id=None, early_stop=True):
    algorithm = "dijkstra_sorted_frontier"
    metrics = DijkstraMetrics(algorithm=algorithm)

    start_time = now_ms()

    dist, prev = init_dist_prev(graph, start_id)
    visited = set()

    frontier = []
    insert_sorted(frontier, (0, start_id))
    metrics.push_count += 1
    metrics.max_queue_size = 1

    while frontier:
        current_dist, u = frontier.pop(0)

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
                # Xóa bản cũ nếu v đang nằm trong frontier
                remove_from_frontier(frontier, v)

                dist[v] = new_dist
                prev[v] = u
                metrics.relax_success_count += 1

                insert_sorted(frontier, (new_dist, v))
                metrics.push_count += 1

        if len(frontier) > metrics.max_queue_size:
            metrics.max_queue_size = len(frontier)

    metrics.runtime_ms = now_ms() - start_time
    metrics.notes["visited_set"] = visited

    return make_result(algorithm, graph, start_id, end_id, dist, prev, metrics)