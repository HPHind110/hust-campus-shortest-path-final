"""
graph_generator.py

Sinh hoặc load các dataset graph dùng cho benchmark Dijkstra.

Các loại dataset:
    1. HUST graph thật
    2. Sparse random graph
    3. Grid graph
    4. Dense graph nhỏ

File này không sửa src/graph.py.
Nó chỉ tạo graph theo representation được chọn:
    - adjacency_list
    - adjacency_matrix
"""

import random
from typing import Tuple

from src.data_io import load_data
from src.graph_representations.adjacency_list_graph import AdjacencyListGraph
from src.graph_representations.adjacency_matrix_graph import AdjacencyMatrixGraph


def normalize_representation(representation: str) -> str:
    name = representation.lower()

    if name in ("list", "adjacency_list"):
        return "adjacency_list"

    if name in ("matrix", "adjacency_matrix"):
        return "adjacency_matrix"

    raise ValueError(f"Unknown graph representation: {representation}")


def create_graph(representation: str):
    representation = normalize_representation(representation)

    if representation == "adjacency_list":
        return AdjacencyListGraph()

    if representation == "adjacency_matrix":
        return AdjacencyMatrixGraph()

    raise ValueError(f"Unknown graph representation: {representation}")


def convert_repo_graph(repo_graph, representation: str):
    """
    Convert Graph production của repo sang graph benchmark.
    """
    representation = normalize_representation(representation)

    if representation == "adjacency_list":
        return AdjacencyListGraph.from_repo_graph(repo_graph)

    if representation == "adjacency_matrix":
        return AdjacencyMatrixGraph.from_repo_graph(repo_graph)

    raise ValueError(f"Unknown representation: {representation}")


def load_hust_graph(
    nodes_file: str = "data/hust_nodes.csv",
    edges_file: str = "data/hust_edges.csv",
    representation: str = "adjacency_list",
):
    """
    Load HUST graph thật từ CSV của repo.

    data_io.load_data(...) trả về Graph production.
    Sau đó convert sang graph benchmark để chạy cùng interface.
    """
    repo_graph = load_data(nodes_file, edges_file)

    if repo_graph is None:
        raise FileNotFoundError("Cannot load HUST graph from CSV files.")

    return convert_repo_graph(repo_graph, representation)


def add_vertices(graph, n: int, prefix: str = "v"):
    for i in range(n):
        graph.add_vertex(f"{prefix}{i}")


def random_weight(rng: random.Random, weight_range: Tuple[int, int]) -> int:
    low, high = weight_range
    return rng.randint(low, high)


def generate_sparse_random_graph(
    num_vertices: int,
    edge_factor: int = 5,
    representation: str = "adjacency_list",
    seed: int = 42,
    weight_range: Tuple[int, int] = (1, 100),
    bidirectional: bool = True,
):
    """
    Sparse random graph.

    Mục tiêu:
        E logic xấp xỉ edge_factor * V.

    Để graph chắc chắn liên thông:
        nối chuỗi v0 - v1 - ... - v(n-1) trước.
    """
    if num_vertices <= 0:
        raise ValueError("num_vertices must be positive.")

    rng = random.Random(seed)
    graph = create_graph(representation)
    add_vertices(graph, num_vertices)

    used_edges = set()

    def edge_key(a, b):
        if bidirectional:
            return tuple(sorted((a, b)))
        return (a, b)

    def add_unique_edge(a, b):
        if a == b:
            return False

        key = edge_key(a, b)

        if key in used_edges:
            return False

        used_edges.add(key)
        graph.add_edge(a, b, random_weight(rng, weight_range), bidirectional=bidirectional)
        return True

    # Đảm bảo liên thông bằng chain.
    for i in range(num_vertices - 1):
        add_unique_edge(f"v{i}", f"v{i + 1}")

    target_edges = max(num_vertices - 1, edge_factor * num_vertices)

    max_possible = num_vertices * (num_vertices - 1)
    if bidirectional:
        max_possible //= 2

    target_edges = min(target_edges, max_possible)

    attempts = 0
    max_attempts = target_edges * 30 + 100

    while len(used_edges) < target_edges and attempts < max_attempts:
        a = f"v{rng.randrange(num_vertices)}"
        b = f"v{rng.randrange(num_vertices)}"
        add_unique_edge(a, b)
        attempts += 1

    return graph


