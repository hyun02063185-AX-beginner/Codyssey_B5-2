"""Python 버전을 확인하고 Mini Git의 대화형 프로그램을 실행한다."""

import sys


def main():
    """실행 환경을 준비하고 REPL의 종료 코드를 반환한다."""
    if sys.version_info < (3, 10):
        print("Python 3.10 or later is required.", file=sys.stderr)
        return 1

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(errors="surrogateescape")

    from minigit.cli import run_repl

    run_repl()
    return 0


if __name__ == "__main__":
    sys.exit(main())
