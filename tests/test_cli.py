"""주입된 입출력과 세션으로 CLI의 해석·출력·종료 규칙을 검증한다."""

from datetime import datetime, timedelta
import unittest
from unittest import mock

from graph_fixtures import G_DISJOINT, X1, X2
from minigit.cli import run_repl
from minigit.hashing import HashGenerator
from minigit.models import Commit
from minigit.repository import Session


TIMESTAMP = datetime(2026, 12, 22, 10, 0, 0, 123456)


def _session(width=7):
    return Session(
        hash_generator=HashGenerator(width=width, candidate=lambda *args: "0000000"),
        clock=lambda: TIMESTAMP,
    )


class TestCli(unittest.TestCase):
    def _run(self, commands, session=None):
        if session is None:
            session = _session()
        input_fn = mock.Mock(side_effect=commands)
        output = []
        self.assertIsNone(run_repl(input_fn, output.append, session))
        self.assertEqual(input_fn.call_args_list, [mock.call("mini-git> ")] * len(commands))
        return output

    def test_command_case_insensitive(self):
        """T-CLI-01: 대소문자가 다른 명령들과 반복 INIT이 같은 규칙으로 동작한다."""
        output = self._run([
            "init Alice", "INIT Bob", "Init Carol", "CoMmIt Root", "log", "LOG", "QUIT",
        ])
        self.assertEqual(output, [
            "Initialized repository.", "Current branch: main", "Current user: Alice",
            "Reinitialized existing repository.", "Current branch: main", "Current user: Bob",
            "Reinitialized existing repository.", "Current branch: main", "Current user: Carol",
            "[main 0000000] Root",
            "commit 0000000 (Carol, 2026-12-22 10:00:00) [main]", "Root",
            "commit 0000000 (Carol, 2026-12-22 10:00:00) [main]", "Root",
        ])

    def test_quoted_arguments(self):
        """T-CLI-02: 따옴표로 묶인 사용자명·메시지·검색어가 한 인자로 해석된다."""
        output = self._run([
            'INIT "Alice Kim"', 'COMMIT "Add login feature"',
            'SEARCH "add login"', 'COMMIT \'  Add "로그인"  \'',
            'SEARCH "add"', 'SEARCH none', 'exit',
        ])
        self.assertEqual(output, [
            "Initialized repository.", "Current branch: main", "Current user: Alice Kim",
            "[main 0000000] Add login feature", "Found 1 commit:",
            "- 0000000: Add login feature", '[main 0000001]   Add "로그인"  ',
            "Found 2 commits:", "- 0000000: Add login feature", '- 0000001:   Add "로그인"  ',
            "No commits found.",
        ])

    def test_d10_invalid_arguments_and_quotes(self):
        """T-CLI-03: 공백 인자, 빈 인자, 따옴표 오류 및 인자 개수 오류를 거부한다."""
        invalid = [
            "INIT Alice Kim", 'INIT ""', 'INIT " \t "', 'INIT "Alice',
            "COMMIT Add login", 'COMMIT ""', 'COMMIT "  "', "COMMIT 'not closed",
            "COMMIT", "BRANCH", "SWITCH", "PATH 0000000", 'PATH "" 0000000',
            "ANCESTORS 0000000 extra", 'SEARCH ""', 'SEARCH " \t "',
        ]
        output = self._run(invalid + ["INIT Alice", "COMMIT Root", "exit"])
        self.assertEqual(output, ["Invalid args"] * len(invalid) + [
            "Initialized repository.", "Current branch: main", "Current user: Alice",
            "[main 0000000] Root",
        ])

    def test_options(self):
        """T-CLI-04: 정렬·작성자 옵션의 대소문자와 따옴표 값 및 출력 형식을 검증한다."""
        timestamps = iter([TIMESTAMP + timedelta(seconds=1), TIMESTAMP])
        session = Session(
            hash_generator=HashGenerator(candidate=lambda *args: "0000000"),
            clock=lambda: next(timestamps),
        )
        output = self._run([
            "INIT Alice", "COMMIT First", 'INIT "Alice Kim"', "COMMIT Second",
            "LOG --sort-by=date", "LOG --SORT-BY=AuThOr", "SEARCH --author=Alice",
            'SEARCH --AUTHOR="Alice Kim"', 'SEARCH --author=" alice KIM "', "exit",
        ], session)
        self.assertEqual(output, [
            "Initialized repository.", "Current branch: main", "Current user: Alice",
            "[main 0000000] First",
            "Reinitialized existing repository.", "Current branch: main", "Current user: Alice Kim",
            "[main 0000001] Second",
            "commit 0000001 (Alice Kim, 2026-12-22 10:00:00)", "Second",
            "commit 0000000 (Alice, 2026-12-22 10:00:01)", "First",
            "commit 0000000 (Alice, 2026-12-22 10:00:01)", "First",
            "commit 0000001 (Alice Kim, 2026-12-22 10:00:00)", "Second",
            "Found 1 commit:", "- 0000000: First",
            "Found 1 commit:", "- 0000001: Second",
            "Found 1 commit:", "- 0000001: Second",
        ])

    def test_d21_option_and_argument_validation_order(self):
        """T-CLI-04·05: 옵션·인자 형식은 INIT 여부보다 먼저 검사한다."""
        invalid = [
            "LOG --sort-by=size", "LOG --sort-by", "LOG --sort-by=", "LOG extra",
            "LOG --sort-by=date --sort-by=author", "LOG --author=Alice",
            "SEARCH --author=", "SEARCH --author", "SEARCH -author=x",
            "SEARCH --author=Alice --author=Bob", "SEARCH --sort-by=date",
            'SEARCH --author="  "', 'LOG " "',
            'BRANCH ""', 'SWITCH " "', "exit now", '""', "quit now",
        ]
        valid = ["LOG", "LOG --SORT-BY=DATE", "SEARCH --author=Alice", "COMMIT -message"]
        output = self._run(invalid + valid + ["INIT -Alice", "COMMIT -message", "exit"])
        self.assertEqual(output, ["Invalid args"] * len(invalid) + ["Not initialized"] * len(valid) + [
            "Initialized repository.", "Current branch: main", "Current user: -Alice",
            "[main 0000000] -message",
        ])

    def test_d21_search_hyphen_keywords(self):
        """T-CLI-04: D-21의 하이픈 키워드, 옵션 오타, 구분자 및 검사 순서를 검증한다."""
        invalid = [
            "SEARCH", "SEARCH --", "SEARCH --auther=x", "SEARCH --force",
            "SEARCH -author", "SEARCH -AUTHOR=Alice", "SEARCH -author=",
            "SEARCH --author=", 'SEARCH --AUTHOR="  "',
            "SEARCH -fix login", "SEARCH --author=Alice login", "SEARCH login --",
            "SEARCH -- --force extra", "SEARCH one two three", 'SEARCH ""', 'SEARCH "  "',
            'SEARCH -- ""', 'SEARCH -- " \t "', 'SEARCH "" login',
        ]
        queries = [
            "SEARCH -fix", "SEARCH -", "SEARCH -1", 'SEARCH "-fix login"',
            "SEARCH -- --force", "SEARCH -- --author=Alice", "SEARCH --AUTHOR=Alice",
            "SEARCH -- -author=x", "SEARCH -- -author", "SEARCH -- login",
            "SEARCH -- --", "SEARCH -- --auther=x", 'SEARCH -- "-fix login"',
            "SEARCH -missing", "SEARCH -authors",
        ]
        output = self._run(invalid + queries + [
            "INIT Alice", 'COMMIT "Fix -fix login"', 'COMMIT "Add -1 -"', 'COMMIT "Use --force"',
            "INIT Bob", 'COMMIT "Add --author=Alice"', 'COMMIT "Record -author=x"',
            'COMMIT "Record -author"', 'COMMIT "Literal --auther=x --"',
        ] + invalid + queries + ["exit"])
        self.assertEqual(output, ["Invalid args"] * len(invalid) + ["Not initialized"] * len(queries) + [
            "Initialized repository.", "Current branch: main", "Current user: Alice",
            "[main 0000000] Fix -fix login", "[main 0000001] Add -1 -", "[main 0000002] Use --force",
            "Reinitialized existing repository.", "Current branch: main", "Current user: Bob",
            "[main 0000003] Add --author=Alice", "[main 0000004] Record -author=x",
            "[main 0000005] Record -author", "[main 0000006] Literal --auther=x --",
        ] + ["Invalid args"] * len(invalid) + [
            "Found 1 commit:", "- 0000000: Fix -fix login",
            "Found 1 commit:", "- 0000001: Add -1 -",
            "Found 1 commit:", "- 0000001: Add -1 -",
            "Found 1 commit:", "- 0000000: Fix -fix login",
            "Found 1 commit:", "- 0000002: Use --force",
            "Found 1 commit:", "- 0000003: Add --author=Alice",
            "Found 3 commits:", "- 0000000: Fix -fix login", "- 0000001: Add -1 -", "- 0000002: Use --force",
            "Found 1 commit:", "- 0000004: Record -author=x",
            "Found 1 commit:", "- 0000005: Record -author",
            "Found 1 commit:", "- 0000000: Fix -fix login",
            "Found 1 commit:", "- 0000006: Literal --auther=x --",
            "Found 1 commit:", "- 0000006: Literal --auther=x --",
            "Found 1 commit:", "- 0000000: Fix -fix login",
            "No commits found.", "No commits found.",
        ])

    def test_d21_author_value_passthrough(self):
        """T-CLI-04: 작성자 옵션의 값은 양끝 공백과 대소문자까지 그대로 전달된다."""
        session = _session()
        session.init("Alice")
        with mock.patch.object(session.repository, "search_author", return_value=[]) as search:
            output = self._run(['SEARCH --AuThOr="  ALice = Kim  "', "exit"], session)
        search.assert_called_once_with("  ALice = Kim  ")
        self.assertEqual(output, ["No commits found."])

    def test_standard_errors_and_continuation(self):
        """T-CLI-05: 표준 오류 문구와 각 오류 직후 명령의 정상 동작을 검증한다."""
        output = self._run([
            "LOG", "INIT Alice", "BRANCH feature", "COMMIT Root", "BRANCH feature",
            "BRANCH feature", "SWITCH feature", "SWITCH missing", "SWITCH feature",
            "PATH missing 0000000", "PATH 0000000 0000000",
            "ANCESTORS missing", "ANCESTORS 0000000", "unknown", "COMMIT Child",
            "BRANCH -invalid", "SEARCH Child", "LOG extra", "ANCESTORS 0000001", "exit",
        ])
        self.assertEqual(output, [
            "Not initialized",
            "Initialized repository.", "Current branch: main", "Current user: Alice",
            "No commits yet", "[main 0000000] Root", "Created branch: feature",
            "Branch already exists: feature", "Switched to branch: feature",
            "Unknown branch: missing", "Already on: feature",
            "Unknown commit: missing", "Path: 0000000",
            "Unknown commit: missing", "No ancestors", "Unknown command: unknown",
            "[feature 0000001] Child", "Invalid args", "Found 1 commit:", "- 0000001: Child",
            "Invalid args", "Ancestors of 0000001 (1):", "- 0000000: Root",
        ])

    def test_d22_hash_exhaustion_keeps_repl_running(self):
        """T-CLI-05: 실제 해시 고갈 오류를 출력한 뒤에도 LOG 명령이 동작한다."""
        output = self._run(
            ["INIT Alice"] + ["COMMIT Fill"] * 16 + ["COMMIT Exhausted", "LOG", "exit"],
            _session(width=1),
        )
        expected = ["Initialized repository.", "Current branch: main", "Current user: Alice"]
        expected.extend(f"[main {h}] Fill" for h in "0123456789abcdef")
        expected.append("Hash space exhausted")
        for h in "0123456789abcdef":
            expected.extend([f"commit {h} (Alice, 2026-12-22 10:00:00) [main]", "Fill"])
        self.assertEqual(output, expected)

    def test_d21_repository_checks_after_initialization(self):
        """T-CLI-05: 브랜치 이름의 저장소 검사와 CLI 인자 검사의 순서를 확인한다."""
        output = self._run([
            'BRANCH "two words"', "BRANCH -invalid", "INIT Alice",
            'BRANCH "two words"', "BRANCH -invalid", "BRANCH main", "LOG", "exit",
        ])
        self.assertEqual(output, [
            "Not initialized", "Not initialized",
            "Initialized repository.", "Current branch: main", "Current user: Alice",
            "Invalid args", "Invalid args", "No commits yet", "No commits yet",
        ])

    def test_d17_prompts_blank_lines_and_exit(self):
        """T-CLI-06: 정확한 프롬프트, 빈 줄 무시와 exit·quit의 종료를 확인한다."""
        for exit_command in ("exit", "QUIT", "ExIt"):
            with self.subTest(exit_command=exit_command):
                self.assertEqual(self._run([
                    "", " \t ", "\u3000", "exit now", '""', 'UNKNOWN "broken',
                    'UNKNOWN ""', exit_command,
                ]), ["Invalid args", "Invalid args", "Invalid args", "Unknown command: unknown"])

    def test_d17_eof(self):
        """T-CLI-06: 입력 중 EOF는 빈 줄을 한 번 출력하고 종료한다."""
        self.assertEqual(self._run(["", EOFError()]), [""])

    def test_d17_interrupt_during_input(self):
        """T-CLI-06: 입력 중 Ctrl-C는 빈 줄을 한 번 출력하고 종료한다."""
        self.assertEqual(self._run(["INIT Alice", KeyboardInterrupt()]), [
            "Initialized repository.", "Current branch: main", "Current user: Alice", "",
        ])

    def test_d17_interrupt_during_command(self):
        """T-CLI-06: 명령 실행 중 Ctrl-C도 빈 줄을 한 번 출력하고 종료한다."""
        session = Session(clock=mock.Mock(side_effect=KeyboardInterrupt()))
        self.assertEqual(self._run(["INIT Alice", "COMMIT Root"], session), [
            "Initialized repository.", "Current branch: main", "Current user: Alice", "",
        ])

    def test_d22_unexpected_exception_propagates(self):
        """T-CLI-05: 표준 오류 외의 명령 실행 예외는 호출자에게 전파한다."""
        for error in (ValueError("broken"), RuntimeError("broken"), EOFError("broken")):
            with self.subTest(error=error):
                session = Session(clock=mock.Mock(side_effect=error))
                input_fn = mock.Mock(side_effect=["INIT Alice", "COMMIT Root"])
                output = []
                with self.assertRaises(type(error)) as caught:
                    run_repl(input_fn, output.append, session)
                self.assertIs(caught.exception, error)
                self.assertEqual(output, [
                    "Initialized repository.", "Current branch: main", "Current user: Alice",
                ])

    def test_no_path(self):
        """T-CLI-07: 비연결 그래프를 주입하면 PATH가 정확히 No path를 출력한다."""
        session = _session()
        session.init("Alice")
        for commit_hash, parents in G_DISJOINT.items():
            session.repository.add_commit(Commit(
                commit_hash, "Graph node", "Alice", TIMESTAMP, parents, "main",
            ))
        self.assertEqual(self._run([f"PATH {X1} {X2}", "exit"], session), ["No path"])
