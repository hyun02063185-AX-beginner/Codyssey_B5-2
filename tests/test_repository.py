"""세션·저장소 인터페이스, 상태 일관성 및 알고리즘 통합 시험."""

from datetime import datetime, timedelta
import unittest
from unittest import mock

from graph_fixtures import (
    A, B, G_DIAMOND, G_DISJOINT, MERGE, ROOT, R1, R2, X1, X2,
)
from minigit import repository as repository_module
from minigit.algorithms.dag import topological_order
from minigit.errors import MiniGitError
from minigit.hashing import HashGenerator, HashSpaceExhausted
from minigit.models import Commit
from minigit.repository import Repository, Session


TIMESTAMP = datetime(2026, 12, 22, 10, 0, 0, 123456)


def _session():
    return Session(
        hash_generator=HashGenerator(candidate=lambda *args: "0000000"),
        clock=lambda: TIMESTAMP,
    )


def _snapshot(repo):
    """전체 저장소, HEAD, 사용자, 브랜치 및 두 색인의 독립 복사본을 만든다."""
    return {
        "commits": repo._commits.copy(),
        "branches": repo.branches,
        "head": repo.current_branch,
        "user": repo.current_user,
        "keywords": {key: hashes[:] for key, hashes in repo._keyword_index._postings.items()},
        "authors": {key: hashes[:] for key, hashes in repo._author_index._postings.items()},
    }


class _NoIterationDict(dict):
    """해시 조회만 허용하고 모든 순회 진입점에서 실패하는 저장소 가드."""

    def __iter__(self):
        raise AssertionError("commit iteration forbidden")

    def keys(self):
        raise AssertionError("commit iteration forbidden")

    def items(self):
        raise AssertionError("commit iteration forbidden")

    def values(self):
        raise AssertionError("commit iteration forbidden")


