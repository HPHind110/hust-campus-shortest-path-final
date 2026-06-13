# Tìm đường đi ngắn nhất trong khuôn viên HUST
Chương trình Python tìm đường đi ngắn nhất giữa các tòa nhà, cổng và địa điểm trong khuôn viên Đại học Bách khoa Hà Nội bằng thuật toán Dijkstra. Hỗ trợ cả giao diện dòng lệnh (CLI) và giao diện web tương tác trên ảnh bản đồ HUST.

## Tính năng
- Cài đặt thủ công thuật toán Dijkstra với `heapq` (min-heap).
- Biểu diễn đồ thị bằng danh sách kề (adjacency list).
- Tìm kiếm theo mã địa điểm (ví dụ `NORTH_GATE`) hoặc tên hiển thị (ví dụ `Thư viện Tạ Quang Bửu`).
- Giao diện web tương tác: click chọn điểm trên ảnh bản đồ trường và hiển thị đường đi.
- Vẽ đường đi bằng matplotlib và lưu ra file ảnh.
- Kiểm tra hiệu năng trên cả bản đồ HUST và đồ thị ngẫu nhiên kích thước lớn.
- Benchmark nâng cao để so sánh biểu diễn đồ thị và các phiên bản Dijkstra phục vụ báo cáo.

## Cấu trúc dự án
```
hust-campus-shortest-path/
├── main.py                 # Điểm vào CLI
├── map-dhbk.jpg            # Ảnh bản đồ HUST dùng cho giao diện web
├── requirements.txt        # Các thư viện cần cài
├── src/                    # Mã nguồn production và benchmark
│   ├── models.py           # Lớp Vertex, DijkstraResult
│   ├── graph.py            # Cấu trúc đồ thị
│   ├── dijkstra.py         # Thuật toán Dijkstra
│   ├── data_io.py          # Đọc/ghi CSV
│   ├── navigator.py        # Lớp điều phối CampusNavigator
│   ├── performance.py      # Benchmark đơn giản
│   ├── visualize.py        # Vẽ đường đi với matplotlib
│   ├── algorithms/         # Các phiên bản Dijkstra dùng cho benchmark
│   ├── data_structures/    # Heap/Priority Queue thử nghiệm
│   ├── graph_representations/ # Adjacency list/matrix cho benchmark
│   └── benchmark/          # Runner và xuất báo cáo benchmark
├── web/                    # Giao diện web (Flask + Leaflet)
│   ├── app.py              # Backend Flask
│   └── templates/index.html# Frontend Leaflet
├── data/                   # Dữ liệu bản đồ
│   ├── hust_nodes.csv      # Danh sách địa điểm
│   └── hust_edges.csv      # Danh sách lối đi giữa các địa điểm
├── docs/                   # Tài liệu thuật toán và báo cáo
├── configs/benchmark/      # Cấu hình benchmark nâng cao
├── experiments/benchmark_runs/ # Kết quả benchmark được sinh tự động
├── tests/                  # Unit test
└── output/                 # Nơi lưu kết quả (ảnh, file txt)
```

## Cài đặt
Yêu cầu Python 3.9 trở lên.

```bash
pip install -r requirements.txt
```

## Sử dụng
### 1. Giao diện web (khuyến nghị)
Khởi động web server:

```bash
python web/app.py
```

Mở trình duyệt tại `http://127.0.0.1:5000` và:

- Click vào một điểm để chọn **điểm bắt đầu** (đổi màu xanh lá).
- Click điểm thứ hai để chọn **điểm kết thúc** (đổi màu đỏ) — đường đi ngắn nhất tự động vẽ trên bản đồ.
- Click vào điểm đã chọn để bỏ chọn; nhấn **Reset** để xóa toàn bộ.
- Bảng bên trái hiển thị tổng khoảng cách, số node trên đường, số node đã duyệt, thời gian chạy và đầy đủ chuỗi đường đi.

### 2. CLI — Liệt kê toàn bộ địa điểm

```bash
python main.py --list
```

### 3. CLI — Tìm đường theo mã

```bash
python main.py --start NORTH_GATE --end TQB_LIBRARY
```

