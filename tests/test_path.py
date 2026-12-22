"""무방향 최단 경로와 사전순 동률 규칙 단위 시험."""

import unittest

from graph_fixtures import (
    A, B, C1, C2, C3, F1, G_DIAMOND, G_DISJOINT, G_FORK, G_LINE,
    G_TIE_DEEP, G_TREE, M1, MERGE, ROOT, TIE_COMMON, TIE_GOAL,
    TIE_SMALL, TIE_START, X1, X2, random_graphs,
)
from minigit.algorithms.path import shortest_path


def _reference_path(graph, start, goal):
    """DFS로 모든 단순 경로를 비교하고 사전순 최소 최단 경로와 개수를 반환한다."""
    def _all_paths(path):
        current = path[-1]
        if current == goal:
            yield path
            return

        # 별도의 인접 목록이나 거리 지도 없이 매번 양방향 연결을 검사한다.
        for node, parents in graph.items():
            if node in path:
                continue
            if node in graph[current] or current in parents:
                yield from _all_paths(path + [node])

    best_path = None
    best_length = None
    best_text = None
    shortest_count = 0
    for path in _all_paths([start]):
        length = len(path) - 1
        text = "->".join(path)
        if best_length is None or length < best_length:
            best_path = path
            best_length = length
            best_text = text
            shortest_count = 1
        elif length == best_length:
            shortest_count += 1
            if text < best_text:
                best_path = path
                best_text = text
    return best_path, shortest_count


class TestShortestPath(unittest.TestCase):
    def test_linear_history(self):
        """T-PATH-01: 선형 그래프의 양 끝 최단 경로."""
        self.assertEqual(shortest_path(G_LINE, C1, C3), [C1, C2, C3])
        graph = {C1: (), C2: (C1, C1), C3: (C2, C2)}
        self.assertEqual(shortest_path(graph, C1, C3), [C1, C2, C3])

    def test_undirected_edges(self):
        """T-PATH-02: 부모 방향, 자식 방향, 형제 사이 경로."""
        self.assertEqual(shortest_path(G_FORK, F1, ROOT), [F1, ROOT])
        self.assertEqual(shortest_path(G_FORK, ROOT, F1), [ROOT, F1])
        self.assertEqual(shortest_path(G_FORK, F1, M1), [F1, ROOT, M1])
        for start in G_TREE:
            for goal in G_TREE:
                with self.subTest(start=start, goal=goal):
                    self.assertIsNotNone(shortest_path(G_TREE, start, goal))

    def test_d09_same_node(self):
        """T-PATH-03: 시작과 목표가 같으면 해당 노드만 반환한다."""
        self.assertEqual(shortest_path(G_LINE, C2, C2), [C2])

    def test_disconnected(self):
        """T-PATH-04: 서로 다른 연결 성분 사이 경로는 없다."""
        self.assertIsNone(shortest_path(G_DISJOINT, X1, X2))
        self.assertIsNone(shortest_path(G_DISJOINT, X2, X1))

    def test_diamond_tie(self):
        """T-PATH-05: 다중 부모 동률에서 사전순 최소 hash를 선택한다."""
        self.assertEqual(shortest_path(G_DIAMOND, ROOT, MERGE), [ROOT, A, MERGE])
        self.assertEqual(shortest_path(G_DIAMOND, MERGE, ROOT), [MERGE, A, ROOT])
        self.assertEqual(shortest_path(G_DIAMOND, A, B), [A, ROOT, B])

    def test_deep_tie_and_longer_detour(self):
        """T-PATH-06: 공통 첫 단계 이후 동률을 풀고 더 긴 우회로는 제외한다."""
        expected = [TIE_START, TIE_COMMON, TIE_SMALL, TIE_GOAL]
        self.assertEqual(shortest_path(G_TIE_DEEP, TIE_START, TIE_GOAL), expected)

    def test_random_against_exhaustive_search(self):
        """T-PATH-07: G-RANDOM의 모든 순서 있는 노드 쌍을 DFS 전수 대조한다."""
        disconnected_count = 0
        tie_count = 0
        graph_count = 0
        for i, graph in enumerate(random_graphs()):
            graph_count += 1
            self.assertLessEqual(len(graph), 9)
            for start in graph:
                for goal in graph:
                    with self.subTest(graph=i, start=start, goal=goal):
                        expected, shortest_count = _reference_path(graph, start, goal)
                        result = shortest_path(graph, start, goal)
                        if shortest_count >= 2:
                            tie_count += 1
                        if expected is None:
                            disconnected_count += 1
                            self.assertIsNone(result)
                        else:
                            self.assertIsNotNone(result)
                            self.assertEqual(len(result) - 1, len(expected) - 1)
                            self.assertEqual("->".join(result), "->".join(expected))
                            self.assertEqual(result, expected)
        self.assertEqual(graph_count, 30)
        self.assertGreater(disconnected_count, 0)
        self.assertGreater(tie_count, 0)

    def test_invalid_graphs_and_endpoints(self):
        """T-PATH-08: 미등록 시작·목표·부모 및 hash 폭 불일치."""
        mixed_width = {C1: (), "000001": (C1,)}
        cases = [
            (G_LINE, ROOT, C1),
            (G_LINE, C1, ROOT),
            ({}, C1, C1),
            ({C1: (), C2: (ROOT,)}, C1, C2),
            ({C1: (), C2: (ROOT,)}, C1, C1),
            (mixed_width, C1, "000001"),
            (mixed_width, C1, C1),
        ]
        for graph, start, goal in cases:
            with self.subTest(graph=graph, start=start, goal=goal), self.assertRaises(ValueError):
                shortest_path(graph, start, goal)
