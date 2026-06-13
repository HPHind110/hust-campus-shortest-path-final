"""
Các phiên bản Dijkstra dùng cho benchmark.

File này export trực tiếp các HÀM dijkstra_xxx,
không export module .py.
"""

from .dijkstra_naive import dijkstra_naive
from .dijkstra_frontier import dijkstra_frontier
from .dijkstra_sorted_frontier import dijkstra_sorted_frontier
from .dijkstra_slow_pq import dijkstra_slow_pq
from .dijkstra_binary_heap import dijkstra_binary_heap
from .dijkstra_lazy_heap import dijkstra_lazy_heap
from .dijkstra_heapq import dijkstra_heapq
from .dijkstra_fibonacci_heap import dijkstra_fibonacci_heap


__all__ = [
    "dijkstra_naive",
    "dijkstra_frontier",
    "dijkstra_sorted_frontier",
    "dijkstra_slow_pq",
    "dijkstra_binary_heap",
    "dijkstra_lazy_heap",
    "dijkstra_heapq",
    "dijkstra_fibonacci_heap",
]