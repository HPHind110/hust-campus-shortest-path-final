"""
fibonacci_heap.py

Fibonacci Heap cho Min Priority Queue.

Các thao tác lý thuyết:
    insert          O(1) amortized
    decrease_key    O(1) amortized
    extract_min     O(log n) amortized

Trong Dijkstra:
    key   = dist[vertex]
    value = vertex_id

Lưu ý:
    Fibonacci Heap khá phức tạp.
    Với Python và dataset vừa/nhỏ, heapq thường nhanh hơn.
    File này chủ yếu để phục vụ phần mở rộng/benchmark.
"""


import math


class FibNode:
    def __init__(self, key, value):
        self.key = key
        self.value = value

        self.degree = 0
        self.mark = False

        self.parent = None
        self.child = None

        # Circular doubly linked list (Danh sách liên kết kép vòng)
        self.left = self
        self.right = self

    def __repr__(self):
        return f"FibNode(key={self.key}, value={self.value})"


class FibonacciHeap:
    def __init__(self):
        self.min_node = None
        self.num_nodes = 0

    def __len__(self):
        return self.num_nodes

    def is_empty(self):
        return self.min_node is None

    def insert(self, key, value):
        """
        Thêm node mới vào root list.

        Return:
            node handle

        Dijkstra cần giữ handle này để gọi decrease_key.
        """
        node = FibNode(key, value)
        self._add_to_root_list(node)

        if self.min_node is None or node.key < self.min_node.key:
            self.min_node = node

        self.num_nodes += 1
        return node

    def find_min(self):
        """
        Trả về node nhỏ nhất nhưng không xóa.
        """
        return self.min_node

    def extract_min(self):
        """
        Lấy node có key nhỏ nhất.

        Các bước chính:
            1. Lấy z = min_node.
            2. Đưa con của z lên root list.
            3. Xóa z khỏi root list.
            4. Consolidate các cây cùng degree.
        """
        z = self.min_node

        if z is None:
            return None

        # Đưa các con của z lên root list
        if z.child is not None:
            children = list(self._iterate_list(z.child))

            for child in children:
                self._remove_from_list(child)
                self._add_to_root_list(child)
                child.parent = None
                child.mark = False

            z.child = None
            z.degree = 0

        # Xóa z khỏi root list
        if z.right == z:
            self.min_node = None
        else:
            next_root = z.right
            self._remove_from_list(z)
            self.min_node = next_root
            self._consolidate()

        self.num_nodes -= 1

        # Cô lập z để trả về, tránh bị ảnh hưởng bởi các thao tác trên root list.
        z.left = z
        z.right = z
        z.parent = None
        z.child = None
        z.mark = False

        return z.key, z.value, z

    def decrease_key(self, node, new_key):
        """
        Giảm key của node.

        Nếu node nhỏ hơn cha sau khi giảm key, cắt node lên root list.
        """
        if new_key > node.key:
            raise ValueError("new_key must be <= current key")

        node.key = new_key
        parent = node.parent

        if parent is not None and node.key < parent.key:
            self._cut(node, parent)
            self._cascading_cut(parent)

        if self.min_node is None or node.key < self.min_node.key:
            self.min_node = node

    def clear(self):
        self.min_node = None
        self.num_nodes = 0

    # ------------------------------------------------------------
    # Root list / circular list utilities
    # ------------------------------------------------------------

    def _add_to_root_list(self, node):
        """
        Thêm node vào root list.
        """
        node.parent = None

        if self.min_node is None:
            node.left = node
            node.right = node
            self.min_node = node
            return

        # Chèn node vào bên phải min_node
        node.left = self.min_node
        node.right = self.min_node.right

        self.min_node.right.left = node
        self.min_node.right = node

    def _remove_from_list(self, node):
        """
        Xóa node khỏi circular doubly linked list hiện tại.
        Sau khi xóa, node tự trỏ về chính nó.
        """
        node.left.right = node.right
        node.right.left = node.left

        node.left = node
        node.right = node

    def _iterate_list(self, start):
        """
        Duyệt circular doubly linked list bắt đầu từ start.
        """
        if start is None:
            return

        current = start

        while True:
            yield current
            current = current.right

            if current == start:
                break

    # ------------------------------------------------------------
    # Fibonacci Heap core operations
    # ------------------------------------------------------------

    def _link(self, child, parent):
        """
        Gắn child làm con của parent.

        Điều kiện:
            child.key >= parent.key
        """
        self._remove_from_list(child)

        child.parent = parent
        child.mark = False

        if parent.child is None:
            parent.child = child
            child.left = child
            child.right = child
        else:
            # Chèn child vào child list của parent
            child.left = parent.child
            child.right = parent.child.right

            parent.child.right.left = child
            parent.child.right = child

        parent.degree += 1

    def _consolidate(self):
        """
        Gom các root có cùng bậc.

        Sau extract_min, root list có thể có nhiều cây cùng bậc.
        Ta link các cây cùng bậc lại để giảm số root.
        """
        if self.min_node is None:
            return

        # Bậc tối đa xấp xỉ log_phi(n), dùng log2(n) + dư một chút cho đơn giản.
        max_degree = int(math.log2(self.num_nodes)) + 3 if self.num_nodes > 0 else 1
        degree_table = [None] * max_degree

        roots = list(self._iterate_list(self.min_node))

        for root in roots:
            x = root
            d = x.degree

            while True:
                while d >= len(degree_table):
                    degree_table.append(None)

                if degree_table[d] is None:
                    break

                y = degree_table[d]

                if y.key < x.key:
                    x, y = y, x

                self._link(y, x)
                degree_table[d] = None
                d = x.degree

            degree_table[d] = x

        # Xây lại root list từ degree_table
        self.min_node = None

        for node in degree_table:
            if node is None:
                continue

            node.left = node
            node.right = node
            node.parent = None

            if self.min_node is None:
                self.min_node = node
            else:
                self._add_to_root_list(node)

                if node.key < self.min_node.key:
                    self.min_node = node

    def _cut(self, node, parent):
        """
        Cắt node khỏi parent và đưa node lên root list.
        """
        if node.right == node:
            parent.child = None
        else:
            if parent.child == node:
                parent.child = node.right

            self._remove_from_list(node)

        parent.degree -= 1

        self._add_to_root_list(node)
        node.parent = None
        node.mark = False

    def _cascading_cut(self, node):
        """
        Cascading cut.

        Nếu node chưa mark thì mark.
        Nếu node đã mark thì cắt tiếp node khỏi cha.
        """
        parent = node.parent

        if parent is None:
            return

        if not node.mark:
            node.mark = True
        else:
            self._cut(node, parent)
            self._cascading_cut(parent)

    def __repr__(self):
        return f"FibonacciHeap(size={self.num_nodes})"