"""
adjacency_list_graph.py

Phiên bản Graph dùng Danh sách kề (Adjacency List).

Mục đích:
    - Dùng cho benchmark / thí nghiệm DSA.
    - Không thay thế file src/graph.py hiện tại của repo.
    - Cố tình giữ API gần giống Graph hiện tại:
        + graph.vertices
        + graph.addVertex(...)
        + graph.addEdge(...)
        + graph.getNeighbors(...)

Vì sao cần file này?
    Để benchmark công bằng với adjacency matrix, ta tách riêng một bản graph representation đơn giản, dễ đo, dễ đọc.

Ý tưởng lưu trữ:
    adjacency_list[u] = [(v1, weight1), (v2, weight2), ...]

Ví dụ:
    A --4-- B
    A --2-- C

    adjacency_list = {
        "A": [("B", 4), ("C", 2)],
        "B": [("A", 4)],
        "C": [("A", 2)]
    }

Độ phức tạp:
    - Lấy danh sách hàng xóm của u:
        O(1) trung bình để truy cập dict[u]
    - Duyệt hàng xóm của u:
        O(deg(u))
    - Tổng duyệt cạnh trong Dijkstra:
        O(E)

Ghi chú về edge_count:
    - edge_count:
        đếm số cạnh logic được thêm bằng addEdge().
        Nếu addEdge(A, B, bidirectional=True), vẫn tính là 1 cạnh logic.

    - directed_edge_count:
        đếm số cạnh có hướng thật sự được lưu trong adjacency_list.
        Nếu addEdge(A, B, bidirectional=True), adjacency_list lưu A->B và B->A, nên directed_edge_count tăng 2.

    Trong benchmark Dijkstra, directed_edge_count thường sát với số lần cạnh có thể bị duyệt hơn.
"""


