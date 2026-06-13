"""
run_experiment.py

Runner benchmark theo config file.

Cách chạy:
    python -m src.benchmark.run_experiment --config configs/benchmark/quick_main.json

Output:
    experiments/benchmark_runs/<timestamp>_<experiment_name>/
        config.json
        metadata.json
        benchmark_results.csv
        benchmark_results.json
        benchmark_summary.md
        run.log
"""

import argparse
import gc
import math
import time
import tracemalloc

from src.algorithms import (
    dijkstra_naive,
    dijkstra_frontier,
    dijkstra_sorted_frontier,
    dijkstra_slow_pq,
    dijkstra_binary_heap,
    dijkstra_lazy_heap,
    dijkstra_heapq,
    dijkstra_fibonacci_heap,
)

from src.benchmark.experiment_config import load_config
from src.benchmark.experiment_io import (
    create_run_dir,
    copy_config_to_run_dir,
    write_metadata,
    update_latest_run_file,
    make_run_log,
    append_log,
)

from src.benchmark.graph_generator import (
    load_hust_graph,
    generate_sparse_random_graph,
    generate_grid_graph,
    generate_dense_graph,
    choose_query_pairs,
)

from src.benchmark.benchmark_metrics import make_record
from src.benchmark.benchmark_report import write_all_reports


ALGORITHM_REGISTRY = {
    "dijkstra_naive": dijkstra_naive,
    "dijkstra_frontier": dijkstra_frontier,
    "dijkstra_sorted_frontier": dijkstra_sorted_frontier,
    "dijkstra_slow_pq": dijkstra_slow_pq,
    "dijkstra_binary_heap": dijkstra_binary_heap,
    "dijkstra_lazy_heap": dijkstra_lazy_heap,
    "dijkstra_heapq": dijkstra_heapq,
    "dijkstra_fibonacci_heap": dijkstra_fibonacci_heap,
}


SLOW_ALGORITHMS = {
    "dijkstra_naive",
    "dijkstra_frontier",
    "dijkstra_sorted_frontier",
    "dijkstra_slow_pq",
}


def get_algorithms(names):
    algorithms = []

    for name in names:
        if name not in ALGORITHM_REGISTRY:
            raise ValueError(f"Unknown algorithm in config: {name}")

        algorithms.append(ALGORITHM_REGISTRY[name])

    return algorithms


def vertex_count(graph):
    if hasattr(graph, "getVertexCount"):
        return graph.getVertexCount()

    if hasattr(graph, "get_vertex_count"):
        return graph.get_vertex_count()

    if hasattr(graph, "vertices"):
        return len(graph.vertices)

    return len(graph)


def should_skip(algorithm_name, representation, V, skip_rules):
    max_slow = int(skip_rules.get("max_vertices_for_slow_algorithms", 1000))
    max_matrix = int(skip_rules.get("max_vertices_for_matrix", 1000))
    max_fib = int(skip_rules.get("max_vertices_for_fibonacci", 1000))

    if algorithm_name in SLOW_ALGORITHMS and V > max_slow:
        return True, f"slow algorithm skipped for V={V}"

    if algorithm_name == "dijkstra_fibonacci_heap" and V > max_fib:
        return True, f"fibonacci heap skipped for V={V}"

    if representation == "adjacency_matrix" and V > max_matrix:
        return True, f"adjacency matrix skipped for V={V}"

    return False, ""


def get_edge_weight(graph, u, v):
    if hasattr(graph, "get_weight"):
        return graph.get_weight(u, v)

    if hasattr(graph, "getNeighbors"):
        neighbors = graph.getNeighbors(u)
    elif hasattr(graph, "get_neighbors"):
        neighbors = graph.get_neighbors(u)
    else:
        neighbors = graph.get(u, [])

    for neighbor, weight in neighbors:
        if neighbor == v:
            return weight

    return None


def almost_equal(a: float, b: float, eps: float = 1e-9) -> bool:
    if math.isinf(a) and math.isinf(b):
        return True

    return abs(a - b) <= eps


def validate_path(graph, path, total_distance) -> bool:
    if not path:
        return math.isinf(total_distance)

    total = 0.0

    for i in range(len(path) - 1):
        u = path[i]
        v = path[i + 1]

        weight = get_edge_weight(graph, u, v)

        if weight is None:
            return False

        total += weight

    return almost_equal(total, total_distance)


def correctness_check(results):
    if not results:
        return

    baseline = results[0]
    baseline_distance = baseline.total_distance

    for result in results[1:]:
        if not almost_equal(result.total_distance, baseline_distance):
            raise AssertionError(
                "Correctness check failed: "
                f"{baseline.algorithm} distance={baseline_distance}, "
                f"{result.algorithm} distance={result.total_distance}"
            )


