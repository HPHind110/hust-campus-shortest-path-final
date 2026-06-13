"""
experiment_config.py

Đọc và kiểm tra file config benchmark.

Dùng JSON để không cần thêm dependency ngoài.
"""

import json
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class ExperimentConfig:
    experiment_name: str
    description: str
    output_root: str

    seed: int
    trials: int

    query: Dict[str, Any]

    algorithms: List[str]
    skip_rules: Dict[str, Any]
    datasets: List[Dict[str, Any]]

    raw: Dict[str, Any]


def load_config(config_path: str) -> ExperimentConfig:
    with open(config_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    validate_config(raw, config_path)

    return ExperimentConfig(
        experiment_name=raw["experiment_name"],
        description=raw.get("description", ""),
        output_root=raw.get("output_root", "experiments/benchmark_runs"),
        seed=int(raw.get("seed", 42)),
        trials=int(raw.get("trials", 3)),
        query=dict(raw.get("query", {"strategy": "fixed_far_and_random", "query_count": 5})),
        algorithms=list(raw["algorithms"]),
        skip_rules=dict(raw.get("skip_rules", {})),
        datasets=list(raw["datasets"]),
        raw=raw,
    )


def validate_config(raw: Dict[str, Any], config_path: str):
    required_fields = [
        "experiment_name",
        "algorithms",
        "datasets",
    ]

    for field in required_fields:
        if field not in raw:
            raise ValueError(f"Missing required field '{field}' in {config_path}")

    if not isinstance(raw["algorithms"], list) or len(raw["algorithms"]) == 0:
        raise ValueError("'algorithms' must be a non-empty list.")

    if not isinstance(raw["datasets"], list) or len(raw["datasets"]) == 0:
        raise ValueError("'datasets' must be a non-empty list.")

    for dataset in raw["datasets"]:
        if "type" not in dataset:
            raise ValueError("Each dataset must have a 'type' field.")

        if "representations" not in dataset:
            raise ValueError("Each dataset must have a 'representations' field.")

        if not isinstance(dataset["representations"], list):
            raise ValueError("'representations' must be a list.")