class AdjacencyListGraph:
    def __init__(self):
        # vertices:
        #   key   = vertex_id
        #   value = Vertex object hoặc chính vertex_id nếu benchmark tạo node đơn giản
        #
        # Dijkstra trong repo hiện tại chỉ cần duyệt graph.vertices,
        # tức là chỉ cần keys của dict này.
        self.vertices = {}

        # adjacency_list:
        #   key   = source vertex id
        #   value = list các tuple (neighbor_id, weight)
        self.adjacency_list = {}

        # edge_waypoints chỉ để giữ API gần giống src/graph.py.
        # Dijkstra KHÔNG dùng cái này.
        # Web/visualize mới cần waypoints để vẽ đường cong.
        self.edge_waypoints = {}

        # Số đỉnh
        self.vertex_count = 0

        # Số cạnh logic:
        # addEdge(A, B, bidirectional=True) tính là 1.
        self.edge_count = 0

        # Số cạnh có hướng thật sự được lưu:
        # addEdge(A, B, bidirectional=True) lưu A->B và B->A, tính là 2.
        self.directed_edge_count = 0

    # ------------------------------------------------------------------
    # 1. Thêm đỉnh
    # ------------------------------------------------------------------

    def add_vertex(self, vertex_id, vertex=None):
        """
        Thêm đỉnh bằng id.

        Dùng cho benchmark khi không muốn tạo Vertex object thật.

        Ví dụ:
            g.add_vertex("A")
            g.add_vertex(0)

        vertex_id:
            id của đỉnh, có thể là str hoặc int.

        vertex:
            object đi kèm nếu có.
            Nếu không truyền, ta lưu chính vertex_id làm value.

        Độ phức tạp:
            O(1) trung bình.
        """

        if vertex_id in self.vertices:
            return

        if vertex is None:
            vertex = vertex_id

        self.vertices[vertex_id] = vertex
        self.adjacency_list[vertex_id] = []
        self.vertex_count += 1

    def addVertex(self, vertex):
        """
        Giống src/graph.py.

        Hàm này giữ lại để data_io hoặc code cũ có thể dùng được.

        Ví dụ:
            vertex = Vertex("A", "Cổng A", ...)
            g.addVertex(vertex)
        """

        self.add_vertex(vertex.id, vertex)

    # ------------------------------------------------------------------
    # 2. Thêm cạnh
    # ------------------------------------------------------------------

    def add_edge(self, source_id, dest_id, weight, bidirectional=True, waypoints=None):
        """
        Thêm cạnh vào danh sách kề.

        source_id:
            đỉnh nguồn

        dest_id:
            đỉnh đích

        weight:
            trọng số cạnh.
            Trong bài toán tìm đường, weight có thể là khoảng cách,
            thời gian, hoặc cost tổng hợp.

        bidirectional:
            Nếu True, thêm cả source -> dest và dest -> source.

        waypoints:
            Dữ liệu hình học để vẽ đường.
            Dijkstra không dùng.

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

        # Thêm cạnh có hướng source -> dest
        self.adjacency_list[source_id].append((dest_id, weight))
        self.directed_edge_count += 1

        # Nếu là đường hai chiều, thêm cạnh ngược dest -> source
        if bidirectional:
            self.adjacency_list[dest_id].append((source_id, weight))
            self.directed_edge_count += 1

        # edge_count đếm cạnh logic, nên chỉ tăng 1 lần cho một lần add_edge
        self.edge_count += 1

        # Lưu waypoints nếu có.
        # Chỉ phục vụ visualize/web, không liên quan đến Dijkstra.
        if waypoints:
            self.edge_waypoints[(source_id, dest_id)] = list(waypoints)

            if bidirectional:
                self.edge_waypoints[(dest_id, source_id)] = list(reversed(waypoints))

    def addEdge(self, source_id, dest_id, weight, bidirectional=True, waypoints=None):
        """
        Giống src/graph.py.
        """

        self.add_edge(source_id, dest_id, weight, bidirectional, waypoints)

    # ------------------------------------------------------------------
    # 3. Lấy hàng xóm
    # ------------------------------------------------------------------

    def get_neighbors(self, vertex_id):
        """
        Trả về danh sách các đỉnh kề của vertex_id.

        Return:
            [(neighbor_id, weight), ...]

        Độ phức tạp:
            - Lấy list: O(1) trung bình do dict.
            - Duyệt list bên ngoài: O(deg(vertex_id)).
        """

        return self.adjacency_list.get(vertex_id, [])

    def getNeighbors(self, vertex_id):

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
        Trả về số cạnh logic.

        Giống tinh thần src/graph.py:
            addEdge(A, B, bidirectional=True) tính là 1 cạnh logic.
        """

        return self.edge_count

    def getDirectedEdgeCount(self):
        """
        Trả về số cạnh có hướng được lưu thật sự trong adjacency_list.

        Cái này hữu ích hơn cho benchmark Dijkstra,
        vì Dijkstra duyệt từng entry trong adjacency_list.
        """

        return self.directed_edge_count

    def getEdgeWaypoints(self, source_id, dest_id):
        return self.edge_waypoints.get((source_id, dest_id), [])

    def getVertexByName(self, name):
        """
        Tìm vertex theo tên.

        Hàm này chủ yếu để giữ API gần với repo.
        Nếu benchmark dùng vertex_id đơn giản như 0, 1, 2
        thì hàm này gần như không dùng.
        """

        for vertex in self.vertices.values():
            if hasattr(vertex, "name") and vertex.name.lower() == name.lower():
                return vertex

        return None

    # ------------------------------------------------------------------
    # 5. Một vài hàm tiện cho benchmark
    # ------------------------------------------------------------------

    def get_vertices(self):
        """
        Trả về danh sách id các đỉnh.

        Dùng để các thuật toán benchmark không phụ thuộc
        trực tiếp vào graph.vertices.keys().
        """

        return list(self.vertices.keys())

    def has_edge(self, source_id, dest_id):
        """
        Kiểm tra có cạnh source -> dest không.

        Với adjacency list, phải duyệt danh sách kề của source.

        Độ phức tạp:
            O(deg(source_id))
        """

        for neighbor_id, _ in self.adjacency_list.get(source_id, []):
            if neighbor_id == dest_id:
                return True

        return False

    def get_weight(self, source_id, dest_id):
        """
        Lấy trọng số của cạnh source -> dest.

        Nếu không có cạnh, trả về None.

        Độ phức tạp:
            O(deg(source_id))
        """

        for neighbor_id, weight in self.adjacency_list.get(source_id, []):
            if neighbor_id == dest_id:
                return weight

        return None

    def degree(self, vertex_id):
        """
        Bậc ra của vertex_id trong biểu diễn adjacency list.

        Với graph vô hướng lưu hai chiều, đây tương ứng số hàng xóm.
        """

        return len(self.adjacency_list.get(vertex_id, []))

    def to_plain_dict(self):
        """
        Chuyển về dạng dict đơn giản:

            {
                u: [(v, weight), ...]
            }

        Dùng nếu muốn chạy lại mấy code notebook cũ của mày
        vốn nhận graph dạng dictionary.
        """

        result = {}

        for vertex_id in self.vertices:
            result[vertex_id] = list(self.adjacency_list.get(vertex_id, []))

        return result

    @classmethod
    def from_plain_dict(cls, graph_dict):
        """
        Tạo AdjacencyListGraph từ dict dạng notebook:

            graph = {
                "A": [("B", 4), ("C", 2)],
                "B": [("A", 4)]
            }

        Lưu ý:
            Hàm này coi mỗi tuple (u -> v) trong dict là một cạnh có hướng.
            Vì vậy directed_edge_count tăng theo đúng số tuple.
        """

        g = cls()

        # Thêm tất cả node xuất hiện ở key trước
        for u in graph_dict:
            g.add_vertex(u)

        # Có thể có node chỉ xuất hiện ở neighbor mà không có key riêng.
        for u, neighbors in graph_dict.items():
            for v, _ in neighbors:
                if v not in g.vertices:
                    g.add_vertex(v)

        # Thêm cạnh có hướng đúng như dict đã cho.
        for u, neighbors in graph_dict.items():
            for v, weight in neighbors:
                g.add_edge(u, v, weight, bidirectional=False)

        return g

    @classmethod
    def from_repo_graph(cls, repo_graph):
        """
        Tạo AdjacencyListGraph từ Graph hiện tại trong repo.

        repo_graph:
            object có:
                - vertices
                - adjacency_list
                - edge_waypoints nếu có

        Lưu ý:
            Vì repo_graph.adjacency_list đã lưu các cạnh có hướng thật sự,
            hàm này sẽ copy từng cạnh có hướng với bidirectional=False.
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

    def __repr__(self):
        return (
            f"AdjacencyListGraph("
            f"vertices={self.vertex_count}, "
            f"logical_edges={self.edge_count}, "
            f"directed_edges={self.directed_edge_count})"
        )