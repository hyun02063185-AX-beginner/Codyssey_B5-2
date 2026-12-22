"""Mini Git의 명령 해석, 실행 및 대화형 입출력을 담당한다."""

import shlex
from typing import Callable

from minigit.errors import (
    HASH_SPACE_EXHAUSTED, INVALID_ARGS, MiniGitError, unknown_command,
)
from minigit.hashing import HashSpaceExhausted
from minigit.models import Commit
from minigit.repository import Session


_ARG_COUNTS = {
    "init": (1,), "branch": (1,), "switch": (1,), "commit": (1,),
    "log": (0, 1), "path": (2,), "ancestors": (1,), "search": (1, 2),
    "exit": (0,), "quit": (0,),
}


def _option_value(argument: str, name: str) -> str:
    """옵션 이름과 등호를 확인하고 비어 있지 않은 원래 값을 반환한다."""
    option, separator, value = argument.partition("=")
    if option.casefold() != name or not separator or not value.strip():
        raise MiniGitError(INVALID_ARGS)
    return value


def _parse_search(args: list[str]) -> tuple[str, list[str]]:
    """인자 개수와 공백 검사 후 SEARCH의 옵션·키워드를 구분한다."""
    if len(args) == 2:
        if args[0] != "--":
            raise MiniGitError(INVALID_ARGS)
        return "search_keyword", [args[1]]

    argument = args[0]
    if argument.startswith("--"):
        return "search_author", [_option_value(argument, "--author")]
    if argument.partition("=")[0].casefold() == "-author":
        raise MiniGitError(INVALID_ARGS)
    return "search_keyword", args


def _parse(line: str) -> tuple[str, list[str]] | None:
    """따옴표, 명령 이름, 인자 개수·형식을 순서대로 검사한다."""
    if not line.strip():
        return None
    try:
        tokens = shlex.split(line)
    except ValueError:
        raise MiniGitError(INVALID_ARGS) from None

    command = tokens[0].casefold()
    if not command.strip():
        raise MiniGitError(INVALID_ARGS)
    if command not in _ARG_COUNTS:
        raise unknown_command(command)
    args = tokens[1:]
    if len(args) not in _ARG_COUNTS[command] or any(not arg.strip() for arg in args):
        raise MiniGitError(INVALID_ARGS)

    if command == "log" and args:
        value = _option_value(args[0], "--sort-by").casefold()
        if value not in ("date", "author"):
            raise MiniGitError(INVALID_ARGS)
        args = [value]
    elif command == "search":
        return _parse_search(args)
    return command, args


def _format_log(commits: list[Commit], include_branch: bool) -> list[str]:
    """커밋당 헤더와 메시지를 출력 형식에 맞춘다."""
    lines = []
    for commit in commits:
        timestamp = commit.timestamp.replace(tzinfo=None).isoformat(sep=" ", timespec="seconds")
        header = f"commit {commit.hash} ({commit.author}, {timestamp})"
        if include_branch:
            header += f" [{commit.branch}]"
        lines.extend([header, commit.message])
    return lines


def _format_items(commits: list[Commit]) -> list[str]:
    """검색 결과와 조상 목록에서 공통으로 사용하는 커밋 항목을 만든다."""
    return [f"- {commit.hash}: {commit.message}" for commit in commits]


def _format_search(commits: list[Commit]) -> list[str]:
    """검색 결과 개수에 맞는 헤더와 커밋 항목을 만든다."""
    if not commits:
        return ["No commits found."]
    noun = "commit" if len(commits) == 1 else "commits"
    return [f"Found {len(commits)} {noun}:"] + _format_items(commits)


def _execute(session: Session, command: str, args: list[str]) -> list[str]:
    """검증된 명령을 실행하고 사용자에게 표시할 결과를 반환한다."""
    if command == "init":
        reinitialized = session.init(args[0])
        repo = session.repository
        first = "Reinitialized existing repository." if reinitialized else "Initialized repository."
        return [first, f"Current branch: {repo.current_branch}", f"Current user: {repo.current_user}"]

    repo = session.repository
    if command == "branch":
        repo.create_branch(args[0])
        return [f"Created branch: {args[0]}"]
    if command == "switch":
        switched = repo.switch_branch(args[0])
        return [f"Switched to branch: {args[0]}" if switched else f"Already on: {args[0]}"]
    if command == "commit":
        commit = repo.commit(args[0])
        return [f"[{commit.branch} {commit.hash}] {commit.message}"]
    if command == "log":
        return _format_log(repo.log(*args), include_branch=not args)
    if command == "path":
        path = repo.path(*args)
        return ["No path" if path is None else "Path: " + " -> ".join(path)]
    if command == "ancestors":
        commits = repo.ancestors(args[0])
        if not commits:
            return ["No ancestors"]
        return [f"Ancestors of {args[0]} ({len(commits)}):"] + _format_items(commits)
    if command == "search_keyword":
        return _format_search(repo.search_keyword(args[0]))
    if command == "search_author":
        return _format_search(repo.search_author(args[0]))
    raise RuntimeError(f"Unhandled command: {command}")


def run_repl(
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
    session: Session | None = None,
) -> None:
    """명령을 반복 실행하며 표준 오류는 출력하고 EOF·Ctrl-C에서 종료한다."""
    if session is None:
        session = Session()
    try:
        while True:
            try:
                line = input_fn("mini-git> ")
            except EOFError:
                break
            try:
                parsed = _parse(line)
                if parsed is None:
                    continue
                command, args = parsed
                if command in ("exit", "quit"):
                    return
                lines = _execute(session, command, args)
            except MiniGitError as error:
                lines = [str(error)]
            except HashSpaceExhausted:
                lines = [HASH_SPACE_EXHAUSTED]
            for line in lines:
                output_fn(line)
    except KeyboardInterrupt:
        pass
    output_fn("")
