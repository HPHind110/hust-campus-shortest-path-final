# Báo cáo Kiểm thử Hiệu năng (Performance Test Report)

## Mục tiêu

Dự án có hai mức benchmark:

1. **Benchmark đơn giản** trong production CLI để kiểm tra nhanh implementation Dijkstra dùng `heapq`.
2. **Benchmark nâng cao** tách riêng để so sánh lựa chọn cấu trúc dữ liệu và tạo số liệu cho báo cáo.

Benchmark không nhằm chứng minh Dijkstra là thuật toán đường đi ngắn tốt nhất trong mọi trường hợp. Mục tiêu là giải thích và kiểm chứng các lựa chọn trong phạm vi Dijkstra:

- Adjacency list so với adjacency matrix.
- Naive extract-min so với heap-based Dijkstra.
- Custom heap phục vụ giải thích DSA so với `heapq` dùng trong production.

## Benchmark đơn giản

Kiểm tra nhanh trên dữ liệu HUST:

```bash
python main.py --test
```

Kiểm tra trên đồ thị ngẫu nhiên liên thông:

```bash
python main.py --benchmark --nodes 1000 --edges 4000 --seed 42 --runs 5
```

Hai lệnh này dùng `src/performance.py` và thuật toán production trong `src/dijkstra.py`. Chúng báo cáo thời gian chạy cơ bản, không so sánh nhiều representation hoặc nhiều phiên bản Dijkstra.

Production dùng `heapq` với lazy insertion: một node có thể được push nhiều lần, và stale record bị bỏ qua khi `current_distance > distances[current_id]`.

## Benchmark nâng cao

Runner nâng cao nằm trong benchmark path riêng:

```bash
python -m src.benchmark.run_experiment --config configs/benchmark/smoke.json
```

Runner đọc config JSON, tạo hoặc nạp dataset, chạy nhiều thuật toán trên cùng các cặp truy vấn, kiểm tra tính đúng đắn và xuất kết quả vào:

```text
experiments/benchmark_runs/<timestamp>_<experiment_name>/
```

Các config nguồn nằm trong `configs/benchmark/`. Biến thể custom binary heap có `decrease_key` chỉ thuộc benchmark/phụ lục; production vẫn dùng `src/dijkstra.py` với `heapq`.

Các mức chạy được dùng theo mục đích:

- `smoke.json`: kiểm tra nhanh runner và tính đúng đắn, không dùng để kết luận hiệu năng.
- `quick_main.json`: benchmark chính quy mô nhỏ.
- `full_report.json`: số liệu chính cho báo cáo; không chạy Fibonacci Heap.
- `appendix_all_algorithms.json`: chạy toàn bộ biến thể học thuật, gồm Fibonacci Heap, cho phụ lục.

Mỗi run có thể chứa:

- `config.json`: bản sao config đã dùng.
- `metadata.json`: môi trường Python, hệ điều hành và commit.
- `benchmark_results.csv`: dữ liệu dạng bảng.
- `benchmark_results.json`: dữ liệu chi tiết.
- `benchmark_summary.md`: bảng tổng hợp phục vụ báo cáo.
- `run.log`: log quá trình chạy.

Các output này được sinh tự động và không nên commit toàn bộ vào Git. Khi viết báo cáo, chỉ trích dẫn số liệu hoặc bảng tổng hợp cần thiết.

## Tạo biểu đồ từ kết quả

Sau khi chạy benchmark, dùng run directory vừa tạo:

```bash
python -m src.benchmark.plot_results --run-dir experiments/benchmark_runs/<run_id>
```

Script đọc `benchmark_results.csv` và lưu PNG trong `<run_id>/figures/`.

Sáu biểu đồ chính được dùng để so sánh graph representation, bốn biến thể Dijkstra chính, thời gian dựng graph và số ô của adjacency matrix. Hai biểu đồ `dijkstra_all_variants_sparse.png` và `dijkstra_all_variants_grid.png` chỉ phục vụ phụ lục và chỉ được tạo khi run có dữ liệu Fibonacci Heap.

Vì `full_report.json` không chạy Fibonacci Heap, tạo biểu đồ từ full-report sẽ sinh sáu biểu đồ chính và in `Skip` cho hai biểu đồ phụ lục. Để tạo hai biểu đồ này, chạy:

```bash
python -m src.benchmark.run_experiment --config configs/benchmark/appendix_all_algorithms.json
python -m src.benchmark.plot_results --run-dir experiments/benchmark_runs/<appendix_run_id>
```

## Đọc kết quả

Các chỉ số chính gồm:

- `runtime_ms`: thời gian chạy thuật toán, không gồm thời gian dựng graph.
- `build_time_ms`: thời gian dựng graph representation.
- `memory_peak_mb`: peak memory khi chạy thuật toán.
- `graph_memory_peak_mb`: peak memory khi dựng graph.
- `visited_count`, `relax_attempts`, `push_count`, `stale_skip_count`: số phép toán quan trọng.
- `V`, `E`, `density`, `matrix_cells`: đặc điểm dataset và representation.

Thời gian benchmark phụ thuộc máy, phiên bản Python và tiến trình nền. Nên ưu tiên median, chạy nhiều trial và chỉ so sánh các thuật toán trên cùng dataset, representation và query.

Đối với biểu đồ sparse random graph, script chỉ lấy dataset có `_E5V` trong tên để không gộp các mật độ cạnh khác nhau tại cùng một giá trị `V`.

Chi tiết cách chạy và ý nghĩa config nằm trong [benchmark.md](benchmark.md). Các phiên bản thuật toán được mô tả trong [dijkstra_variants.md](dijkstra_variants.md).