def run_algorithm_runtime(algorithm, graph, start, end):
    """
    Chạy thuật toán để đo runtime.

    Không bật tracemalloc ở pass này để runtime ít nhiễu hơn.
    """
    gc.collect()
    return algorithm(graph, start, end)


def run_algorithm_memory(algorithm, graph, start, end):
    """
    Chạy thuật toán lần riêng để đo peak memory.

    Runtime của pass này không dùng làm runtime chính.
    """
    gc.collect()
    tracemalloc.start()

    result = algorithm(graph, start, end)

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return result, peak / (1024 * 1024)


def build_graph_with_measure(builder):
    """
    Đo thời gian và peak memory khi build graph.
    """
    gc.collect()
    tracemalloc.start()
    start_time = time.perf_counter()

    graph = builder()

    build_time_ms = (time.perf_counter() - start_time) * 1000
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    graph_memory_peak_mb = peak / (1024 * 1024)

    return graph, build_time_ms, graph_memory_peak_mb


def should_skip_matrix_build(representation, V, skip_rules):
    max_matrix = int(skip_rules.get("max_vertices_for_matrix", 1000))
    return representation == "adjacency_matrix" and V > max_matrix


def build_dataset_cases(config):
    """
    Yield từng graph case từ config.

    Mỗi yield:
        dataset_name, graph_type, representation, graph, build_time_ms, graph_memory_peak_mb
    """
    for dataset in config.datasets:
        if not dataset.get("enabled", True):
            continue

        dataset_name = dataset.get("name", dataset["type"])
        graph_type = dataset["type"]
        representations = dataset["representations"]

        if graph_type == "hust":
            for rep in representations:
                def builder(rep=rep, dataset=dataset):
                    return load_hust_graph(
                        nodes_file=dataset.get("nodes_file", "data/hust_nodes.csv"),
                        edges_file=dataset.get("edges_file", "data/hust_edges.csv"),
                        representation=rep,
                    )

                graph, build_time_ms, graph_memory_peak_mb = build_graph_with_measure(builder)
                yield dataset_name, "hust_real", rep, graph, build_time_ms, graph_memory_peak_mb

        elif graph_type == "sparse_random":
            for V in dataset["vertex_sizes"]:
                for edge_factor in dataset["edge_factors"]:
                    for rep in representations:
                        if should_skip_matrix_build(rep, V, config.skip_rules):
                            continue

                        def builder(V=V, edge_factor=edge_factor, rep=rep):
                            return generate_sparse_random_graph(
                                num_vertices=V,
                                edge_factor=edge_factor,
                                representation=rep,
                                seed=config.seed + V + edge_factor,
                            )

                        graph, build_time_ms, graph_memory_peak_mb = build_graph_with_measure(builder)
                        name = f"{dataset_name}_V{V}_E{edge_factor}V"
                        yield name, "sparse_random", rep, graph, build_time_ms, graph_memory_peak_mb

        elif graph_type == "grid":
            for rows, cols in dataset["sizes"]:
                for rep in representations:
                    V = rows * cols
                    if should_skip_matrix_build(rep, V, config.skip_rules):
                        continue

                    def builder(rows=rows, cols=cols, rep=rep):
                        return generate_grid_graph(
                            rows=rows,
                            cols=cols,
                            representation=rep,
                            seed=config.seed + rows * cols,
                        )

                    graph, build_time_ms, graph_memory_peak_mb = build_graph_with_measure(builder)
                    name = f"{dataset_name}_{rows}x{cols}"
                    yield name, "grid", rep, graph, build_time_ms, graph_memory_peak_mb

        elif graph_type == "dense":
            for V in dataset["vertex_sizes"]:
                for density in dataset["densities"]:
                    for rep in representations:
                        if should_skip_matrix_build(rep, V, config.skip_rules):
                            continue

                        def builder(V=V, density=density, rep=rep):
                            return generate_dense_graph(
                                num_vertices=V,
                                density=density,
                                representation=rep,
                                seed=config.seed + V + int(density * 1000),
                            )

                        graph, build_time_ms, graph_memory_peak_mb = build_graph_with_measure(builder)
                        name = f"{dataset_name}_V{V}_density{density}"
                        yield name, "dense_small", rep, graph, build_time_ms, graph_memory_peak_mb

        else:
            raise ValueError(f"Unknown dataset type: {graph_type}")


