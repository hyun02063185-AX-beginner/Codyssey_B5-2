"""사용자에게 표시할 표준 오류 메시지를 정의한다."""


INVALID_ARGS = "Invalid args"
NOT_INITIALIZED = "Not initialized"
NO_COMMITS_YET = "No commits yet"
HASH_SPACE_EXHAUSTED = "Hash space exhausted"


class MiniGitError(Exception):
    """문자열 변환 시 사용자에게 표시할 표준 오류 메시지를 반환한다."""


def unknown_branch(name: str) -> MiniGitError:
    """등록되지 않은 브랜치 이름을 포함한 오류를 O(len(name)) 시간에 만든다."""
    return MiniGitError(f"Unknown branch: {name}")


def unknown_commit(commit_hash: str) -> MiniGitError:
    """등록되지 않은 해시를 포함한 오류를 O(len(commit_hash)) 시간에 만든다."""
    return MiniGitError(f"Unknown commit: {commit_hash}")


def branch_exists(name: str) -> MiniGitError:
    """이미 존재하는 브랜치 이름을 포함한 오류를 O(len(name)) 시간에 만든다."""
    return MiniGitError(f"Branch already exists: {name}")


def unknown_command(name: str) -> MiniGitError:
    """등록되지 않은 명령 이름을 포함한 오류를 O(len(name)) 시간에 만든다."""
    return MiniGitError(f"Unknown command: {name}")
