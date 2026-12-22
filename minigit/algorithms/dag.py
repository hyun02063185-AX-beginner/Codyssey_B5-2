"""Kahn 알고리즘으로 O(V + E) 시간에 부모 우선 순서를 계산한다."""

from collections import deque
from typing import Mapping, Sequence


def topological_order(parents: Mapping[str, Sequence[str]]) -> list[str]:
    """모든 노드를 부모 우선 순서로 한 번씩 반환한다.

    루트와 자식의 준비 순서는 매핑 순서를 따르며, 미등록 부모 또는 순환이
    있으면 ValueError를 올린다. 시간복잡도는 O(V + E)이다.
    """
    children = {node: [] for node in parents}
    indegree = {node: 0 for node in parents}

    for node, node_parents in parents.items():
        # 부모 저장 순서를 유지하며 중복 간선을 제거한다.
        for parent in dict.fromkeys(node_parents):
            if parent not in parents:
                raise ValueError(f"Unknown parent: {parent}")
            children[parent].append(node)
            indegree[node] += 1

    ready = deque(node for node in parents if indegree[node] == 0)
    order = []
    while ready:
        node = ready.popleft()
        order.append(node)
        for child in children[node]:
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)

    if len(order) != len(parents):
        raise ValueError("Cycle in commit graph")
    return order
