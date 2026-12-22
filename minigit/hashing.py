"""고정 폭의 세션 내 유일 해시를 발급한다."""

from datetime import datetime
import hashlib
from typing import Callable


class HashSpaceExhausted(Exception):
    """해시 발급 범위의 모든 값을 사용했을 때 발생한다."""


def _default_candidate(counter: int, author: str, message: str, timestamp: datetime) -> str:
    """설계에서 정한 입력 형식으로 SHA-1 후보를 계산한다."""
    data = f"{counter}:{author}:{message}:{timestamp.isoformat()}"
    return hashlib.sha1(data.encode("utf-8", errors="surrogatepass")).hexdigest()


class HashGenerator:
    """한 세션에서 해시를 중복 없이 발급하고 충돌 시 선형 탐사한다."""

    def __init__(
        self,
        *,
        width: int = 7,
        candidate: Callable[[int, str, str, datetime], str] | None = None,
    ) -> None:
        """발급 폭과 시험용 후보 생성 함수를 설정한다."""
        if type(width) is not int or not 1 <= width <= 40:
            raise ValueError("width must be an integer between 1 and 40")
        self._width = width
        self._capacity = 16 ** width
        self._candidate = _default_candidate if candidate is None else candidate
        self._counter = 0
        self._issued: set[str] = set()

    def issue(self, message: str, author: str, timestamp: datetime) -> str:
        """고정 폭 소문자 해시를 발급한다.

        후보 계산 및 검증 이후 탐사는 평균 O(1) (낮은 점유율),
        최악 O(16^width) 시간이다. 발급 범위가 고갈되면 예외를 올린다.
        """
        self._counter += 1
        if len(self._issued) == self._capacity:
            raise HashSpaceExhausted("Hash space exhausted")

        candidate = self._candidate(self._counter, author, message, timestamp)
        if (
            not isinstance(candidate, str)
            or len(candidate) < self._width
            or any(char not in "0123456789abcdefABCDEF" for char in candidate)
        ):
            raise ValueError("candidate must be a hexadecimal string of sufficient length")

        value = int(candidate[:self._width], 16)
        commit_hash = f"{value:0{self._width}x}"
        while commit_hash in self._issued:
            value = (value + 1) % self._capacity
            commit_hash = f"{value:0{self._width}x}"

        self._issued.add(commit_hash)
        return commit_hash
