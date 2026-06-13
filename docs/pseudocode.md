# Dijkstra's Algorithm Pseudocode

Mã giả dưới đây đồng bộ với implementation production trong `src/dijkstra.py`. Production dùng `heapq` với lazy insertion, nên một node có thể có nhiều bản ghi trong heap.

```text
FUNCTION Dijkstra(Graph, StartNode, EndNode):
    CREATE MinHeap
    CREATE Distances for every id in Graph.vertices, initialized to Infinity
    CREATE Parents for every id in Graph.vertices, initialized to NULL
    CREATE VisitedNodes as an empty set

    Distances[StartNode] = 0
    PUSH (0, StartNode) into MinHeap

    WHILE MinHeap is not empty:
        current_distance, current_node = POP minimum item

        IF current_distance > Distances[current_node]:
            CONTINUE  # stale record

        ADD current_node to VisitedNodes

        IF current_node == EndNode:
            BREAK

        FOR EACH (neighbor, weight) IN Graph.getNeighbors(current_node):
            new_distance = current_distance + weight

            IF new_distance < Distances[neighbor]:
                Distances[neighbor] = new_distance
                Parents[neighbor] = current_node
                PUSH (new_distance, neighbor) into MinHeap

    path = ReconstructPath(Parents, StartNode, EndNode)
    RETURN Distances[EndNode], path, VisitedNodes

FUNCTION ReconstructPath(Parents, StartNode, EndNode):
    IF Parents[EndNode] is NULL AND StartNode != EndNode:
        RETURN empty path

    path = []
    current = EndNode

    WHILE current is not NULL:
        APPEND current to path
        current = Parents[current]

    REVERSE path
    RETURN path
```

Production không dùng `decrease_key`. Custom binary heap có `decrease_key` chỉ xuất hiện trong benchmark/phụ lục.
