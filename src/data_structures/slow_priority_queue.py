"""
slow_priority_queue.py

Priority Queue cài bằng list thường.

Mục đích:
    - Dùng cho bản Dijkstra mức 3.
    - Không tối ưu, nhưng giúp tách logic Dijkstra khỏi cách quản lý frontier.

Trong Dijkstra:
    node     = đỉnh
    priority = dist[node]

Các thao tác:
    insert(node, priority)
    extract_min()
    decrease_key(node, new_priority)
    contains(node)
"""


class SlowPriorityQueue:
    def __init__(self):
        # items lưu các node đang nằm trong queue.
        self.items = []

        # priority[node] = độ ưu tiên hiện tại của node.
        self.priority = {}

        # set để kiểm tra node có nằm trong queue không.
        self.in_queue = set()

    def __len__(self):
        return len(self.items)

    def is_empty(self):
        return len(self.items) == 0

    def contains(self, node):
        """
        Kiểm tra node có trong priority queue không.

        Dùng set nên trung bình O(1).
        """
        return node in self.in_queue

    def insert(self, node, priority):
        """
        Thêm node với priority cho trước.

        Nếu node đã tồn tại, ta coi như cập nhật priority bằng decrease_key.
        """
        if node in self.in_queue:
            self.decrease_key(node, priority)
            return

        self.items.append(node)
        self.priority[node] = priority
        self.in_queue.add(node)

    def extract_min(self):
        """
        Lấy ra node có priority nhỏ nhất.

        Vì dùng list thường, ta phải quét toàn bộ list để tìm min.

        Độ phức tạp:
            O(k), với k là số phần tử trong queue.
            Worst-case: O(V).
        """
        if self.is_empty():
            return None

        best_index = 0

        for i in range(1, len(self.items)):
            node_i = self.items[i]
            node_best = self.items[best_index]

            if self.priority[node_i] < self.priority[node_best]:
                best_index = i

        min_node = self.items[best_index]
        min_priority = self.priority[min_node]

        # Xóa O(1) sau khi đã biết index:
        # đổi phần tử cần xóa với phần tử cuối rồi pop.
        last_node = self.items[-1]
        self.items[best_index] = last_node
        self.items.pop()

        del self.priority[min_node]
        self.in_queue.remove(min_node)

        return min_priority, min_node

    def decrease_key(self, node, new_priority):
        """
        Giảm priority của node.

        Trong Dijkstra:
            decrease_key(v, new_dist)

        nghĩa là tìm được đường ngắn hơn đến v.
        """
        if node not in self.in_queue:
            self.insert(node, new_priority)
            return

        if new_priority < self.priority[node]:
            self.priority[node] = new_priority

    def peek_min(self):
        """
        Xem phần tử nhỏ nhất nhưng không xóa.

        Dùng để debug/benchmark.
        """
        if self.is_empty():
            return None

        best_node = self.items[0]

        for node in self.items[1:]:
            if self.priority[node] < self.priority[best_node]:
                best_node = node

        return self.priority[best_node], best_node

    def clear(self):
        self.items.clear()
        self.priority.clear()
        self.in_queue.clear()

    def __repr__(self):
        return f"SlowPriorityQueue(size={len(self.items)})"