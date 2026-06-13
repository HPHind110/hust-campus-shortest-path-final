"""
simple_min_heap.py

Min Binary Heap đơn giản.

Khác với BinaryHeapPriorityQueue:
    - Không có position[node]
    - Không có decrease_key
    - Không có contains(node)

Khi dùng trong Dijkstra:
    Nếu dist[v] giảm, ta push thêm bản ghi mới (new_dist, v).
    Bản ghi cũ sẽ bị bỏ qua khi pop ra nếu current_dist > dist[v].

Đây gọi là lazy deletion.
Logic này gần với cách repo production dùng heapq.
"""


class SimpleMinHeap:
    def __init__(self):
        # heap lưu các tuple dạng (priority, node)
        self.heap = []

    def __len__(self):
        return len(self.heap)

    def is_empty(self):
        return len(self.heap) == 0

    def push(self, item):
        """
        Thêm item vào heap.

        item thường có dạng:
            (priority, node)

        Độ phức tạp:
            O(log n)
        """
        self.heap.append(item)
        self._sift_up(len(self.heap) - 1)

    def pop_min(self):
        """
        Lấy item có priority nhỏ nhất.

        Độ phức tạp:
            O(log n)
        """
        if self.is_empty():
            return None

        self._swap(0, len(self.heap) - 1)
        min_item = self.heap.pop()

        if not self.is_empty():
            self._sift_down(0)

        return min_item

    def peek_min(self):
        if self.is_empty():
            return None

        return self.heap[0]

    def clear(self):
        self.heap.clear()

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
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]

    def _sift_up(self, index):
        """
        Dùng sau push.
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
        Dùng sau pop_min.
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
        return f"SimpleMinHeap(size={len(self.heap)})"