def run_graph_case(
    run_id,
    config,
    dataset_name,
    graph_type,
    representation,
    graph,
    build_time_ms,
    graph_memory_peak_mb,
    algorithms,
    run_log,
):
    records = []
    V = vertex_count(graph)

    query_strategy = config.query.get("strategy", "fixed_far_and_random")
    query_count = int(config.query.get("query_count", 5))

    query_pairs = choose_query_pairs(
        graph,
        strategy=query_strategy,
        query_count=query_count,
        seed=config.seed + V,
    )

    append_log(
        run_log,
        f"Dataset={dataset_name}, type={graph_type}, rep={representation}, V={V}, queries={len(query_pairs)}",
    )

    selected_algorithms = []

    for algo in algorithms:
        algo_name = algo.__name__
        skip, reason = should_skip(algo_name, representation, V, config.skip_rules)

        if skip:
            append_log(run_log, f"  - SKIP {algo_name}: {reason}")
        else:
            selected_algorithms.append(algo)

    if not selected_algorithms:
        append_log(run_log, "  - No algorithms selected.")
        return records

    for query_id, (start, end) in enumerate(query_pairs, start=1):
        append_log(run_log, f"  Query {query_id}: {start} -> {end}")

        # Correctness check cho query này.
        check_results = []

        for algo in selected_algorithms:
            result = run_algorithm_runtime(algo, graph, start, end)

            if not validate_path(graph, result.path, result.total_distance):
                raise AssertionError(f"Invalid path from {result.algorithm}")

            check_results.append(result)

        correctness_check(check_results)

        # Benchmark trials.
        for trial in range(1, config.trials + 1):
            for algo in selected_algorithms:
                runtime_result = run_algorithm_runtime(algo, graph, start, end)
                _, memory_peak_mb = run_algorithm_memory(algo, graph, start, end)

                record = make_record(
                    run_id=run_id,
                    experiment_name=config.experiment_name,
                    dataset_name=dataset_name,
                    graph_type=graph_type,
                    graph_representation=representation,
                    seed=config.seed,
                    graph=graph,
                    result=runtime_result,
                    build_time_ms=build_time_ms,
                    graph_memory_peak_mb=graph_memory_peak_mb,
                    memory_peak_mb=memory_peak_mb,
                    trial=trial,
                    query_id=query_id,
                )

                records.append(record)

                append_log(
                    run_log,
                    f"    trial={trial} algo={runtime_result.algorithm} "
                    f"time={runtime_result.metrics.runtime_ms:.4f} ms "
                    f"dist={runtime_result.total_distance}"
                )

    return records


def run_from_config(config_path):
    config = load_config(config_path)

    run_dir, run_id = create_run_dir(config.output_root, config.experiment_name)
    run_log = make_run_log(run_dir)

    copy_config_to_run_dir(config_path, run_dir)
    write_metadata(run_dir, config_path, config.experiment_name, config.description)
    update_latest_run_file(config.output_root, run_dir)

    append_log(run_log, f"Experiment: {config.experiment_name}")
    append_log(run_log, f"Description: {config.description}")
    append_log(run_log, f"Run dir: {run_dir}")
    append_log(run_log, f"Trials: {config.trials}")
    append_log(run_log, f"Algorithms: {', '.join(config.algorithms)}")
    append_log(run_log, "")

    algorithms = get_algorithms(config.algorithms)
    records = []

    for dataset_name, graph_type, representation, graph, build_time_ms, graph_memory_peak_mb in build_dataset_cases(config):
        V = vertex_count(graph)
        skip, reason = should_skip("dummy", representation, V, config.skip_rules)

        if representation == "adjacency_matrix":
            max_matrix = int(config.skip_rules.get("max_vertices_for_matrix", 1000))
            if V > max_matrix:
                append_log(run_log, f"SKIP dataset={dataset_name}, rep={representation}: matrix too large for V={V}")
                continue

        records.extend(
            run_graph_case(
                run_id=run_id,
                config=config,
                dataset_name=dataset_name,
                graph_type=graph_type,
                representation=representation,
                graph=graph,
                build_time_ms=build_time_ms,
                graph_memory_peak_mb=graph_memory_peak_mb,
                algorithms=algorithms,
                run_log=run_log,
            )
        )

    files = write_all_reports(records, output_dir=run_dir)

    append_log(run_log, "")
    append_log(run_log, "Benchmark completed.")
    append_log(run_log, f"CSV: {files['csv']}")
    append_log(run_log, f"JSON: {files['json']}")
    append_log(run_log, f"Markdown: {files['markdown']}")

    return run_dir, files


def parse_args():
    parser = argparse.ArgumentParser(description="Run benchmark experiment from config file.")

    parser.add_argument(
        "--config",
        required=True,
        help="Path to benchmark config JSON.",
    )

    return parser.parse_args()


def main():
    args = parse_args()
    run_dir, files = run_from_config(args.config)

    print()
    print("Experiment finished.")
    print(f"Run directory: {run_dir}")
    print(f"Summary: {files['markdown']}")


if __name__ == "__main__":
    main()
