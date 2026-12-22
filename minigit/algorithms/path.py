"""무방향 최단 경로와 사전순 동률을 O(V + E) 시간에 처리한다."""

from collections import deque
from typing import Mapping, Sequence


def shortest_path(
    parents: Mapping[str, Sequence[str]], start: str, goal: str
) -> list[str] | None:
    """시작과 목표를 포함하는 무방향 최단 경로를 반환한다.

    동률이면 hash 문자열을 사전순으로 비교해 가장 작은 경로를 선택한다.
    경로가 없으면 None, 미등록 노드나 부모 또는 hash 폭 불일치는
    ValueError로 처리한다. 시간복잡도는 O(V + E)이다.
    """
    if start not in parents or goal not in parents:
        raise ValueError("Unknown start or goal")

    width = len(start)
    neighbors = {node: set() for node in parents}
    for node, node_parents in parents.items():
        if len(node) != width:
            raise ValueError("Inconsistent hash width")
        for parent in node_parents:
            if parent not in parents:
                raise ValueError(f"Unknown parent: {parent}")
            neighbors[node].add(parent)
            neighbors[parent].add(node)

    if start == goal:
        return [start]

    # 목표에서 BFS하여 각 노드의 최단 남은 거리를 구한다.
    distance = {goal: 0}
    queue = deque([goal])
    while queue:
        node = queue.popleft()
        for neighbor in neighbors[node]:
            if neighbor not in distance:
                distance[neighbor] = distance[node] + 1
                queue.append(neighbor)

    if start not in distance:
        return None

    path = [start]
    current = start
    while current != goal:
        next_node = None
        for neighbor in neighbors[current]:
            if distance.get(neighbor) == distance[current] - 1:
                if next_node is None or neighbor < next_node:
                    next_node = neighbor

        # 도달 가능한 노드에는 남은 거리를 1 줄이는 이웃이 반드시 있다.
        if next_node is None:
            raise RuntimeError("No neighbor reduces the remaining distance")
        path.append(next_node)
        current = next_node

    return path
