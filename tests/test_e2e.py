"""실제 main.py 프로세스와 버전·문자 처리의 종단 시험."""

from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
import io
import os
from pathlib import Path
import queue
import re
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
TIMEOUT = 10
PROMPT = "mini-git> "


class _ReplProcess:
    """프롬프트 단위로 실제 REPL과 통신하고 시간 초과 시 프로세스를 정리한다."""

    def __init__(self, case, encoding="utf-8"):
        env = dict(os.environ, PYTHONIOENCODING=encoding, PYTHONDONTWRITEBYTECODE="1")
        self.process = subprocess.Popen(
            [sys.executable, "main.py"], cwd=ROOT, env=env,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8",
        )
        self._characters = queue.Queue()
        self._reader = threading.Thread(target=self._read_stdout, daemon=True)
        case.addCleanup(self.close)
        self._reader.start()

    def _read_stdout(self):
        # 프롬프트에는 개행이 없으므로 readline 대신 한 문자씩 전달한다.
        try:
            while True:
                char = self.process.stdout.read(1)
                if not char:
                    break
                self._characters.put(char)
        except Exception as error:
            self._characters.put(error)
        finally:
            self._characters.put(None)

    def _next_character(self, deadline):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise AssertionError("REPL output timed out")
        try:
            item = self._characters.get(timeout=remaining)
        except queue.Empty:
            raise AssertionError("REPL output timed out") from None
        if isinstance(item, Exception):
            raise item
        return item

    def read_prompt(self):
        """출력 줄을 모아 다음 프롬프트가 도착하면 반환한다."""
        deadline = time.monotonic() + TIMEOUT
        lines = []
        line = ""
        while True:
            char = self._next_character(deadline)
            if char is None:
                raise AssertionError(f"REPL ended before prompt: {lines!r} {line!r}")
            if char == "\n":
                lines.append(line)
                line = ""
            else:
                line += char
                if line == PROMPT:
                    return lines

    def _send(self, command):
        data = command.encode("utf-8") if isinstance(command, str) else command
        self.process.stdin.buffer.write(data + b"\n")
        self.process.stdin.buffer.flush()

    def command(self, command):
        """명령 한 개를 보내고 다음 프롬프트까지의 출력을 반환한다."""
        self._send(command)
        return self.read_prompt()

    def finish(self):
        """exit를 보내고 제한 시간 안에 종료 코드와 남은 출력을 수집한다."""
        self._send("exit")
        code = self.process.wait(timeout=TIMEOUT)
        deadline = time.monotonic() + TIMEOUT
        tail = []
        while True:
            char = self._next_character(deadline)
            if char is None:
                break
            tail.append(char)
        return code, "".join(tail), self.process.stderr.read()

    def close(self):
        """시험 성공·실패와 관계없이 자식 프로세스와 파이프를 정리한다."""
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait(timeout=TIMEOUT)
        if self._reader.ident is not None:
            self._reader.join(timeout=TIMEOUT)
            if self._reader.is_alive():
                raise AssertionError("REPL output reader did not finish")
        self.process.stdin.close()
        self.process.stdout.close()
        self.process.stderr.close()


