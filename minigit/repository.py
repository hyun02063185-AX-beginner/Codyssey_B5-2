"""세션과 저장소의 상태 관리 및 알고리즘·역색인 통합을 담당한다."""

from datetime import datetime
from typing import Callable

from minigit.algorithms.ancestors import ancestors as find_ancestors
from minigit.algorithms.dag import topological_order
from minigit.algorithms.path import shortest_path
from minigit.algorithms.sorting import merge_sort
from minigit.errors import (
    INVALID_ARGS, NOT_INITIALIZED, NO_COMMITS_YET, MiniGitError,
    branch_exists, unknown_branch, unknown_commit,
)
from minigit.hashing import HashGenerator
from minigit.index import InvertedIndex, normalize_author, search_keywords, tokenize
from minigit.models import Commit


class Session:
    """세션 단위 해시 생성기와 시계, 초기화된 저장소를 보관한다."""

    def __init__(
        self,
        *,
        hash_generator: HashGenerator | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        """생성기와 시계를 설정하고 초기화 전 상태로 시작한다."""
        self._hashgen = HashGenerator() if hash_generator is None else hash_generator
        self._clock = datetime.now if clock is None else clock
        self._repository: Repository | None = None

    def init(self, user_name: str) -> bool:
        """최초 초기화는 False, 사용자만 변경하는 반복 초기화는 True를 반환한다.

        사용자명 길이에 대해 O(len(user_name)) 시간이다.
        """
        if self._repository is None:
            self._repository = Repository(
                user_name, hash_generator=self._hashgen, clock=self._clock,
            )
            return False
        self._repository.set_user(user_name)
        return True

    @property
    def repository(self) -> "Repository":
        """초기화된 저장소를 O(1) 시간에 반환하고 없으면 오류를 올린다."""
        if self._repository is None:
            raise MiniGitError(NOT_INITIALIZED)
        return self._repository


class Repository:
    """불변 커밋의 DAG, 브랜치 포인터, 현재 사용자와 두 역색인을 관리한다."""

    def __init__(
        self,
        user_name: str,
        *,
        hash_generator: HashGenerator,
        clock: Callable[[], datetime],
    ) -> None:
        """빈 main 브랜치와 사용자를 설정한다. 시간은 O(len(user_name))이다."""
        self.set_user(user_name)
        self._commits: dict[str, Commit] = {}
        self._branches: dict[str, str | None] = {"main": None}
        self._head = "main"
        self._keyword_index = InvertedIndex()
        self._author_index = InvertedIndex()
        self._hashgen = hash_generator
        self._clock = clock

    @property
    def current_branch(self) -> str:
        """현재 브랜치 이름을 O(1) 시간에 반환한다."""
        return self._head

    @property
    def current_user(self) -> str:
        """현재 사용자의 원래 이름을 O(1) 시간에 반환한다."""
        return self._user

    @property
    def branches(self) -> dict[str, str | None]:
        """브랜치 포인터의 복사본을 반환한다. 브랜치 수 B에 대해 O(B) 시간이다."""
        return self._branches.copy()

    def set_user(self, name: str) -> None:
        """빈 이름은 거부하고 이름 원문을 저장한다. 시간은 O(len(name))이다."""
        if not name.strip():
            raise MiniGitError(INVALID_ARGS)
        self._user = name

    def create_branch(self, name: str) -> None:
        """이름 검사 후 빈 HEAD와 중복을 검사하고 현재 tip에 브랜치를 만든다.

        이름 검사에 O(len(name)), 해시맵 조회와 갱신에 평균 O(1) 시간이다.
        """
        if not name or name.startswith("-") or any(char.isspace() for char in name):
            raise MiniGitError(INVALID_ARGS)
        tip = self._branches[self._head]
        if tip is None:
            raise MiniGitError(NO_COMMITS_YET)
        if name in self._branches:
            raise branch_exists(name)
        self._branches[name] = tip

    def switch_branch(self, name: str) -> bool:
        """HEAD를 전환하면 True, 이미 현재 브랜치이면 False를 반환한다.

        해시맵 조회 기준 평균 O(1) 시간이다.
        """
        if name not in self._branches:
            raise unknown_branch(name)
        if name == self._head:
            return False
        self._head = name
        return True

    def commit(self, message: str) -> Commit:
        """현재 tip을 부모로 커밋을 생성하고 현재 브랜치 포인터를 전진시킨다.

        해시 발급 비용을 제외하면 메시지와 작성자 길이에 비례하는 시간이다.
        """
        if not message.strip():
            raise MiniGitError(INVALID_ARGS)
        tip = self._branches[self._head]
        timestamp = self._clock()
        commit_hash = self._hashgen.issue(message, self._user, timestamp)
        new_commit = Commit(
            hash=commit_hash, message=message, author=self._user,
            timestamp=timestamp, parents=() if tip is None else (tip,),
            branch=self._head,
        )
        self.add_commit(new_commit)
        self._branches[self._head] = new_commit.hash
        return new_commit

    def add_commit(self, commit: Commit) -> None:
        """부모와 해시를 검증하고 커밋 및 두 역색인을 갱신한다.

        미등록 부모와 중복 해시는 ValueError이다. 평균 시간은 부모 수와
        메시지·작성자 길이의 합에 비례한다.
        """
        if commit.hash in self._commits:
            raise ValueError(f"Duplicate commit hash: {commit.hash}")
        for parent in commit.parents:
            if parent not in self._commits:
                raise ValueError(f"Unknown parent: {parent}")

        # 모든 검증과 색인 키 계산을 끝낸 뒤에 저장 상태를 갱신한다.
        tokens = tokenize(commit.message)
        author_key = normalize_author(commit.author)
        self._commits[commit.hash] = commit
        for token in tokens:
            self._keyword_index.add(token, commit.hash)
        self._author_index.add(author_key, commit.hash)

    def get_commit(self, commit_hash: str) -> Commit:
        """해시가 정확히 일치하는 커밋을 평균 O(1) 시간에 조회한다."""
        try:
            return self._commits[commit_hash]
        except KeyError:
            raise unknown_commit(commit_hash) from None

    def _parents(self) -> dict[str, tuple[str, ...]]:
        """알고리즘에 전달할 부모 매핑을 생성 순서대로 만든다."""
        return {commit_hash: commit.parents for commit_hash, commit in self._commits.items()}

    def log(self, sort_by: str | None = None) -> list[Commit]:
        """모든 커밋을 위상 순서 또는 날짜·작성자 정렬 순서로 반환한다.

        기본 순서는 O(V + E), 정렬 옵션은 추가 O(V log V) 시간이다.
        """
        if sort_by not in (None, "date", "author"):
            raise MiniGitError(INVALID_ARGS)
        if not self._commits:
            raise MiniGitError(NO_COMMITS_YET)
        commits = [self._commits[h] for h in topological_order(self._parents())]
        if sort_by == "date":
            return merge_sort(commits, key=lambda commit: commit.timestamp)
        if sort_by == "author":
            return merge_sort(commits, key=lambda commit: (commit.author.casefold(), commit.author))
        return commits

    def path(self, first: str, second: str) -> list[str] | None:
        """두 커밋의 무방향 최단 경로를 O(V + E) 시간에 반환한다."""
        self.get_commit(first)
        self.get_commit(second)
        return shortest_path(self._parents(), first, second)

    def ancestors(self, commit_hash: str) -> list[Commit]:
        """커밋의 조상을 BFS 순서대로 O(V + E) 시간에 반환한다."""
        self.get_commit(commit_hash)
        return [self._commits[h] for h in find_ancestors(self._parents(), commit_hash)]

    def search_keyword(self, query: str) -> list[Commit]:
        """모든 질의 토큰이 포함된 커밋을 생성 순서대로 반환한다.

        질의 길이와 posting 길이의 합에 비례하는 평균 시간이 든다.
        """
        if not query.strip():
            raise MiniGitError(INVALID_ARGS)
        return [self._commits[h] for h in search_keywords(self._keyword_index, query)]

    def search_author(self, name: str) -> list[Commit]:
        """정규화한 작성자 이름이 일치하는 커밋을 생성 순서대로 반환한다.

        이름 길이와 결과 수 k에 대해 평균 O(len(name) + k) 시간이다.
        """
        if not name.strip():
            raise MiniGitError(INVALID_ARGS)
        return [self._commits[h] for h in self._author_index.get(normalize_author(name))]
