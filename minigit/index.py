"""키워드와 작성자 검색에 사용하는 메모리 역색인."""


def tokenize(message: str) -> list[str]:
    """공백으로 나누고 소문자화한 토큰의 첫 등장 순서를 보존한다.

    구두점은 그대로 유지한다. 메시지 길이 n에 대해 평균 O(n) 시간이다.
    """
    tokens = []
    seen = set()
    for word in message.split():
        token = word.lower()
        if token not in seen:
            seen.add(token)
            tokens.append(token)
    return tokens


def normalize_author(name: str) -> str:
    """작성자의 양끝 공백을 제거하고 casefold한다. 시간은 O(len(name))이다."""
    return name.strip().casefold()


class InvertedIndex:
    """키별 커밋 해시를 생성 순서로 저장한다. 키 정규화는 호출자 책임이다."""

    def __init__(self) -> None:
        self._postings: dict[str, list[str]] = {}

    def add(self, key: str, commit_hash: str) -> None:
        """정규화된 키의 목록 끝에 해시를 추가한다. 평균 분할상환 O(1) 시간이다."""
        self._postings.setdefault(key, []).append(commit_hash)

    def get(self, key: str) -> list[str]:
        """정규화된 키의 목록 복사본을 조회한다. 없으면 빈 목록을 반환한다.

        평균 조회 시간은 O(1), 복사 시간은 결과 크기 k에 대해 O(k)이다.
        """
        return self._postings.get(key, [])[:]


def search_keywords(index: InvertedIndex, query: str) -> list[str]:
    """모든 질의 토큰을 포함한 해시를 생성 순서로 반환한다.

    질의를 tokenize한 뒤 최단 posting을 기준으로 나머지 posting의 집합과
    대조한다. posting 길이의 합에 대해 평균 O(Σ posting 길이) 시간이다.
    """
    tokens = tokenize(query)
    if not tokens:
        return []

    postings = []
    shortest = index.get(tokens[0])
    if not shortest:
        return []
    postings.append(shortest)
    for token in tokens[1:]:
        posting = index.get(token)
        if not posting:
            return []
        postings.append(posting)
        if len(posting) < len(shortest):
            shortest = posting

    other_postings = [set(posting) for posting in postings if posting is not shortest]
    return [
        commit_hash for commit_hash in shortest
        if all(commit_hash in posting for posting in other_postings)
    ]