### 4. CLI — Tìm đường theo tên

```bash
python main.py --start "Cổng Bắc" --end "Thư viện Tạ Quang Bửu"
```

### 5. CLI — Vẽ đường đi ra ảnh PNG

```bash
python main.py --start NORTH_GATE --end B1 --visualize
```

Ảnh sẽ được lưu vào `output/hust_shortest_path.png`.

### 6. CLI — Lưu kết quả ra file văn bản

```bash
python main.py --start NORTH_GATE --end B1 --save output/result.txt
```

### 7. CLI — Benchmark trên dữ liệu bản đồ HUST

```bash
python main.py --test
```

### 8. CLI — Benchmark trên đồ thị ngẫu nhiên

```bash
python main.py --benchmark --nodes 1000 --edges 4000
```

Có thể tùy chỉnh thêm `--seed`, `--runs` để kiểm soát tính lặp lại và số lần chạy.

Hai lệnh `python main.py --test` và `python main.py --benchmark` là benchmark đơn giản, phù hợp để kiểm tra nhanh implementation production dùng `heapq`.

## Benchmark nâng cao cho báo cáo DSA

Benchmark nâng cao dùng config để so sánh adjacency list với adjacency matrix, naive extract-min với heap, và các cấu trúc priority queue khác nhau:

```bash
python -m src.benchmark.run_experiment --config configs/benchmark/quick_main.json
```

`src.benchmark.run_experiment` là benchmark nâng cao theo config, phục vụ số liệu cho báo cáo DSA. Benchmark path này không thay thế production path; ứng dụng CLI/Web vẫn dùng `src/dijkstra.py` với `heapq`.

Kết quả được tạo trong `experiments/benchmark_runs/<timestamp>_<experiment_name>/`. Xem [Hướng dẫn benchmark nâng cao](docs/benchmark.md) và [Các phiên bản Dijkstra](docs/dijkstra_variants.md) để biết thêm chi tiết.

## Dữ liệu bản đồ

- `data/hust_nodes.csv`: mỗi dòng mô tả một địa điểm với các cột `id, name, type, x, y, description, visible`. Tọa độ `x, y` là vị trí pixel trên ảnh `map-dhbk.jpg` (904×556 px), trục y tăng từ trên xuống dưới. `visible=0` để tạo *đỉnh phụ ẩn* (ví dụ ngã ba, ngã tư) — đỉnh này tham gia vào Dijkstra nhưng không hiện marker trên UI.
- `data/hust_edges.csv`: mỗi dòng mô tả một lối đi với các cột `from, to, weight, bidirectional, waypoints`. `weight` là khoảng cách/cost ước lượng; `bidirectional=1` nghĩa là đi được hai chiều. `waypoints` (tuỳ chọn) là chuỗi điểm trung gian theo định dạng `"x1,y1;x2,y2;..."` để bẻ cong đường vẽ trên bản đồ theo lối đi thật (cần đặt trong dấu nháy kép vì có dấu phẩy).

Hai cơ chế `visible=0` và `waypoints` có thể dùng kết hợp: dùng đỉnh phụ ẩn cho các ngã rẽ thật sự (nhiều con đường dùng chung), dùng `waypoints` cho các đoạn cong không có nhánh rẽ. Có thể chỉnh sửa hai file CSV để bổ sung địa điểm mới hoặc điều chỉnh sơ đồ kết nối — chương trình sẽ tự động dùng dữ liệu mới ở lần chạy kế tiếp.

## Tài liệu

Thông tin chi tiết về thuật toán và đánh giá hiệu năng nằm trong thư mục `docs/`:

- [Mã giả thuật toán](docs/pseudocode.md)
- [Phân tích độ phức tạp](docs/complexity.md)
- [Giải thích cấu trúc dữ liệu](docs/data_structure_explanation.md)
- [Kết quả kiểm tra hiệu năng](docs/performance_test.md)
- [Hướng dẫn benchmark nâng cao](docs/benchmark.md)
- [Các phiên bản Dijkstra dùng cho benchmark](docs/dijkstra_variants.md)
- [Báo cáo kỹ thuật đầy đủ](docs/technical_report_vn.md)
