"""부모 방향 BFS로 O(V + E) 시간에 모든 조상을 찾는다."""

from collections import deque
from typing import Mapping, Sequence


def ancestors(parents: Mapping[str, Sequence[str]], start: str) -> list[str]:
    """자기 자신을 제외한 조상을 중복 없이 BFS 발견 순서대로 반환한다.

    같은 거리의 조상은 부모 목록의 저장 순서를 따른다. 미등록 시작 노드나
    부모가 있으면 ValueError를 올린다. 시간복잡도는 O(V + E)이다.
    """
    if start not in parents:
        raise ValueError(f"Unknown start: {start}")

    for node_parents in parents.values():
        for parent in node_parents:
            if parent not in parents:
                raise ValueError(f"Unknown parent: {parent}")

    visited = {start}
    queue = deque([start])
    result = []
    while queue:
        node = queue.popleft()
        for parent in parents[node]:
            if parent not in visited:
                visited.add(parent)
                result.append(parent)
                queue.append(parent)

    return result
