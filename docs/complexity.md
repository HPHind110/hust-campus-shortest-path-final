# Phân tích Độ phức tạp (Complexity Analysis)

Phân tích này áp dụng cho implementation production trong `src/dijkstra.py`, sử dụng danh sách kề và `heapq`.

## 1. Độ phức tạp thời gian

Production Dijkstra dùng `heapq` theo kiểu **lazy insertion**:

- Khi tìm được khoảng cách tốt hơn đến một đỉnh, chương trình push một bản ghi `(distance, vertex_id)` mới vào heap.
- Bản ghi cũ không bị sửa hoặc xóa ngay.
- Khi pop một bản ghi cũ, chương trình bỏ qua nếu:

```python
current_distance > distances[current_id]
```

Vì vậy, cùng một đỉnh có thể xuất hiện trong heap nhiều lần. Mỗi lần relax thành công có thể tạo một thao tác `heappush`, và các stale record có thể tạo thêm thao tác `heappop`.

- Khởi tạo `distances` và `parents`: `O(V)`.
- Duyệt danh sách kề: `O(E)`.
- Mỗi thao tác heap: `O(log V)` theo cách biểu diễn độ phức tạp chuẩn của Dijkstra.
- Tổng quát: **`O((V + E) log V)`**, thường viết gọn là **`O(E log V)`** với đồ thị liên thông.

Trong đó `V` là số đỉnh và `E` là số cạnh có hướng được Dijkstra duyệt.

## 2. Độ phức tạp không gian

- `graph.vertices`, danh sách kề và metadata: `O(V + E)`.
- `distances`, `parents`, `visited_nodes`: `O(V)`.
- Heap production có thể chứa nhiều bản ghi cho cùng một đỉnh do lazy insertion; worst-case có thể tăng tới `O(E)`.
- Tổng quát: **`O(V + E)`**.

## 3. Lựa chọn cấu trúc dữ liệu

| Thành phần | Production | Lý do |
| :--- | :--- | :--- |
| Đồ thị | `dict` adjacency list | Phù hợp đồ thị campus thưa, duyệt hàng xóm hiệu quả |
| Metadata đỉnh | `graph.vertices` | Tra cứu `vertex_id -> Vertex` trung bình `O(1)` |
| Priority Queue | Python `heapq` + lazy insertion | Đơn giản, ổn định và phù hợp production Python |
| Kết quả | `DijkstraResult` | Đóng gói path, distance và metrics cơ bản |

Benchmark/phụ lục có thêm custom binary heap hỗ trợ `decrease_key`, nhưng đó không phải implementation production.

Xem thêm [Báo cáo hiệu năng](performance_test.md) và [Các phiên bản Dijkstra](dijkstra_variants.md).
