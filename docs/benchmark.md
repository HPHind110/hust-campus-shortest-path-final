# Benchmark nâng cao

Benchmark nâng cao là lớp thực nghiệm tách biệt khỏi ứng dụng production. Web app, CLI tìm đường và `CampusNavigator` tiếp tục dùng `src/dijkstra.py` với `heapq`; chúng không dùng các thuật toán trong `src/algorithms/`.

## Mục tiêu

Benchmark phục vụ báo cáo môn Cấu trúc dữ liệu và Giải thuật:

- So sánh adjacency list và adjacency matrix.
- So sánh naive extract-min và heap-based Dijkstra.
- Minh họa custom heap cho phần giải thích DSA.
- Giải thích vì sao production ưu tiên `heapq` đơn giản và ổn định.

Benchmark không dùng để khẳng định Dijkstra tốt hơn mọi thuật toán đường đi ngắn khác.

## Cách chạy

Chạy smoke test nhỏ để kiểm tra runner, import và tính đúng đắn:

```bash
python -m src.benchmark.run_experiment --config configs/benchmark/smoke.json
```

Chạy benchmark chính quy mô nhỏ:

```bash
python -m src.benchmark.run_experiment --config configs/benchmark/quick_main.json
```

Chạy bộ số liệu đầy đủ cho báo cáo:

```bash
python -m src.benchmark.run_experiment --config configs/benchmark/full_report.json
```

Các config khác:

- `graph_representation_only.json`: tập trung so sánh adjacency list và matrix bằng `heapq`.
- `appendix_all_algorithms.json`: chạy toàn bộ biến thể, gồm Fibonacci Heap, để tạo số liệu phụ lục.

`full_report.json`, `quick_main.json` và `smoke.json` không chạy Fibonacci Heap. Fibonacci Heap chỉ thuộc benchmark phụ lục và bị giới hạn bởi `skip_rules.max_vertices_for_fibonacci`.

## Luồng thực nghiệm

```text
configs/benchmark/*.json
    → src/benchmark/run_experiment.py
    → src/algorithms/
    → src/data_structures/
    → src/graph_representations/
    → experiments/benchmark_runs/
```

Runner hỗ trợ dữ liệu HUST, sparse random graph, grid graph và dense graph nhỏ. Cùng một graph case và query được dùng cho các thuật toán được chọn để kiểm tra kết quả và so sánh công bằng hơn.

## Cấu hình chính

- `seed`: giúp tái lập graph và query.
- `trials`: số lần đo mỗi thuật toán trên mỗi query.
- `query`: chiến lược và số cặp start/end.
- `algorithms`: danh sách biến thể Dijkstra cần chạy.
- `datasets`: loại, kích thước và representation của graph.
- `skip_rules`: giới hạn cho thuật toán chậm, Fibonacci heap và adjacency matrix.

Adjacency matrix dùng bộ nhớ `O(V²)`, vì vậy runner bỏ qua representation này trước khi build nếu `V` vượt `max_vertices_for_matrix` đối với graph sinh tự động.

## Output

Mỗi lần chạy tạo một thư mục riêng trong `experiments/benchmark_runs/` gồm raw results, summary, metadata và log. Thư mục này là generated output; không nên commit toàn bộ các run.

Khi đưa số liệu vào báo cáo:

1. Ghi rõ config, seed, số trial và môi trường chạy.
2. So sánh median runtime trên cùng dataset và query.
3. Phân biệt thời gian dựng graph với thời gian chạy Dijkstra.
4. Không diễn giải tọa độ HUST là tọa độ GPS chính xác; chúng là tọa độ pixel trên ảnh bản đồ.

## Tạo biểu đồ

Sau khi benchmark hoàn tất, tạo biểu đồ từ `benchmark_results.csv` của run:

```bash
python -m src.benchmark.plot_results --run-dir experiments/benchmark_runs/<run_id>
```

Các hình được lưu trong:

```text
experiments/benchmark_runs/<run_id>/figures/
```

Sáu biểu đồ chính:

- `graph_representation_runtime_sparse.png`: runtime của adjacency list và adjacency matrix trên sparse random graph.
- `graph_representation_runtime_grid.png`: runtime của adjacency list và adjacency matrix trên grid graph.
- `dijkstra_variants_sparse.png`: bốn biến thể chính trên sparse random graph.
- `dijkstra_variants_grid.png`: bốn biến thể chính trên grid graph.
- `graph_build_time_sparse.png`: thời gian dựng adjacency list và adjacency matrix.
- `matrix_cells.png`: số ô của adjacency matrix theo `V`.

Hai biểu đồ phụ lục:

- `dijkstra_all_variants_sparse.png`
- `dijkstra_all_variants_grid.png`

Biểu đồ chính `dijkstra_variants_*.png` chỉ gồm `dijkstra_naive`, `dijkstra_binary_heap`, `dijkstra_lazy_heap` và `dijkstra_heapq`. Fibonacci Heap không được đưa vào biểu đồ chính.

Hai biểu đồ `dijkstra_all_variants_*.png` dùng toàn bộ biến thể học thuật, gồm Fibonacci Heap. Chúng chỉ được tạo khi run có dữ liệu `dijkstra_fibonacci_heap`; nếu không, script in thông báo `Skip ...: no Fibonacci Heap data`.

Đối với sparse random graph, script chỉ dùng dataset có `_E5V` trong `dataset_name`. Bộ lọc này tránh gộp các graph có `E = 3V`, `E = 5V` và `E = 10V` vào cùng một điểm trên biểu đồ.
