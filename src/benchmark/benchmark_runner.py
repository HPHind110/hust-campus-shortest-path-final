"""
benchmark_runner.py

Wrapper chạy nhanh benchmark.

File chính nên dùng:
    python -m src.benchmark.run_experiment --config configs/benchmark/quick_main.json

File này giữ lại để chạy nhanh:
    python -m src.benchmark.benchmark_runner
"""

from src.benchmark.run_experiment import run_from_config


def main():
    run_from_config("configs/benchmark/quick_main.json")


if __name__ == "__main__":
    main()