"""부모 방향 BFS 조상 탐색 단위 시험."""

import unittest

from graph_fixtures import (
    A, B, C1, C2, C3, G_DIAMOND, G_LINE, MERGE, ROOT, random_graphs,
)
from minigit.algorithms.ancestors import ancestors


def _reference_ancestors(graph, start):
    """재귀 DFS로 도달 가능한 조상 집합을 계산한다."""
    reached = set()

    def _visit(node):
        for parent in graph[node]:
            if parent not in reached:
                reached.add(parent)
                _visit(parent)

    _visit(start)
    return reached


class TestAncestors(unittest.TestCase):
    def test_linear_history(self):
        """T-ANC-01: 선형 이력의 가까운 조상부터 반환한다."""
        self.assertEqual(ancestors(G_LINE, C3), [C2, C1])

    def test_diamond_and_duplicate_parents(self):
        """T-ANC-02: 공통 조상과 중복 부모를 각각 한 번만 방문한다."""
        result = ancestors(G_DIAMOND, MERGE)
        self.assertEqual(set(result), {A, B, ROOT})
        self.assertEqual(len(result), 3)
        graph = dict(G_DIAMOND)
        graph[MERGE] = (B, B, A, B)
        self.assertEqual(ancestors(graph, MERGE), [B, A, ROOT])

    def test_d11_root(self):
        """T-ANC-03: 루트에서는 자기 자신을 제외한 빈 목록을 반환한다."""
        self.assertEqual(ancestors(G_DIAMOND, ROOT), [])

    def test_random_against_dfs(self):
        """T-ANC-04: 모든 무작위 DAG 노드의 도달 가능 집합과 대조한다."""
        for i, graph in enumerate(random_graphs()):
            for start in graph:
                with self.subTest(graph=i, start=start):
                    result = ancestors(graph, start)
                    self.assertEqual(set(result), _reference_ancestors(graph, start))
                    self.assertEqual(len(result), len(set(result)))
                    self.assertNotIn(start, result)

    def test_d11_bfs_order(self):
        """T-ANC-05: 거리 우선, 같은 거리는 부모 저장 순서를 따른다."""
        self.assertEqual(ancestors(G_DIAMOND, MERGE), [A, B, ROOT])
        graph = {ROOT: (), C1: (ROOT,), C2: (), A: (C1,), B: (C2,), MERGE: (B, A)}
        self.assertEqual(ancestors(graph, MERGE), [B, A, C2, C1, ROOT])

    def test_invalid_start_or_parent(self):
        """T-ANC-05: 미등록 시작 또는 부모는 ValueError이다."""
        for graph, start in (
            (G_LINE, ROOT),
            ({}, ROOT),
            ({C1: (C2,)}, C1),
            ({C1: (), C2: (C3,)}, C1),
        ):
            with self.subTest(graph=graph, start=start), self.assertRaises(ValueError):
                ancestors(graph, start)
