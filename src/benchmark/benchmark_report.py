"""
benchmark_report.py

Xuất kết quả benchmark ra CSV, JSON và Markdown.

CSV:
    dùng để vẽ bảng/biểu đồ.

JSON:
    lưu raw data.

Markdown:
    Dùng cho báo cáo/phụ lục.
"""

import csv
import json
import os
import statistics
from collections import defaultdict
from typing import List

from src.benchmark.benchmark_metrics import BenchmarkRecord, records_to_dicts


CSV_COLUMNS = [
    "run_id",
    "experiment_name",
    "dataset_name",
    "graph_type",
    "graph_representation",
    "algorithm",
    "priority_queue",
    "seed",
    "trial",
    "query_id",
    "V",
    "E",
    "density",
    "start",
    "end",
    "build_time_ms",
    "runtime_ms",
    "memory_peak_mb",
    "graph_memory_peak_mb",
    "matrix_cells",
    "visited_count",
    "extract_min_count",
    "relax_attempts",
    "relax_success",
    "push_count",
    "pop_count",
    "decrease_key_count",
    "stale_skip_count",
    "max_pq_size",
    "path_length",
    "total_distance",
    "found"
]


def ensure_output_dir(output_dir: str):
    os.makedirs(output_dir, exist_ok=True)


def write_csv(records: List[BenchmarkRecord], output_file: str):
    rows = records_to_dicts(records)

    with open(output_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()

        for row in rows:
            writer.writerow(row)


def write_json(records: List[BenchmarkRecord], output_file: str):
    rows = records_to_dicts(records)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)


def group_records(records: List[BenchmarkRecord]):
    """
    Gom records theo experiment/dataset/rep/algorithm/V/E.
    Trong mỗi group có nhiều trial và nhiều query.
    """
    grouped = defaultdict(list)

    for r in records:
        key = (
            r.experiment_name,
            r.dataset_name,
            r.graph_type,
            r.graph_representation,
            r.algorithm,
            r.V,
            r.E,
        )
        grouped[key].append(r)

    return grouped


def median_int(values):
    if not values:
        return 0

    return int(statistics.median(values))


def summarize_group(group: List[BenchmarkRecord]):
    runtimes = [r.runtime_ms for r in group]

    first = group[0]

    return {
        "experiment_name": first.experiment_name,
        "dataset_name": first.dataset_name,
        "graph_type": first.graph_type,
        "graph_representation": first.graph_representation,
        "algorithm": first.algorithm,
        "priority_queue": first.priority_queue,
        "V": first.V,
        "E": first.E,
        "density": first.density,
        "matrix_cells": first.matrix_cells,
        "runs": len(group),
        "runtime_mean": statistics.mean(runtimes),
        "runtime_median": statistics.median(runtimes),
        "runtime_min": min(runtimes),
        "runtime_max": max(runtimes),
        "build_time_ms": first.build_time_ms,
        "memory_peak_median": statistics.median([r.memory_peak_mb for r in group]),
        "graph_memory_peak_mb": first.graph_memory_peak_mb,
        "visited_count": median_int([r.visited_count for r in group]),
        "extract_min_count": median_int([r.extract_min_count for r in group]),
        "relax_attempts": median_int([r.relax_attempts for r in group]),
        "push_count": median_int([r.push_count for r in group]),
        "stale_skip_count": median_int([r.stale_skip_count for r in group]),
        "path_length": median_int([r.path_length for r in group]),
        "found_rate": sum(1 for r in group if r.found) / len(group),
    }


def make_markdown_table(rows):
    if not rows:
        return "_No data._\n"

    header = (
        "| Dataset | Type | Rep | Algorithm | V | E | Density | "
        "Build ms | Median ms | Mean ms | Visited | Relax | Push | Stale | Path |\n"
    )

    sep = (
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n"
    )

    lines = [header, sep]

    for row in rows:
        lines.append(
            "| "
            f"{row['dataset_name']} | "
            f"{row['graph_type']} | "
            f"{row['graph_representation']} | "
            f"{row['algorithm']} | "
            f"{row['V']} | "
            f"{row['E']} | "
            f"{row['density']:.6f} | "
            f"{row['build_time_ms']:.4f} | "
            f"{row['runtime_median']:.4f} | "
            f"{row['runtime_mean']:.4f} | "
            f"{row['visited_count']} | "
            f"{row['relax_attempts']} | "
            f"{row['push_count']} | "
            f"{row['stale_skip_count']} | "
            f"{row['path_length']} |\n"
        )

    return "".join(lines)


def write_markdown_summary(records: List[BenchmarkRecord], output_file: str):
    grouped = group_records(records)
    summaries = [summarize_group(group) for group in grouped.values()]

    by_graph_type = defaultdict(list)

    for row in summaries:
        by_graph_type[row["graph_type"]].append(row)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("# Benchmark Summary\n\n")

        f.write("## Ghi chú\n\n")
        f.write("- `E` là số cạnh có hướng thật sự được Dijkstra duyệt.\n")
        f.write("- `Median ms` thường ổn định hơn `Mean ms` khi có nhiễu hệ thống.\n")
        f.write("- `Build ms` đo thời gian dựng graph, không tính vào runtime thuật toán.\n")
        f.write("- Benchmark thuật toán không tính thời gian render Web/Matplotlib.\n\n")

        for graph_type, rows in by_graph_type.items():
            rows.sort(key=lambda x: (x["V"], x["E"], x["graph_representation"], x["algorithm"]))

            f.write(f"## Graph type: {graph_type}\n\n")
            f.write(make_markdown_table(rows))
            f.write("\n")


def write_all_reports(records: List[BenchmarkRecord], output_dir: str):
    ensure_output_dir(output_dir)

    csv_file = os.path.join(output_dir, "benchmark_results.csv")
    json_file = os.path.join(output_dir, "benchmark_results.json")
    md_file = os.path.join(output_dir, "benchmark_summary.md")

    write_csv(records, csv_file)
    write_json(records, json_file)
    write_markdown_summary(records, md_file)

    return {
        "csv": csv_file,
        "json": json_file,
        "markdown": md_file,
    }