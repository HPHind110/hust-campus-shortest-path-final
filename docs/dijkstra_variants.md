# Các phiên bản Dijkstra dùng cho benchmark

Production application chỉ dùng `src/dijkstra.py`, được cài bằng adjacency list và `heapq`. Các phiên bản dưới đây nằm trong `src/algorithms/` và chỉ phục vụ benchmark, giải thích cấu trúc dữ liệu và phụ lục báo cáo.

| Phiên bản | Cách chọn đỉnh nhỏ nhất | Vai trò |
| --- | --- | --- |
| `dijkstra_naive` | Quét toàn bộ đỉnh chưa thăm | Baseline `O(V² + E)` để so với heap |
| `dijkstra_frontier` | Quét danh sách frontier | Minh họa thu hẹp phạm vi extract-min |
| `dijkstra_sorted_frontier` | Giữ frontier là sorted list | Cho thấy insert/remove list vẫn tốn chi phí |
| `dijkstra_slow_pq` | Priority queue cài bằng list | Tách interface PQ khỏi cách cài đặt |
| `dijkstra_binary_heap` | Custom binary heap có `decrease_key` | Phiên bản rõ ràng để giải thích DSA |
| `dijkstra_lazy_heap` | Custom min-heap, push bản ghi mới | Minh họa lazy deletion |
| `dijkstra_heapq` | Python `heapq`, lazy deletion | Phiên bản benchmark gần production nhất |
| `dijkstra_fibonacci_heap` | Fibonacci heap có `decrease_key` | Phần mở rộng học thuật, chỉ chạy trong benchmark phụ lục |

## Quy tắc sử dụng

- Không import các biến thể benchmark vào web app hoặc production navigator.
- Không thay `src/dijkstra.py` bằng custom heap chỉ để đạt mục tiêu benchmark.
- Khi so sánh, dùng cùng graph, representation, start/end và seed.
- Luôn kiểm tra tổng khoảng cách và tính hợp lệ của path trước khi dùng số liệu thời gian.
- Dùng `full_report.json` cho kết quả chính và `appendix_all_algorithms.json` khi cần so sánh toàn bộ biến thể, gồm Fibonacci Heap.

## Ý nghĩa so sánh

Các phiên bản này giúp giải thích ba quyết định chính:

1. Campus graph thưa phù hợp với adjacency list hơn adjacency matrix.
2. Heap-based extract-min có khả năng mở rộng tốt hơn naive linear scan.
3. Custom heap hữu ích cho việc học cấu trúc dữ liệu, trong khi `heapq` phù hợp hơn cho production Python vì đơn giản và ổn định.

## Fibonacci Heap trong benchmark

Repo có implementation Fibonacci Heap tại `src/data_structures/fibonacci_heap.py` và biến thể Dijkstra tương ứng tại `src/algorithms/dijkstra_fibonacci_heap.py`.

Fibonacci Heap có `decrease_key` với độ phức tạp amortized tốt về lý thuyết. Tuy nhiên, implementation Python phức tạp và có overhead lớn, nên nó không được dùng trong production hoặc benchmark chính. Biến thể này được chạy bằng:

```bash
python -m src.benchmark.run_experiment --config configs/benchmark/appendix_all_algorithms.json
```

Runner bỏ qua Fibonacci Heap khi `V` vượt `skip_rules.max_vertices_for_fibonacci`. Khi trình bày kết quả, nên xem đây là so sánh học thuật trong phụ lục, không phải đề xuất thay thế `heapq` của production.

Biểu đồ chính `dijkstra_variants_*.png` không chứa Fibonacci Heap. Biểu đồ toàn bộ biến thể `dijkstra_all_variants_*.png` chỉ được tạo khi run có dữ liệu Fibonacci Heap.
