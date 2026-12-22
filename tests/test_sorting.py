"""안정 병합 정렬 단위 시험."""

from collections import namedtuple
from datetime import datetime
import unittest

from minigit.algorithms.sorting import merge_sort


_Commit = namedtuple("Commit", "identifier author timestamp")


class TestMergeSort(unittest.TestCase):
    def test_basic_cases(self):
        """T-SORT-01: 기본 목록에서 오름차순과 내림차순을 확인한다."""
        cases = [
            ([], [], []),
            ([7], [7], [7]),
            ([1, 2, 3], [1, 2, 3], [3, 2, 1]),
            ([3, 2, 1], [1, 2, 3], [3, 2, 1]),
            ([3, 1, 2, 1, 3], [1, 1, 2, 3, 3], [3, 3, 2, 1, 1]),
        ]
        for items, ascending, descending in cases:
            with self.subTest(items=items):
                self.assertEqual(merge_sort(items), ascending)
                self.assertEqual(merge_sort(items, reverse=True), descending)

    def test_stability_in_both_directions(self):
        """T-SORT-02: 같은 키의 입력 순서를 양쪽 방향에서 보존한다."""
        items = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (2, "e")]
        key = lambda item: item[0]
        self.assertEqual(
            merge_sort(items, key=key),
            [items[1], items[3], items[0], items[2], items[4]],
        )
        self.assertEqual(
            merge_sort(items, key=key, reverse=True),
            [items[0], items[2], items[4], items[1], items[3]],
        )

    def test_d08_date_key(self):
        """T-SORT-03: timestamp 오름차순과 동률 위상 입력 순서를 확인한다."""
        early = datetime(2026, 12, 22, 9)
        late = datetime(2026, 12, 22, 10)
        commits = [
            _Commit("r", "Alice", late),
            _Commit("a", "Bob", early),
            _Commit("b", "Alice", late),
            _Commit("c", "Bob", early),
        ]
        result = merge_sort(commits, key=lambda commit: commit.timestamp)
        self.assertEqual([commit.identifier for commit in result], ["a", "c", "r", "b"])

    def test_d08_author_key(self):
        """T-SORT-04: casefold, 원문, 동률 입력 순서를 차례로 적용한다."""
        authors = ["Bob", "alice", "Alice", "Carol", "ALICE", "alice"]
        timestamp = datetime(2026, 12, 22)
        commits = [_Commit(i, author, timestamp) for i, author in enumerate(authors)]
        result = merge_sort(
            commits, key=lambda commit: (commit.author.casefold(), commit.author)
        )
        self.assertEqual(
            [commit.author for commit in result],
            ["ALICE", "Alice", "alice", "alice", "Bob", "Carol"],
        )
        self.assertEqual([commit.identifier for commit in result], [4, 2, 1, 5, 0, 3])

    def test_original_is_unchanged(self):
        """T-SORT-05: 원본과 별개인 새 목록을 반환한다."""
        for items in ([], [1], [3, 1, 2, 1]):
            for reverse in (False, True):
                with self.subTest(items=items, reverse=reverse):
                    original = items[:]
                    result = merge_sort(items, reverse=reverse)
                    self.assertEqual(items, original)
                    self.assertIsNot(result, items)