class TestRepository(unittest.TestCase):
    def setUp(self):
        self.session = _session()
        self.session.init("Alice")
        self.repo = self.session.repository

    def _assert_error(self, message, operation, *args):
        with self.assertRaises(MiniGitError) as caught:
            operation(*args)
        self.assertEqual(str(caught.exception), message)

    def _assert_recovery(self):
        """실패 이후 정상 커밋이 현재 tip과 두 색인을 갱신하는지 확인한다."""
        before = self.repo.branches
        head = self.repo.current_branch
        user = self.repo.current_user
        tip = before[head]
        commit = self.repo.commit("Add recovery")
        self.assertEqual(commit.parents, () if tip is None else (tip,))
        self.assertIs(self.repo.get_commit(commit.hash), commit)
        before[head] = commit.hash
        self.assertEqual(self.repo.branches, before)
        self.assertIn(commit, self.repo.search_keyword("recovery"))
        self.assertIn(commit, self.repo.search_author(user))

    def _fork(self):
        """실패 시험에서 기존 이력과 두 색인 및 비현재 브랜치를 준비한다."""
        self.repo.commit("Add root")
        self.repo.create_branch("feature")
        self.repo.commit("Add main")
        self.repo.switch_branch("feature")
        self.repo.set_user("Bob")
        self.repo.commit("Add feature")

    def _inject_graph(self, graph):
        """고정 그래프의 부모 우선 입력을 add_commit으로 주입한다."""
        for commit_hash, parents in graph.items():
            self.repo.add_commit(Commit(
                commit_hash, f"Graph {commit_hash}", "Alice", TIMESTAMP, parents, "main",
            ))

    def test_init(self):
        """T-REPO-01: 최초 INIT은 빈 main 브랜치와 사용자를 설정한다."""
        session = _session()
        self.assertIs(session.init("  Alice Kim \t"), False)
        repo = session.repository
        self.assertIsInstance(repo, Repository)
        self.assertEqual(repo.branches, {"main": None})
        self.assertEqual(repo.current_branch, "main")
        self.assertEqual(repo.current_user, "  Alice Kim \t")
        self.assertEqual(repo._commits, {})
        self.assertEqual(repo._keyword_index._postings, {})
        self.assertEqual(repo._author_index._postings, {})
        copy = repo.branches
        copy["main"] = "0000000"
        copy["other"] = None
        self.assertEqual(repo.branches, {"main": None})

    def test_d03_before_init(self):
        """T-REPO-02: INIT 전에는 저장소 요청 시 표준 오류가 발생한다."""
        session = _session()
        self._assert_error("Not initialized", lambda: session.repository)

    def test_d02_reinit_preserves_state_and_hash_generator(self):
        """T-REPO-03, T-HASH-04: 반복 INIT은 사용자만 바꾸고 해시 충돌을 피한다."""
        self._fork()
        repo = self.repo
        before = _snapshot(repo)
        generator = repo._hashgen
        clock = repo._clock
        keyword_index = repo._keyword_index
        author_index = repo._author_index
        self.assertIs(self.session.init("  Carol Kim  "), True)
        self.assertIs(self.session.repository, repo)
        self.assertIs(repo._hashgen, generator)
        self.assertIs(repo._clock, clock)
        self.assertIs(repo._keyword_index, keyword_index)
        self.assertIs(repo._author_index, author_index)
        self.assertEqual(_snapshot(repo), dict(before, user="  Carol Kim  "))
        commit = repo.commit("Add after init")
        self.assertEqual(commit.hash, "0000003")
        self.assertNotIn(commit.hash, before["commits"])
        self.assertEqual(commit.author, "  Carol Kim  ")
        self.assertEqual(commit.parents, (before["branches"]["feature"],))
        self.assertEqual(repo.branches["main"], before["branches"]["main"])
        self.assertEqual(repo.search_author(" CAROL KIM "), [commit])
        self.assertEqual(repo.search_keyword("root"), [before["commits"]["0000000"]])

    def test_d20_invalid_init_and_set_user(self):
        """T-REPO-01, T-REPO-03: 빈 사용자명으로 INIT하거나 변경해도 상태가 유지된다."""
        uninitialized = _session()
        self._fork()
        for name in ("", " \t\n", "\u3000"):
            with self.subTest(name=name):
                self._assert_error("Invalid args", uninitialized.init, name)
                self._assert_error("Not initialized", lambda: uninitialized.repository)
                before = _snapshot(self.repo)
                self._assert_error("Invalid args", self.session.init, name)
                self._assert_error("Invalid args", self.repo.set_user, name)
                self.assertIs(self.session.repository, self.repo)
                self.assertEqual(_snapshot(self.repo), before)
        self.assertIs(uninitialized.init("Alice"), False)
        self.repo.set_user("  Alice  ")
        self.assertEqual(self.repo.current_user, "  Alice  ")

    def test_create_branch(self):
        """T-REPO-04: 현재 tip에 브랜치를 만들고 HEAD는 유지한다."""
        root = self.repo.commit("Root")
        self.assertIsNone(self.repo.create_branch("feature"))
        self.assertEqual(self.repo.branches, {"main": root.hash, "feature": root.hash})
        self.assertEqual(self.repo.current_branch, "main")
        self.assertEqual(self.repo.log(), [root])

    def test_d04_empty_head_and_log(self):
        """T-REPO-05: 빈 HEAD의 BRANCH와 빈 저장소의 LOG는 표준 오류를 반환한다."""
        before = _snapshot(self.repo)
        for name in ("feature", "main"):
            self._assert_error("No commits yet", self.repo.create_branch, name)
        for option in (None, "date", "author"):
            self._assert_error("No commits yet", self.repo.log, option)
        self._assert_error("Invalid args", self.repo.log, "size")
        self.assertEqual(_snapshot(self.repo), before)

    def test_d05_branch_names_and_validation_order(self):
        """T-REPO-06: D-05·D-20의 이름 형식, 대소문자 및 검사 순서를 확인한다."""
        invalid = ("", " ", "two words", "-feature", "trailing ", "a\tb", "a\u3000b")
        for name in invalid:
            before = _snapshot(self.repo)
            self._assert_error("Invalid args", self.repo.create_branch, name)
            self.assertEqual(_snapshot(self.repo), before)
        root = self.repo.commit("Root")
        self.repo.create_branch("Feature")
        self.repo.create_branch("feature")
        self.assertEqual(self.repo.branches, {
            "main": root.hash, "Feature": root.hash, "feature": root.hash,
        })
        before = _snapshot(self.repo)
        for name in invalid:
            self._assert_error("Invalid args", self.repo.create_branch, name)
        for name in ("main", "Feature", "feature"):
            self._assert_error(f"Branch already exists: {name}", self.repo.create_branch, name)
        self.assertEqual(_snapshot(self.repo), before)

    def test_alternating_branch_commits(self):
        """T-REPO-07: 분기 후 번갈아 커밋해도 매번 현재 브랜치 tip만 전진한다."""
        root = self.repo.commit("Root")
        self.repo.create_branch("feature")
        expected = {"main": root.hash, "feature": root.hash}
        for i, branch in enumerate(("feature", "main", "feature", "main", "feature", "main")):
            self.assertIs(self.repo.switch_branch(branch), True)
            self.assertEqual(self.repo.current_branch, branch)
            self.assertEqual(self.repo.branches, expected)
            commit = self.repo.commit(f"Step {i}")
            self.assertEqual(commit.parents, (expected[branch],))
            self.assertEqual(commit.branch, branch)
            expected[branch] = commit.hash
            self.assertEqual(self.repo.branches, expected)

    def test_d06_switch_branch(self):
        """T-REPO-08: 현재 브랜치 전환은 False이고 미등록 브랜치는 표준 오류이다."""
        self._fork()
        before = _snapshot(self.repo)
        self.assertIs(self.repo.switch_branch("feature"), False)
        self._assert_error("Unknown branch: Feature", self.repo.switch_branch, "Feature")
        self.assertEqual(_snapshot(self.repo), before)
        self.assertIs(self.repo.switch_branch("main"), True)
        self.assertEqual(_snapshot(self.repo), dict(before, head="main"))

    def test_d04_commit_parents_and_original_fields(self):
        """T-REPO-09: 최초·후속 부모와 메시지·작성자·시각·브랜치 원문을 확인한다."""
        self.repo.set_user("  Alice Kim  ")
        first = self.repo.commit("  First message \t")
        second = self.repo.commit("Second message")
        self.assertEqual(first, Commit(
            "0000000", "  First message \t", "  Alice Kim  ", TIMESTAMP, (), "main",
        ))
        self.assertEqual(second.parents, (first.hash,))
        self.assertEqual(self.repo.branches, {"main": second.hash})
        self.assertEqual(self.repo.log(), [first, second])

    def test_commit_updates_both_indexes(self):
        """T-REPO-10: 커밋 직후 키워드와 작성자 색인에 해시가 등록된다."""
        first = self.repo.commit("Add LOGIN login")
        self.repo.set_user("Bob")
        second = self.repo.commit("Add documents")
        self.assertEqual(self.repo._keyword_index._postings, {
            "add": [first.hash, second.hash], "login": [first.hash], "documents": [second.hash],
        })
        self.assertEqual(self.repo._author_index._postings, {
            "alice": [first.hash], "bob": [second.hash],
        })
        self.assertEqual(self.repo.search_keyword("add LOGIN"), [first])
        self.assertEqual(self.repo.search_author(" bob "), [second])

    def test_hash_uniqueness_with_fixed_clock(self):
        """T-REPO-11: 같은 시각·메시지·작성자·후보에서도 해시는 모두 유일하다."""
        commits = [self.repo.commit("Same message") for _ in range(100)]
        self.assertEqual(len({commit.hash for commit in commits}), len(commits))
        self.assertEqual([commit.hash for commit in commits], [f"{i:07x}" for i in range(100)])

    def test_commit_lookup(self):
        """T-MOD-04: 해시맵에서 원래 Commit 객체를 정확한 해시로 조회한다."""
        commit = Commit("abcdef0", "Injected", "Alice", TIMESTAMP, (), "main")
        self.repo.add_commit(commit)
        self.assertIsInstance(self.repo._commits, dict)
        self.assertIs(self.repo._commits[commit.hash], commit)
        self.assertIs(self.repo.get_commit(commit.hash), commit)
        for missing in ("abcdef", "ABCDEF0", "0000000"):
            self._assert_error(f"Unknown commit: {missing}", self.repo.get_commit, missing)
        self.assertEqual(self.repo.branches, {"main": None})
        self.assertEqual(self.repo.search_keyword("injected"), [commit])
        self.assertEqual(self.repo.search_author("Alice"), [commit])

    def test_invalid_parents_and_duplicate_hash(self):
        """T-MOD-03: 미등록·자기 부모, 중복 해시 및 위상 정렬의 순환 입력을 거부한다."""
        self._fork()
        for commit_hash, parents in (
            ("eeeeeee", ("0000000", "fffffff")),
            ("eeeeeee", ("eeeeeee",)),
            ("0000000", ()),
        ):
            with self.subTest(commit_hash=commit_hash, parents=parents):
                before = _snapshot(self.repo)
                invalid = Commit(commit_hash, "Add invalid", "Bob", TIMESTAMP, parents, "feature")
                with self.assertRaises(ValueError):
                    self.repo.add_commit(invalid)
                self.assertEqual(_snapshot(self.repo), before)
                self._assert_recovery()
        with self.assertRaises(ValueError):
            topological_order({A: (B,), B: (A,)})

    def test_index_search_without_commit_iteration(self):
        """T-IDX-05: 전체 커밋 순회가 금지되어도 두 검색은 해시 조회로 동작한다."""
        first = self.repo.commit("ADD login")
        self.repo.set_user("Bob")
        second = self.repo.commit("add docs")
        self.repo.set_user("  alice  ")
        third = self.repo.commit("login ADD")
        self.repo._commits = _NoIterationDict(self.repo._commits)
        self.assertEqual(self.repo.search_keyword("add"), [first, second, third])
        self.assertEqual(self.repo.search_keyword("ADD login"), [first, third])
        self.assertEqual(self.repo.search_keyword("log"), [])
        self.assertEqual(self.repo.search_keyword("add missing"), [])
        self.assertEqual(self.repo.search_author(" ALICE "), [first, third])
        self.assertEqual(self.repo.search_author("Bob"), [second])
        self.assertEqual(self.repo.search_author("Ali"), [])
        with self.assertRaisesRegex(AssertionError, "commit iteration forbidden"):
            self.repo.log()

    def test_d08_all_log_orders(self):
        """T-SORT-03·04, T-DAG-04: 저장소 전체 LOG와 위상 순서 기반 안정 정렬을 확인한다."""
        timestamps = iter([
            TIMESTAMP + timedelta(seconds=3), TIMESTAMP + timedelta(seconds=2),
            TIMESTAMP, TIMESTAMP, TIMESTAMP + timedelta(seconds=1), TIMESTAMP,
        ])
        session = Session(
            hash_generator=HashGenerator(candidate=lambda *args: "0000000"),
            clock=lambda: next(timestamps),
        )
        session.init("Bob")
        self.repo = session.repository
        root = self.repo.commit("Root")
        self.repo.create_branch("feature")
        self.repo.set_user("Carol")
        main1 = self.repo.commit("Main 1")
        self.repo.set_user("alice")
        main2 = self.repo.commit("Main 2")
        self.repo.switch_branch("feature")
        feature1 = self.repo.commit("Feature 1")
        self.repo.set_user("Alice")
        feature2 = self.repo.commit("Feature 2")
        self.repo.set_user("ALICE")
        feature3 = self.repo.commit("Feature 3")
        before = _snapshot(self.repo)
        self.assertEqual(self.repo.log(), [root, main1, feature1, main2, feature2, feature3])
        self.assertEqual(self.repo.log("date"), [feature1, main2, feature3, feature2, main1, root])
        self.assertEqual(self.repo.log("author"), [feature3, feature2, feature1, main2, root, main1])
        self.assertEqual(_snapshot(self.repo), before)
        for option in ("size", "", "DATE"):
            self._assert_error("Invalid args", self.repo.log, option)

    def test_path_with_multiple_parents_and_roots(self):
        """T-PATH-02·04·05: 주입한 다중 부모·비연결 그래프의 경로와 동률을 검증한다."""
        self._inject_graph(G_DIAMOND)
        self._inject_graph(G_DISJOINT)
        self.assertEqual(self.repo.branches, {"main": None})
        self.assertEqual(set(self.repo._commits), set(G_DIAMOND) | set(G_DISJOINT))
        before = _snapshot(self.repo)
        self.assertEqual(self.repo.path(ROOT, MERGE), [ROOT, A, MERGE])
        self.assertEqual(self.repo.path(MERGE, ROOT), [MERGE, A, ROOT])
        self.assertEqual(self.repo.path(B, A), [B, ROOT, A])
        self.assertEqual(self.repo.path(R1, X1), [R1, X1])
        self.assertIsNone(self.repo.path(X1, X2))
        self.assertIsNone(self.repo.path(R2, ROOT))
        self.assertEqual(_snapshot(self.repo), before)

    def test_d09_same_commit_and_unknown_hashes(self):
        """T-PATH-03·08: 같은 해시의 경로와 미등록 인자의 검사 순서 및 문구를 확인한다."""
        self._inject_graph(G_DIAMOND)
        self.assertEqual(self.repo.path(ROOT, ROOT), [ROOT])
        self._assert_error("Unknown commit: first", self.repo.path, "first", "second")
        self._assert_error("Unknown commit: second", self.repo.path, ROOT, "second")
        self._assert_error("Unknown commit: first", self.repo.path, "first", ROOT)
        self._assert_error("Unknown commit: first", self.repo.ancestors, "first")

    def test_d11_ancestors_bfs(self):
        """T-ANC-02·03·05: 조상은 가까운 부모부터 발견 순서대로 중복 없이 반환된다."""
        self._inject_graph(G_DIAMOND)
        before = _snapshot(self.repo)
        self.assertEqual(self.repo.ancestors(MERGE), [self.repo.get_commit(h) for h in (A, B, ROOT)])
        self.assertEqual(self.repo.ancestors(A), [self.repo.get_commit(ROOT)])
        self.assertEqual(self.repo.ancestors(ROOT), [])
        self.assertEqual(_snapshot(self.repo), before)

    def test_d20_blank_message_and_search(self):
        """T-REPO-09·10: 빈·공백 메시지와 검색어는 Invalid args이며 쓰기 상태는 유지된다."""
        self._fork()
        for value in ("", " \t\n", "\u3000"):
            with self.subTest(value=value):
                before = _snapshot(self.repo)
                self._assert_error("Invalid args", self.repo.commit, value)
                self._assert_error("Invalid args", self.repo.search_keyword, value)
                self._assert_error("Invalid args", self.repo.search_author, value)
                self.assertEqual(_snapshot(self.repo), before)
                self._assert_recovery()

    def test_d20_clock_and_hash_failures(self):
        """T-REPO-09·10·11: 시계·해시 발급·고갈 예외 뒤 저장 상태와 정상 복구를 검증한다."""
        self._fork()
        for target, attribute, error in (
            (self.repo, "_clock", RuntimeError("clock failed")),
            (self.repo._hashgen, "_candidate", RuntimeError("hash failed")),
            (self.repo._hashgen, "issue", HashSpaceExhausted("Hash space exhausted")),
        ):
            with self.subTest(error=error):
                before = _snapshot(self.repo)
                with mock.patch.object(target, attribute, side_effect=error):
                    with self.assertRaises(type(error)) as caught:
                        self.repo.commit("Add failed")
                    self.assertIs(caught.exception, error)
                self.assertEqual(_snapshot(self.repo), before)
                self._assert_recovery()

    def test_d14_actual_hash_exhaustion(self):
        """T-HASH-05, T-REPO-11: 실제 고갈된 생성기에서도 저장소 상태는 유지된다."""
        session = Session(
            hash_generator=HashGenerator(width=1, candidate=lambda *args: "0"),
            clock=lambda: TIMESTAMP,
        )
        session.init("Alice")
        repo = session.repository
        for _ in range(16):
            repo.commit("Fill hash space")
        before = _snapshot(repo)
        for _ in range(2):
            with self.assertRaises(HashSpaceExhausted):
                repo.commit("Exhausted")
            self.assertEqual(_snapshot(repo), before)

    def test_d20_duplicate_hash_from_generator(self):
        """T-MOD-03, T-REPO-11: 발급 해시가 기존 커밋과 충돌하면 전혀 갱신하지 않는다."""
        self._fork()
        before = _snapshot(self.repo)
        with mock.patch.object(self.repo._hashgen, "issue", return_value="0000000"):
            with self.assertRaises(ValueError):
                self.repo.commit("Add duplicate")
        self.assertEqual(_snapshot(self.repo), before)
        self._assert_recovery()

    def test_d20_index_preparation_failures(self):
        """T-REPO-10, T-MOD-03: 두 색인 키 계산의 각 실패에서 모든 상태가 유지된다."""
        self._fork()
        for attribute in ("tokenize", "normalize_author"):
            for operation in ("commit", "add_commit"):
                with self.subTest(attribute=attribute, operation=operation):
                    before = _snapshot(self.repo)
                    error = RuntimeError(f"{attribute} failed")
                    with mock.patch.object(repository_module, attribute, side_effect=error):
                        with self.assertRaises(RuntimeError) as caught:
                            if operation == "commit":
                                self.repo.commit("Add failed token")
                            else:
                                self.repo.add_commit(Commit(
                                    "fffffff", "Add failed token", "Bob", TIMESTAMP,
                                    (self.repo.branches["feature"],), "feature",
                                ))
                        self.assertIs(caught.exception, error)
                    self.assertEqual(_snapshot(self.repo), before)
                    self._assert_recovery()
