"""Generate PNG charts from an advanced benchmark run."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import Callable, Iterable, Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


Row = dict[str, str]


def _read_results(csv_path: Path) -> list[Row]:
    with csv_path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def _number(row: Row, column: str) -> Optional[float]:
    try:
        return float(row[column])
    except (KeyError, TypeError, ValueError):
        return None


def _median_series(
    rows: Iterable[Row],
    value_column: str,
    line_column: str,
) -> dict[str, list[tuple[float, float]]]:
    grouped: dict[tuple[str, float], list[float]] = defaultdict(list)

    for row in rows:
        x_value = _number(row, "V")
        y_value = _number(row, value_column)
        line_name = row.get(line_column, "")
        if x_value is None or y_value is None or not line_name:
            continue
        grouped[(line_name, x_value)].append(y_value)

    series: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for (line_name, x_value), values in grouped.items():
        series[line_name].append((x_value, median(values)))

    for points in series.values():
        points.sort()
    return dict(series)


def _save_line_chart(
    series: dict[str, list[tuple[float, float]]],
    output_path: Path,
    title: str,
    y_label: str,
) -> None:
    if not series:
        print(f"Skip {output_path.name}: no data")
        return

    figure, axis = plt.subplots(figsize=(8, 5))
    for line_name, points in sorted(series.items()):
        axis.plot(
            [point[0] for point in points],
            [point[1] for point in points],
            marker="o",
            label=line_name,
        )

    axis.set_title(title)
    axis.set_xlabel("Số đỉnh V")
    axis.set_ylabel(y_label)
    axis.grid(True, alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(output_path, dpi=200)
    plt.close(figure)
    print(f"Created {output_path}")


def _filtered(rows: Iterable[Row], predicate: Callable[[Row], bool]) -> list[Row]:
    return [row for row in rows if predicate(row)]


def _matches_graph_type(row: Row, graph_type: str) -> bool:
    if row.get("graph_type") != graph_type:
        return False
    return graph_type != "sparse_random" or "_E5V" in row.get("dataset_name", "")


def generate_figures(run_dir: Path) -> None:
    csv_path = run_dir / "benchmark_results.csv"
    if not csv_path.is_file():
        print(f"Skip all figures: no data ({csv_path} not found)")
        return

    rows = _read_results(csv_path)
    figures_dir = run_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    graph_types = {
        "sparse_random": ("sparse", "đồ thị thưa"),
        "grid": ("grid", "đồ thị lưới"),
    }
    for graph_type, (filename_suffix, graph_title) in graph_types.items():
        representation_rows = _filtered(
            rows,
            lambda row, graph_type=graph_type: (
                row.get("algorithm") == "dijkstra_heapq"
                and _matches_graph_type(row, graph_type)
            ),
        )
        _save_line_chart(
            _median_series(
                representation_rows, "runtime_ms", "graph_representation"
            ),
            figures_dir / f"graph_representation_runtime_{filename_suffix}.png",
            f"Thời gian chạy theo biểu diễn đồ thị - {graph_title}",
            "Median runtime (ms)",
        )

    variants = {
        "dijkstra_naive",
        "dijkstra_binary_heap",
        "dijkstra_lazy_heap",
        "dijkstra_heapq",
    }
    for graph_type, (filename_suffix, graph_title) in graph_types.items():
        variant_rows = _filtered(
            rows,
            lambda row, graph_type=graph_type: (
                row.get("graph_representation") == "adjacency_list"
                and _matches_graph_type(row, graph_type)
                and row.get("algorithm") in variants
            ),
        )
        _save_line_chart(
            _median_series(variant_rows, "runtime_ms", "algorithm"),
            figures_dir / f"dijkstra_variants_{filename_suffix}.png",
            f"So sánh các biến thể Dijkstra - {graph_title}",
            "Median runtime (ms)",
        )

    all_variants = {
        "dijkstra_naive",
        "dijkstra_frontier",
        "dijkstra_sorted_frontier",
        "dijkstra_slow_pq",
        "dijkstra_binary_heap",
        "dijkstra_lazy_heap",
        "dijkstra_heapq",
        "dijkstra_fibonacci_heap",
    }
    for graph_type, (filename_suffix, graph_title) in graph_types.items():
        output_path = figures_dir / f"dijkstra_all_variants_{filename_suffix}.png"
        all_variant_rows = _filtered(
            rows,
            lambda row, graph_type=graph_type: (
                row.get("graph_representation") == "adjacency_list"
                and _matches_graph_type(row, graph_type)
                and row.get("algorithm") in all_variants
            ),
        )
        if not any(
            row.get("algorithm") == "dijkstra_fibonacci_heap"
            for row in all_variant_rows
        ):
            print(f"Skip {output_path.name}: no Fibonacci Heap data")
            continue

        _save_line_chart(
            _median_series(all_variant_rows, "runtime_ms", "algorithm"),
            output_path,
            f"So sánh tất cả biến thể Dijkstra - {graph_title}",
            "Median runtime (ms)",
        )

    build_rows = _filtered(
        rows, lambda row: _matches_graph_type(row, "sparse_random")
    )
    _save_line_chart(
        _median_series(build_rows, "build_time_ms", "graph_representation"),
        figures_dir / "graph_build_time_sparse.png",
        "Thời gian xây dựng đồ thị - đồ thị thưa",
        "Median build time (ms)",
    )

    matrix_rows = _filtered(
        rows,
        lambda row: (
            row.get("graph_representation") == "adjacency_matrix"
            and (_number(row, "matrix_cells") or 0) > 0
        ),
    )
    _save_line_chart(
        _median_series(matrix_rows, "matrix_cells", "graph_representation"),
        figures_dir / "matrix_cells.png",
        "Số ô của ma trận kề",
        "Số ô ma trận V²",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate PNG charts from benchmark_results.csv."
    )
    parser.add_argument(
        "--run-dir",
        required=True,
        type=Path,
        help="Benchmark run directory containing benchmark_results.csv.",
    )
    args = parser.parse_args()
    generate_figures(args.run_dir)


if __name__ == "__main__":
    main()
