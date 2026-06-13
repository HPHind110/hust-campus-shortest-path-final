"""
adjacency_matrix_graph.py

Phiên bản Graph dùng Ma trận kề (Adjacency Matrix).

Mục đích:
    - Dùng để benchmark / so sánh với adjacency list.
    - Không dùng cho production web.
    - Không thay thế src/graph.py hiện tại.

Ý tưởng lưu trữ:
    matrix[i][j] = weight nếu có cạnh i -> j
    matrix[i][j] = None nếu không có cạnh i -> j

Vì node_id trong bài toán là string như "C1", "TQB_LIBRARY",
ma trận không thể dùng trực tiếp node_id làm index.
Ta cần thêm 2 cấu trúc:

    vertex_ids:
        list lưu id theo index.
        Ví dụ:
            vertex_ids[0] = "A"
            vertex_ids[1] = "B"

    index:
        dict ánh xạ vertex_id -> chỉ số trong matrix.
        Ví dụ:
            index["A"] = 0
            index["B"] = 1

Ví dụ:
    vertex_ids = ["A", "B", "C"]

    matrix =
        [
            [None, 4,    2   ],
            [4,    None, 1   ],
            [2,    1,    None]
        ]

Độ phức tạp:
    - Kiểm tra cạnh u -> v:
        O(1), sau khi lấy index[u], index[v].

    - Lấy danh sách hàng xóm của u:
        Phải quét cả một hàng dài V.
        O(V)

    - Bộ nhớ:
        O(V^2)

Kết luận kỳ vọng khi benchmark:
    Với campus graph là đồ thị thưa, adjacency matrix thường lãng phí bộ nhớ
    và getNeighbors(u) chậm hơn adjacency list.
"""


