"""
experiment_io.py

Quản lý thư mục kết quả cho mỗi lần chạy benchmark.

Mỗi run tạo một folder riêng:

experiments/benchmark_runs/20260613_153012_quick_main/
    config.json
    metadata.json
    benchmark_results.csv
    benchmark_results.json
    benchmark_summary.md
    run.log
"""

import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime


def safe_name(name: str) -> str:
    result = []

    for ch in name:
        if ch.isalnum() or ch in ("-", "_"):
            result.append(ch)
        else:
            result.append("_")

    return "".join(result)


def get_git_commit():
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return completed.stdout.strip()
    except Exception:
        return None


def create_run_dir(output_root: str, experiment_name: str):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = f"{timestamp}_{safe_name(experiment_name)}"

    run_dir = os.path.join(output_root, folder_name)
    os.makedirs(run_dir, exist_ok=False)

    return run_dir, folder_name


def copy_config_to_run_dir(config_path: str, run_dir: str):
    dest = os.path.join(run_dir, "config.json")
    shutil.copyfile(config_path, dest)
    return dest


def write_metadata(run_dir: str, config_path: str, experiment_name: str, description: str):
    metadata = {
        "experiment_name": experiment_name,
        "description": description,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "config_path": config_path,
        "python_version": sys.version,
        "platform": platform.platform(),
        "git_commit": get_git_commit(),
    }

    output_file = os.path.join(run_dir, "metadata.json")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    return output_file


def update_latest_run_file(output_root: str, run_dir: str):
    os.makedirs(output_root, exist_ok=True)

    latest_file = os.path.join(output_root, "latest_run.txt")

    with open(latest_file, "w", encoding="utf-8") as f:
        f.write(run_dir)

    return latest_file


def make_run_log(run_dir: str):
    log_file = os.path.join(run_dir, "run.log")

    with open(log_file, "w", encoding="utf-8") as f:
        f.write("Benchmark run log\n")
        f.write("=================\n\n")

    return log_file


def append_log(log_file: str, message: str):
    print(message)

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(message + "\n")