"""
binary_heap_priority_queue.py

Priority Queue cài bằng Min Binary Heap, có hỗ trợ decrease_key.

Mỗi phần tử trong heap:
    (priority, node)

Trong Dijkstra:
    priority = dist[node]

Điểm quan trọng:
    position[node] = index trong heap

Nhờ đó:
    contains(node)      O(1) trung bình
    insert              O(log V)
    extract_min         O(log V)
    decrease_key        O(log V)

Bản này phù hợp để giải thích CTDL trong DSA.
Bản production Python thường dùng heapq + lazy deletion cho gọn hơn.
"""


class BinaryHeapPriorityQueue:
    def __init__(self):
        self.heap = []

        # position[node] = vị trí của node trong self.heap
        self.position = {}

    def __len__(self):
        return len(self.heap)

    def is_empty(self):
        return len(self.heap) == 0

    def contains(self, node):
        return node in self.position

    def insert(self, node, priority):
        """
        Thêm node vào heap.

        Nếu node đã có trong heap, ta không thêm trùng,
        mà gọi decrease_key.
        """
        if node in self.position:
            self.decrease_key(node, priority)
            return

        self.heap.append((priority, node))
        index = len(self.heap) - 1
        self.position[node] = index

        self._sift_up(index)

    def extract_min(self):
        """
        Lấy phần tử có priority nhỏ nhất.

        Min nằm ở heap[0].
        Sau khi lấy root ra, đưa phần tử cuối lên root rồi sift_down.
        """
        if self.is_empty():
            return None

        self._swap(0, len(self.heap) - 1)

        min_priority, min_node = self.heap.pop()
        del self.position[min_node]

        if not self.is_empty():
            self._sift_down(0)

        return min_priority, min_node

    def decrease_key(self, node, new_priority):
        """
        Giảm priority của node.

        Nếu new_priority không nhỏ hơn priority cũ thì bỏ qua.
        """
        if node not in self.position:
            self.insert(node, new_priority)
            return

        index = self.position[node]
        old_priority, _ = self.heap[index]

        if new_priority >= old_priority:
            return

        self.heap[index] = (new_priority, node)
        self._sift_up(index)

    def peek_min(self):
        if self.is_empty():
            return None

        return self.heap[0]

    def priority_of(self, node):
        """
        Lấy priority hiện tại của node trong heap.

        Dùng để debug/benchmark.
        """
        if node not in self.position:
            return None

        index = self.position[node]
        return self.heap[index][0]

    def clear(self):
        self.heap.clear()
        self.position.clear()

    # ------------------------------------------------------------
    # Các hàm phụ của Binary Heap
    # ------------------------------------------------------------

    def _parent(self, index):
        return (index - 1) // 2

    def _left_child(self, index):
        return 2 * index + 1

    def _right_child(self, index):
        return 2 * index + 2

    def _swap(self, i, j):
        """
        Đổi chỗ hai phần tử trong heap.

        Rất quan trọng:
            swap trong heap thì cũng phải cập nhật position.
        """
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]

        node_i = self.heap[i][1]
        node_j = self.heap[j][1]

        self.position[node_i] = i
        self.position[node_j] = j

    def _sift_up(self, index):
        """
        Đưa phần tử ở index nổi lên nếu nó nhỏ hơn cha.

        Dùng khi:
            - insert
            - decrease_key
        """
        while index > 0:
            parent = self._parent(index)

            if self.heap[index][0] < self.heap[parent][0]:
                self._swap(index, parent)
                index = parent
            else:
                break

    def _sift_down(self, index):
        """
        Đưa phần tử ở index đi xuống nếu nó lớn hơn con.

        Dùng sau extract_min.
        """
        size = len(self.heap)

        while True:
            left = self._left_child(index)
            right = self._right_child(index)
            smallest = index

            if left < size and self.heap[left][0] < self.heap[smallest][0]:
                smallest = left

            if right < size and self.heap[right][0] < self.heap[smallest][0]:
                smallest = right

            if smallest == index:
                break

            self._swap(index, smallest)
            index = smallest

    def __repr__(self):
        return f"BinaryHeapPriorityQueue(size={len(self.heap)})"