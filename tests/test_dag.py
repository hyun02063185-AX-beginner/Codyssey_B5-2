"""부모 우선 위상 정렬 단위 시험."""

import unittest

from graph_fixtures import (
    A, B, C1, C2, C3, F1, FIXED_GRAPHS, G_FORK, G_SHUFFLED,
    M1, ROOT, random_graphs,
)
from minigit.algorithms.dag import topological_order


class TestTopologicalOrder(unittest.TestCase):
    def _assert_topological(self, graph, order):
        self.assertCountEqual(order, graph.keys())
        positions = {node: i for i, node in enumerate(order)}
        for child, parents in graph.items():
            for parent in parents:
                self.assertLess(positions[parent], positions[child])

    def test_parent_before_child(self):
        """T-DAG-01: 모든 고정 그래프와 무작위 DAG의 부모 우선 성질."""
        for name, graph in FIXED_GRAPHS.items():
            with self.subTest(graph=name):
                self._assert_topological(graph, topological_order(graph))
        has_multiple_roots = False
        has_multiple_parents = False
        for i, graph in enumerate(random_graphs()):
            with self.subTest(graph=f"G-RANDOM-{i}"):
                self._assert_topological(graph, topological_order(graph))
                if sum(not parents for parents in graph.values()) > 1:
                    has_multiple_roots = True
                if any(len(parents) > 1 for parents in graph.values()):
                    has_multiple_parents = True
        self.assertTrue(has_multiple_roots)
        self.assertTrue(has_multiple_parents)

    def test_shuffled_input(self):
        """T-DAG-02: 자식이 먼저 저장되어도 부모가 먼저 출력된다."""
        self._assert_topological(G_SHUFFLED, topological_order(G_SHUFFLED))

    def test_d07_fifo_order(self):
        """T-DAG-03: G-FORK의 FIFO 동률 결과가 결정적이다."""
        expected = [ROOT, F1, M1]
        self.assertEqual(topological_order(G_FORK), expected)
        self.assertEqual(topological_order(G_FORK), expected)
        multi_root = {C2: (), C1: (), C3: (C2,)}
        self.assertEqual(topological_order(multi_root), [C2, C1, C3])

    def test_d07_topology_differs_from_creation_order(self):
        """T-DAG-04: FIFO에 의해 위상 순서가 생성 순서와 다를 수 있다."""
        graph = {ROOT: (), A: (ROOT,), B: (A,), C1: (ROOT,)}
        self.assertEqual(topological_order(graph), [ROOT, A, C1, B])
        self.assertNotEqual(topological_order(graph), list(graph))

    def test_all_nodes_once_and_empty(self):
        """T-DAG-05: 노드 누락과 중복이 없으며 빈 입력은 빈 목록이다."""
        for name, graph in FIXED_GRAPHS.items():
            with self.subTest(graph=name):
                result = topological_order(graph)
                self.assertEqual(len(result), len(graph))
                self.assertEqual(set(result), set(graph))
        self.assertEqual(topological_order({}), [])
        graph = {C1: (), C2: (C1, C1), C3: (C1, C2, C2)}
        self.assertEqual(topological_order(graph), [C1, C2, C3])

    def test_invalid_graphs(self):
        """T-DAG-06: 순환과 미등록 부모는 ValueError이다."""
        for graph in (
            {C1: (C2,), C2: (C1,)},
            {C1: (C1,)},
            {C1: (C2,)},
            {ROOT: (), C1: (C2,), C2: (C1,)},
        ):
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                topological_order(graph)
