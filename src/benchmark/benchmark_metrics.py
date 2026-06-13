"""
benchmark_metrics.py

Chuẩn hóa số liệu benchmark thành record.

Mỗi lần chạy một thuật toán trên một query sinh ra một BenchmarkRecord.
Record này có thể ghi thẳng ra CSV/JSON.
"""

from dataclasses import dataclass, asdict
from typing import Any, Dict, List


@dataclass
class BenchmarkRecord:
    run_id: str

    experiment_name: str
    dataset_name: str
    graph_type: str
    graph_representation: str

    algorithm: str
    priority_queue: str

    seed: int
    trial: int
    query_id: int

    V: int
    E: int
    density: float

    start: Any
    end: Any

    build_time_ms: float
    runtime_ms: float

    memory_peak_mb: float
    graph_memory_peak_mb: float

    matrix_cells: int

    visited_count: int
    extract_min_count: int
    relax_attempts: int
    relax_success: int

    push_count: int
    pop_count: int
    decrease_key_count: int
    stale_skip_count: int
    max_pq_size: int

    path_length: int
    total_distance: float
    found: bool


def infer_priority_queue(algorithm_name: str) -> str:
    name = algorithm_name.lower()

    if "naive" in name:
        return "linear_scan"

    if "frontier" in name and "sorted" not in name:
        return "frontier_list"

    if "sorted" in name:
        return "sorted_list"

    if "slow_pq" in name:
        return "slow_priority_queue_list"

    if "binary_heap" in name:
        return "binary_heap_decrease_key"

    if "lazy_heap" in name:
        return "simple_min_heap_lazy"

    if "heapq" in name:
        return "heapq_lazy"

    if "fibonacci" in name:
        return "fibonacci_heap"

    return "unknown"


def get_vertex_count(graph) -> int:
    if hasattr(graph, "get_vertex_count"):
        return graph.get_vertex_count()

    if hasattr(graph, "getVertexCount"):
        return graph.getVertexCount()

    if hasattr(graph, "vertices"):
        return len(graph.vertices)

    return len(graph)


def get_edge_count_for_dijkstra(graph) -> int:
    """
    E = số cạnh có hướng thật sự Dijkstra có thể duyệt.
    """
    if hasattr(graph, "getDirectedEdgeCount"):
        return graph.getDirectedEdgeCount()

    if hasattr(graph, "get_vertices"):
        vertices = graph.get_vertices()
    elif hasattr(graph, "vertices"):
        vertices = list(graph.vertices.keys())
    else:
        vertices = list(graph.keys())

    total = 0

    for u in vertices:
        if hasattr(graph, "getNeighbors"):
            total += len(graph.getNeighbors(u))
        elif hasattr(graph, "get_neighbors"):
            total += len(graph.get_neighbors(u))
        else:
            total += len(graph.get(u, []))

    return total


def compute_density(V: int, E: int) -> float:
    if V <= 1:
        return 0.0

    return E / (V * (V - 1))


def get_matrix_cells(graph) -> int:
    if hasattr(graph, "estimated_matrix_cells"):
        return graph.estimated_matrix_cells()

    return 0


def graph_stats(graph):
    V = get_vertex_count(graph)
    E = get_edge_count_for_dijkstra(graph)
    density = compute_density(V, E)
    matrix_cells = get_matrix_cells(graph)

    return V, E, density, matrix_cells


def make_record(
    run_id: str,
    experiment_name: str,
    dataset_name: str,
    graph_type: str,
    graph_representation: str,
    seed: int,
    graph,
    result,
    build_time_ms: float,
    graph_memory_peak_mb: float,
    memory_peak_mb: float,
    trial: int,
    query_id: int,
) -> BenchmarkRecord:
    V, E, density, matrix_cells = graph_stats(graph)
    metrics = result.metrics

    return BenchmarkRecord(
        run_id=run_id,
        experiment_name=experiment_name,
        dataset_name=dataset_name,
        graph_type=graph_type,
        graph_representation=graph_representation,
        algorithm=result.algorithm,
        priority_queue=infer_priority_queue(result.algorithm),
        seed=seed,
        trial=trial,
        query_id=query_id,
        V=V,
        E=E,
        density=density,
        start=result.start_id,
        end=result.end_id,
        build_time_ms=build_time_ms,
        runtime_ms=metrics.runtime_ms,
        memory_peak_mb=memory_peak_mb,
        graph_memory_peak_mb=graph_memory_peak_mb,
        matrix_cells=matrix_cells,
        visited_count=metrics.visited_count,
        extract_min_count=metrics.extract_min_count,
        relax_attempts=metrics.relax_attempts,
        relax_success=metrics.relax_success_count,
        push_count=metrics.push_count,
        pop_count=metrics.pop_count,
        decrease_key_count=metrics.decrease_key_count,
        stale_skip_count=metrics.stale_skip_count,
        max_pq_size=metrics.max_queue_size,
        path_length=len(result.path),
        total_distance=result.total_distance,
        found=result.found,
    )


def record_to_dict(record: BenchmarkRecord) -> Dict[str, Any]:
    return asdict(record)


def records_to_dicts(records: List[BenchmarkRecord]) -> List[Dict[str, Any]]:
    return [record_to_dict(record) for record in records]