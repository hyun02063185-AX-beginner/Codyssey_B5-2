"""커밋의 불변 데이터 모델."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Commit:
    """커밋 정보와 생성 당시 브랜치, 순서가 있는 부모 튜플을 저장한다."""

    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...]
    branch: str

    def __post_init__(self) -> None:
        """부모 목록이 불변 튜플인지 O(1) 시간에 검사한다."""
        if not isinstance(self.parents, tuple):
            raise TypeError("parents must be a tuple")