class TestEndToEnd(unittest.TestCase):
    def _commit_hash(self, lines, branch, message):
        self.assertEqual(len(lines), 1)
        pattern = rf"\[{re.escape(branch)} ([0-9a-f]{{7}})\] {re.escape(message)}"
        match = re.fullmatch(pattern, lines[0])
        self.assertIsNotNone(match, lines[0])
        return match.group(1)

    def _log_entries(self, lines, include_branch):
        self.assertEqual(len(lines) % 2, 0)
        pattern = r"commit ([0-9a-f]{7}) \(([^,]+), (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\)"
        if include_branch:
            pattern += r" \[([^\]]+)\]"
        entries = []
        for header, message in zip(lines[::2], lines[1::2]):
            match = re.fullmatch(pattern, header)
            self.assertIsNotNone(match, header)
            commit_hash, author, stamp = match.group(1, 2, 3)
            branch = match.group(4) if include_branch else None
            entries.append((commit_hash, author, datetime.fromisoformat(stamp), branch, message))
        return entries

    def test_interactive_mission(self):
        """T-E2E-01, T-E2E-02, T-E2E-03, T-E2E-04, T-E2E-05, T-E2E-06, T-E2E-07: 필수 명령을 종단 검증한다."""
        repl = _ReplProcess(self)
        self.assertEqual(repl.read_prompt(), [])
        self.assertEqual(repl.command("INIT Bob"), [
            "Initialized repository.", "Current branch: main", "Current user: Bob",
        ])
        root_message = "Add login feature"
        root = self._commit_hash(repl.command(f'COMMIT "{root_message}"'), "main", root_message)
        self.assertEqual(repl.command("BRANCH feature"), ["Created branch: feature"])
        self.assertEqual(repl.command("SWITCH feature"), ["Switched to branch: feature"])
        self.assertEqual(repl.command("INIT Alice"), [
            "Reinitialized existing repository.", "Current branch: feature", "Current user: Alice",
        ])
        feature_message = 'Add login "한글"'
        feature = self._commit_hash(repl.command(f"COMMIT '{feature_message}'"), "feature", feature_message)
        self.assertEqual(repl.command("SWITCH main"), ["Switched to branch: main"])
        self.assertEqual(repl.command("INIT alice"), [
            "Reinitialized existing repository.", "Current branch: main", "Current user: alice",
        ])
        main_message = "Fix login"
        main = self._commit_hash(repl.command(f'COMMIT "{main_message}"'), "main", main_message)
        self.assertEqual(len({root, feature, main}), 3)

        log = self._log_entries(repl.command("LOG"), include_branch=True)
        self.assertEqual([(h, author, branch, message) for h, author, _, branch, message in log], [
            (root, "Bob", "main", root_message),
            (feature, "Alice", "feature", feature_message),
            (main, "alice", "main", main_message),
        ])
        without_branch = [(h, author, stamp, None, msg) for h, author, stamp, _, msg in log]
        by_date = self._log_entries(repl.command("LOG --sort-by=date"), include_branch=False)
        self.assertCountEqual(by_date, without_branch)
        for first, second in zip(by_date, by_date[1:]):
            self.assertLessEqual(first[2], second[2])
        self.assertEqual(
            self._log_entries(repl.command("LOG --sort-by=author"), include_branch=False),
            [without_branch[1], without_branch[2], without_branch[0]],
        )

        root_item = f"- {root}: {root_message}"
        feature_item = f"- {feature}: {feature_message}"
        main_item = f"- {main}: {main_message}"
        self.assertEqual(repl.command("SEARCH login"), ["Found 3 commits:", root_item, feature_item, main_item])
        self.assertEqual(repl.command('SEARCH "add login"'), ["Found 2 commits:", root_item, feature_item])
        self.assertEqual(repl.command("SEARCH none"), ["No commits found."])
        self.assertEqual(repl.command("SEARCH --author=Alice"), ["Found 2 commits:", feature_item, main_item])
        self.assertEqual(repl.command("SEARCH --author=bob"), ["Found 1 commit:", root_item])

        self.assertEqual(repl.command(f"PATH {feature} {main}"), [f"Path: {feature} -> {root} -> {main}"])
        self.assertEqual(repl.command(f"ANCESTORS {feature}"), [f"Ancestors of {feature} (1):", root_item])
        self.assertEqual(repl.command(f"ANCESTORS {main}"), [f"Ancestors of {main} (1):", root_item])
        self.assertEqual(repl.command(f"ANCESTORS {root}"), ["No ancestors"])
        self.assertEqual(repl.command(f"PATH missing {root}"), ["Unknown commit: missing"])
        self.assertEqual(repl.command("ANCESTORS missing"), ["Unknown commit: missing"])

        hyphen_message = "Use --force -fix"
        hyphen_hash = self._commit_hash(repl.command(f'COMMIT "{hyphen_message}"'), "main", hyphen_message)
        hyphen_item = f"- {hyphen_hash}: {hyphen_message}"
        self.assertEqual(repl.command("SEARCH -fix"), ["Found 1 commit:", hyphen_item])
        self.assertEqual(repl.command("SEARCH -- --force"), ["Found 1 commit:", hyphen_item])

        # 잘못된 UTF-8 바이트도 surrogateescape로 읽어 표시하고 이후 명령을 처리한다.
        escaped = r"bad \udcff"
        bad_hash = self._commit_hash(repl.command(b'COMMIT "bad \xff"'), "main", escaped)
        self.assertEqual(repl.command(b'SEARCH "bad \xff"'), ["Found 1 commit:", f"- {bad_hash}: {escaped}"])
        self.assertEqual(repl.finish(), (0, "", ""))

    def test_d22_ascii_output(self):
        """T-E2E-01, T-E2E-05: ASCII 환경에서도 한글 입력을 이스케이프하고 REPL을 지속한다."""
        repl = _ReplProcess(self, encoding="ascii")
        self.assertEqual(repl.read_prompt(), [])
        self.assertEqual(repl.command("INIT Alice"), [
            "Initialized repository.", "Current branch: main", "Current user: Alice",
        ])
        message = "한글 메시지"
        # ASCII 입력에서 UTF-8 바이트를 surrogateescape로 보존한 뒤 출력한다.
        escaped = message.encode("utf-8").decode("ascii", errors="surrogateescape")
        escaped = escaped.encode("ascii", errors="backslashreplace").decode("ascii")
        commit_hash = self._commit_hash(repl.command(f'COMMIT "{message}"'), "main", escaped)
        self.assertEqual(repl.command(f'SEARCH "{message}"'), ["Found 1 commit:", f"- {commit_hash}: {escaped}"])
        self.assertEqual(repl.finish(), (0, "", ""))

    def test_minimum_python_version(self):
        """T-E2E-01, R-CON-01: 3.9로 대체한 버전에서 패키지 import 전에 종료한다."""
        code = compile((ROOT / "main.py").read_bytes(), str(ROOT / "main.py"), "exec")
        stderr = io.StringIO()
        stdout = io.StringIO()
        with mock.patch.object(sys, "version_info", (3, 9, 0)), \
                mock.patch("builtins.__import__", wraps=__import__) as imports, \
                redirect_stdout(stdout), redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as caught:
                exec(code, {"__name__": "__main__"})
        self.assertEqual(caught.exception.code, 1)
        self.assertEqual(stderr.getvalue(), "Python 3.10 or later is required.\n")
        self.assertEqual(stdout.getvalue(), "")
        self.assertFalse(any(call.args[0].startswith("minigit") for call in imports.call_args_list))
