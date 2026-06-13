# Giải thích cấu trúc dữ liệu

## 1. Production graph: Adjacency List

Bản đồ HUST production được lưu bằng danh sách kề:

- `graph.vertices`: ánh xạ `vertex_id -> Vertex`, dùng để lưu metadata địa điểm.
- `graph.adjacency_list`: ánh xạ `vertex_id -> [(neighbor_id, weight), ...]`.
- `graph.edge_waypoints`: dữ liệu hình học tùy chọn để web vẽ đường; Dijkstra không sử dụng.

Campus graph là đồ thị thưa, vì vậy adjacency list dùng bộ nhớ `O(V + E)` và phù hợp hơn adjacency matrix `O(V²)`.

## 2. Production Priority Queue: `heapq`

Production Dijkstra trong `src/dijkstra.py` dùng Python `heapq` với lazy insertion.

Khi `distances[neighbor_id]` giảm, chương trình push một bản ghi mới vào heap. Nó không thực hiện `decrease_key` và không sửa bản ghi cũ. Do đó, cùng một node có thể nằm trong heap nhiều lần.

Khi một stale record được pop, chương trình bỏ qua bằng điều kiện:

```python
if current_distance > distances[current_id]:
    continue
```

Cách này đơn giản và ổn định cho production Python.

## 3. Các dictionary hỗ trợ Dijkstra

- `distances`: `vertex_id -> khoảng cách ngắn nhất hiện biết`.
- `parents`: `vertex_id -> đỉnh trước đó`, dùng để dựng lại path.
- `visited_nodes`: tập các đỉnh đã được pop với khoảng cách hợp lệ.

Dictionary và set cung cấp tra cứu trung bình `O(1)`, phù hợp cho bước relax cạnh.

## 4. Cấu trúc dữ liệu benchmark

Benchmark nâng cao có các representation và priority queue riêng trong:

- `src/graph_representations/`: adjacency list và adjacency matrix dùng cho so sánh.
- `src/data_structures/`: slow priority queue, custom binary heap, simple min-heap và Fibonacci heap.
- `src/algorithms/`: các biến thể Dijkstra dùng các cấu trúc trên.

Custom binary heap có thao tác `decrease_key`, nhưng chỉ phục vụ benchmark/phụ lục DSA. Web, CLI tìm đường và production navigator vẫn dùng `src/dijkstra.py` với `heapq`.
