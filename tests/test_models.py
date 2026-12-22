"""불변 커밋 데이터 모델 단위 시험."""

from dataclasses import FrozenInstanceError, fields
from datetime import datetime
import unittest

from minigit.models import Commit


class TestCommit(unittest.TestCase):
    def test_fields_and_frozen(self):
        """T-MOD-01: 필드 순서와 값이 정확하고 생성 후 변경할 수 없다."""
        timestamp = datetime(2026, 12, 22, 10, 0, 0, 123456)
        commit = Commit("0000001", "Add login", "Alice", timestamp, (), "main")
        expected = [
            ("hash", "0000001"), ("message", "Add login"), ("author", "Alice"),
            ("timestamp", timestamp), ("parents", ()), ("branch", "main"),
        ]
        self.assertEqual([field.name for field in fields(Commit)], [name for name, _ in expected])
        for name, value in expected:
            with self.subTest(field=name):
                self.assertEqual(getattr(commit, name), value)
                with self.assertRaises(FrozenInstanceError):
                    setattr(commit, name, None)

    def test_parent_counts_and_order(self):
        """T-MOD-02: 부모 0개, 1개, 2개의 튜플과 저장 순서를 확인한다."""
        timestamp = datetime(2026, 12, 22)
        for parents in ((), ("0000001",), ("0000002", "0000001")):
            with self.subTest(parents=parents):
                commit = Commit("0000003", "Commit", "Alice", timestamp, parents, "main")
                self.assertEqual(commit.parents, parents)

    def test_parents_must_be_tuple(self):
        """T-MOD-02: 튜플이 아닌 부모 입력은 TypeError로 거부한다."""
        timestamp = datetime(2026, 12, 22)
        for parents in ([], ["0000001"], "0000001", None):
            with self.subTest(parents=parents), self.assertRaises(TypeError):
                Commit("0000003", "Commit", "Alice", timestamp, parents, "main")