class AdjacencyMatrixGraph:
    def __init__(self):
        # vertices:
        #   key   = vertex_id
        #   value = Vertex object hoặc chính vertex_id nếu benchmark tạo node đơn giản
        self.vertices = {}

        # vertex_ids[index] = vertex_id
        # Dùng để đổi từ chỉ số ma trận về id đỉnh.
        self.vertex_ids = []

        # index[vertex_id] = index trong matrix
        # Dùng để đổi từ id đỉnh sang chỉ số ma trận.
        self.index = {}

        # matrix[i][j] = weight nếu có cạnh i -> j
        # matrix[i][j] = None nếu không có cạnh
        self.matrix = []

        # Giữ API gần src/graph.py.
        # Dijkstra không dùng waypoints.
        self.edge_waypoints = {}

        self.vertex_count = 0

        # Số cạnh logic:
        # addEdge(A, B, bidirectional=True) tính là 1.
        self.edge_count = 0

        # Số cạnh có hướng thật sự trong ma trận:
        # addEdge(A, B, bidirectional=True) có A->B và B->A, tính là 2.
        self.directed_edge_count = 0

    # ------------------------------------------------------------------
    # 1. Thêm đỉnh
    # ------------------------------------------------------------------

    def add_vertex(self, vertex_id, vertex=None):
        """
        Thêm đỉnh vào graph ma trận.

        Khi thêm một đỉnh mới, ma trận phải mở rộng:
            - Mỗi hàng cũ thêm 1 cột None.
            - Thêm một hàng mới toàn None.

        Nếu đang có V đỉnh, thêm một đỉnh tốn O(V).

        Đây là một nhược điểm của adjacency matrix nếu graph thay đổi động.
        Nhưng trong bài này, graph thường được dựng một lần từ CSV, nên chi phí này chủ yếu nằm ở build graph.
        """

        if vertex_id in self.vertices:
            return

        if vertex is None:
            vertex = vertex_id

        # Gán index mới cho vertex_id
        new_index = self.vertex_count
        self.index[vertex_id] = new_index
        self.vertex_ids.append(vertex_id)
        self.vertices[vertex_id] = vertex

        # Mỗi hàng cũ thêm một cột None
        for row in self.matrix:
            row.append(None)

        # Thêm hàng mới gồm vertex_count + 1 phần tử None
        new_row = [None] * (self.vertex_count + 1)
        self.matrix.append(new_row)

        self.vertex_count += 1

    def addVertex(self, vertex):
        """
        API giống src/graph.py.
        """

        self.add_vertex(vertex.id, vertex)

    # ------------------------------------------------------------------
    # 2. Thêm cạnh
    # ------------------------------------------------------------------

    def _set_directed_edge(self, source_id, dest_id, weight):
        """
        Gán cạnh có hướng source -> dest vào ma trận.

        Return:
            True nếu đây là cạnh mới.
            False nếu cạnh đã tồn tại và chỉ bị cập nhật weight.

        Vì benchmark nên hạn chế cạnh trùng.
        Nhưng nếu lỡ thêm trùng, ta chọn weight nhỏ hơn để ổn định hơn.

        Ví dụ:
            Đã có A -> B = 10.
            Thêm A -> B = 7.
            Ta giữ 7 vì đây là cạnh tốt hơn.

        Cách này giúp graph không phình cạnh trùng như adjacency list.
        """

        i = self.index[source_id]
        j = self.index[dest_id]

        old_weight = self.matrix[i][j]

        if old_weight is None:
            self.matrix[i][j] = weight
            self.directed_edge_count += 1
            return True

        # Nếu cạnh đã tồn tại, giữ weight nhỏ hơn.
        # Đây là lựa chọn phục vụ benchmark, không nhất thiết giống production Graph.
        if weight < old_weight:
            self.matrix[i][j] = weight

        return False

    def add_edge(self, source_id, dest_id, weight, bidirectional=True, waypoints=None):
        """
        Thêm cạnh vào ma trận kề.

        Vì Dijkstra yêu cầu trọng số không âm,
        ta chặn weight < 0 ngay tại Graph.
        """

        if weight < 0:
            raise ValueError(
                f"Edge weight cannot be negative: {source_id} -> {dest_id}, weight={weight}"
            )

        if source_id not in self.vertices:
            raise ValueError(f"Source vertex '{source_id}' does not exist.")

        if dest_id not in self.vertices:
            raise ValueError(f"Destination vertex '{dest_id}' does not exist.")

        # Một lần add_edge tương ứng một cạnh logic.
        self.edge_count += 1

        # source -> dest
        self._set_directed_edge(source_id, dest_id, weight)

        # dest -> source nếu là cạnh hai chiều
        if bidirectional:
            self._set_directed_edge(dest_id, source_id, weight)

        # Lưu waypoints nếu có.
        # Dijkstra không dùng.
        if waypoints:
            self.edge_waypoints[(source_id, dest_id)] = list(waypoints)

            if bidirectional:
                self.edge_waypoints[(dest_id, source_id)] = list(reversed(waypoints))

    def addEdge(self, source_id, dest_id, weight, bidirectional=True, waypoints=None):
        """
        API giống src/graph.py.
        """

        self.add_edge(source_id, dest_id, weight, bidirectional, waypoints)

    # ------------------------------------------------------------------
    # 3. Lấy hàng xóm
    # ------------------------------------------------------------------

    def get_neighbors(self, vertex_id):
        """
        Trả về danh sách hàng xóm của vertex_id.

        Với adjacency matrix, để tìm hàng xóm của u,
        ta phải quét toàn bộ hàng matrix[index[u]].

        Độ phức tạp:
            O(V)

        Đây chính là điểm benchmark cần làm rõ:
            Dijkstra dùng getNeighbors(u) rất nhiều lần.
            Nếu getNeighbors(u) = O(V), graph thưa sẽ bị lãng phí.
        """

        if vertex_id not in self.index:
            return []

        i = self.index[vertex_id]
        row = self.matrix[i]

        neighbors = []

        # Quét cả hàng dài V
        for j, weight in enumerate(row):
            if weight is not None:
                neighbor_id = self.vertex_ids[j]
                neighbors.append((neighbor_id, weight))

        return neighbors

    def getNeighbors(self, vertex_id):
        """
        API giống src/graph.py.
        """

        return self.get_neighbors(vertex_id)

    # ------------------------------------------------------------------
    # 4. Lấy thông tin vertex / edge
    # ------------------------------------------------------------------

    def getVertex(self, vertex_id):
        return self.vertices.get(vertex_id)

    def getVertexCount(self):
        return self.vertex_count

    def getEdgeCount(self):
        """
        Số cạnh logic.
        """

        return self.edge_count

    def getDirectedEdgeCount(self):
        """
        Số cạnh có hướng thật sự trong ma trận.
        """

        return self.directed_edge_count

    def getEdgeWaypoints(self, source_id, dest_id):
        return self.edge_waypoints.get((source_id, dest_id), [])

    def getVertexByName(self, name):
        """
        Tìm vertex theo tên.

        Chủ yếu để giữ API gần repo.
        Với benchmark dùng node id đơn giản thì hàm này ít dùng.
        """

        for vertex in self.vertices.values():
            if hasattr(vertex, "name") and vertex.name.lower() == name.lower():
                return vertex

        return None

    # ------------------------------------------------------------------
    # 5. Hàm tiện cho benchmark
    # ------------------------------------------------------------------

    def get_vertices(self):
        return list(self.vertices.keys())

    def has_edge(self, source_id, dest_id):
        """
        Kiểm tra có cạnh source -> dest không.

        Với adjacency matrix:
            O(1)
        """

        if source_id not in self.index or dest_id not in self.index:
            return False

        i = self.index[source_id]
        j = self.index[dest_id]

        return self.matrix[i][j] is not None

    def get_weight(self, source_id, dest_id):
        """
        Lấy trọng số cạnh source -> dest.

        Nếu không có cạnh, trả về None.

        Với adjacency matrix:
            O(1)
        """

        if source_id not in self.index or dest_id not in self.index:
            return None

        i = self.index[source_id]
        j = self.index[dest_id]

        return self.matrix[i][j]

    def degree(self, vertex_id):
        """
        Bậc ra của vertex_id.

        Với adjacency matrix, vẫn phải quét cả hàng để đếm.

        Độ phức tạp:
            O(V)
        """

        if vertex_id not in self.index:
            return 0

        i = self.index[vertex_id]
        count = 0

        for weight in self.matrix[i]:
            if weight is not None:
                count += 1

        return count

    def to_plain_dict(self):
        """
        Chuyển graph ma trận về dict:

            {
                u: [(v, weight), ...]
            }

        Dùng để chạy lại code notebook cũ nếu cần.
        """

        result = {}

        for vertex_id in self.vertices:
            result[vertex_id] = self.get_neighbors(vertex_id)

        return result

    @classmethod
    def from_plain_dict(cls, graph_dict):
        """
        Tạo AdjacencyMatrixGraph từ dict dạng notebook:

            graph = {
                "A": [("B", 4), ("C", 2)],
                "B": [("A", 4)]
            }

        Lưu ý:
            Hàm này coi mỗi tuple (u -> v) là một cạnh có hướng.
        """

        g = cls()

        # Thêm tất cả node xuất hiện ở key trước
        for u in graph_dict:
            g.add_vertex(u)

        # Có thể có node chỉ xuất hiện ở neighbor
        for u, neighbors in graph_dict.items():
            for v, _ in neighbors:
                if v not in g.vertices:
                    g.add_vertex(v)

        # Thêm cạnh có hướng đúng như dict đã cho
        for u, neighbors in graph_dict.items():
            for v, weight in neighbors:
                g.add_edge(u, v, weight, bidirectional=False)

        return g

    @classmethod
    def from_repo_graph(cls, repo_graph):
        """
        Tạo AdjacencyMatrixGraph từ Graph hiện tại trong repo.

        repo_graph:
            object có:
                - vertices
                - adjacency_list
                - edge_waypoints nếu có

        Lưu ý:
            Vì repo_graph.adjacency_list đã lưu cạnh có hướng thật sự,
            hàm này copy từng cạnh với bidirectional=False.
        """

        g = cls()

        # Copy vertices
        for vertex_id, vertex in repo_graph.vertices.items():
            g.add_vertex(vertex_id, vertex)

        # Copy adjacency entries
        for source_id, neighbors in repo_graph.adjacency_list.items():
            for dest_id, weight in neighbors:
                g.add_edge(source_id, dest_id, weight, bidirectional=False)

        # Copy waypoints nếu có
        if hasattr(repo_graph, "edge_waypoints"):
            g.edge_waypoints = dict(repo_graph.edge_waypoints)

        return g

    def estimated_matrix_cells(self):
        """
        Số ô trong ma trận.

        Với V đỉnh:
            V * V ô

        Dùng để minh họa bộ nhớ O(V^2).
        """

        return self.vertex_count * self.vertex_count

    def __repr__(self):
        return (
            f"AdjacencyMatrixGraph("
            f"vertices={self.vertex_count}, "
            f"logical_edges={self.edge_count}, "
            f"directed_edges={self.directed_edge_count}, "
            f"matrix_cells={self.estimated_matrix_cells()})"
        )