def generate_grid_graph(
    rows: int,
    cols: int,
    representation: str = "adjacency_list",
    seed: int = 42,
    weight_range: Tuple[int, int] = (1, 20),
    bidirectional: bool = True,
):
    """
    Grid graph mô phỏng mạng đường đi tự nhiên hơn random graph.

    Node:
        r0_c0, r0_c1, ...

    Cạnh:
        nối sang phải và nối xuống dưới.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError("rows and cols must be positive.")

    rng = random.Random(seed)
    graph = create_graph(representation)

    for r in range(rows):
        for c in range(cols):
            graph.add_vertex(f"r{r}_c{c}")

    for r in range(rows):
        for c in range(cols):
            u = f"r{r}_c{c}"

            if c + 1 < cols:
                v = f"r{r}_c{c + 1}"
                graph.add_edge(u, v, random_weight(rng, weight_range), bidirectional=bidirectional)

            if r + 1 < rows:
                v = f"r{r + 1}_c{c}"
                graph.add_edge(u, v, random_weight(rng, weight_range), bidirectional=bidirectional)

    return graph


def generate_dense_graph(
    num_vertices: int,
    density: float = 0.2,
    representation: str = "adjacency_list",
    seed: int = 42,
    weight_range: Tuple[int, int] = (1, 100),
    bidirectional: bool = True,
):
    """
    Dense graph nhỏ.

    Dùng để cho thấy adjacency matrix có ngữ cảnh riêng,
    nhưng không phải lựa chọn chính cho campus graph thưa.
    """
    if num_vertices <= 0:
        raise ValueError("num_vertices must be positive.")

    if not (0 < density <= 1):
        raise ValueError("density must be in (0, 1].")

    rng = random.Random(seed)
    graph = create_graph(representation)
    add_vertices(graph, num_vertices)

    all_pairs = []

    if bidirectional:
        for i in range(num_vertices):
            for j in range(i + 1, num_vertices):
                all_pairs.append((f"v{i}", f"v{j}"))
    else:
        for i in range(num_vertices):
            for j in range(num_vertices):
                if i != j:
                    all_pairs.append((f"v{i}", f"v{j}"))

    rng.shuffle(all_pairs)

    target_edges = int(len(all_pairs) * density)
    target_edges = max(target_edges, num_vertices - 1)

    used_edges = set()

    def edge_key(a, b):
        if bidirectional:
            return tuple(sorted((a, b)))
        return (a, b)

    # Chain trước để tránh graph bị rời rạc.
    for i in range(num_vertices - 1):
        a = f"v{i}"
        b = f"v{i + 1}"
        used_edges.add(edge_key(a, b))
        graph.add_edge(a, b, random_weight(rng, weight_range), bidirectional=bidirectional)

    for a, b in all_pairs:
        if len(used_edges) >= target_edges:
            break

        key = edge_key(a, b)

        if key in used_edges:
            continue

        used_edges.add(key)
        graph.add_edge(a, b, random_weight(rng, weight_range), bidirectional=bidirectional)

    return graph


def get_vertices(graph):
    if hasattr(graph, "get_vertices"):
        return list(graph.get_vertices())

    if hasattr(graph, "vertices"):
        return list(graph.vertices.keys())

    return list(graph.keys())


def choose_query_pairs(graph, strategy: str = "fixed_far_and_random", query_count: int = 5, seed: int = 42):
    """
    Sinh nhiều cặp start/end cho cùng một graph.

    Lý do:
        benchmark một cặp duy nhất dễ bị lệch.
    """
    vertices = get_vertices(graph)

    if len(vertices) < 2:
        raise ValueError("Graph must have at least 2 vertices.")

    if query_count <= 0:
        raise ValueError("query_count must be positive.")

    rng = random.Random(seed)
    pairs = []

    if strategy == "fixed_far_and_random":
        pairs.append((vertices[0], vertices[-1]))

        while len(pairs) < query_count:
            start = rng.choice(vertices)
            end = rng.choice(vertices)

            if start != end:
                pairs.append((start, end))

        return pairs

    if strategy == "random":
        while len(pairs) < query_count:
            start = rng.choice(vertices)
            end = rng.choice(vertices)

            if start != end:
                pairs.append((start, end))

        return pairs

    raise ValueError(f"Unknown query strategy: {strategy}")