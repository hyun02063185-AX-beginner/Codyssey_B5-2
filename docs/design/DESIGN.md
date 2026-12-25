# B5-2 Mini Git 설계 (M0)

- 상태: M0 설계 → **M1.1 개정(2026-12-22)**: Owner 승인 결정(D-02·D-08·D-12·D-13·D-18) 확정, M0 검토 사항 반영 → **M1.3 보완(2026-12-22)**: 확정 문구 정정, 세션·커밋 추가 규칙(D-19·D-20) → **M1.4 보완(2026-12-22)**: CLI 세부 규칙(D-21·D-22), 하이픈 키워드 검색 허용(D-21 개정)
- 요구사항 ID: [REQUIREMENTS.md](../mission/REQUIREMENTS.md)
- 표기: **[공식]** = 원문 요구, **[설계]** = 원문이 규정하지 않아 이 프로젝트가 정한 구현 결정(§7의 D-xx)

## 1. 모듈 구조

```text
main.py                     # 엔트리 포인트: 버전 확인 후 cli.run_repl() 호출
minigit/
  __init__.py
  models.py                 # Commit (frozen dataclass)
  hashing.py                # HashGenerator: 세션 유일 hash 발급
  errors.py                 # MiniGitError 및 표준 오류 메시지
  index.py                  # tokenize(), InvertedIndex
  repository.py             # Repository: 커밋 저장소·브랜치·HEAD·역색인 갱신
  cli.py                    # tokenize/parse/dispatch, 출력 형식, REPL 루프
  algorithms/
    __init__.py
    dag.py                  # topological_order(): Kahn 알고리즘
    path.py                 # shortest_path(): 무방향 BFS + 사전순 동률 처리
    ancestors.py            # ancestors(): 부모 방향 BFS
    sorting.py              # merge_sort(): 안정 병합 정렬, key 교체 가능
tests/
  test_*.py                 # unittest (TEST_PLAN.md 참조)
```

**의존 방향**: `cli` → `repository` → `index`, `algorithms`, `models`, `hashing`, `errors`.
`algorithms/*`는 패키지 내부의 다른 모듈에 의존하지 않는 **순수 함수**로 만든다. 입력은 `Mapping[str, Sequence[str]]`(hash → parents) 같은 기본 자료형이다. 따라서 Repository 없이 임의의 그래프(다중 부모, 다중 루트, 비연결 그래프)를 직접 넣어 시험할 수 있다(R-CON-04).

`cli`는 문자열 입출력만 담당하고, `repository`는 출력 문자열을 만들지 않고 데이터(`Commit`, 목록)를 반환한다. 오류는 `MiniGitError(message)` 예외로 올리고 `cli`가 메시지를 출력한다.

## 2. 데이터 모델

### 2.1 Commit — R-DAG-01, R-DAG-02

```python
@dataclass(frozen=True)
class Commit:
    hash: str                    # 7자리 소문자 16진수 (D-14)
    message: str
    author: str                  # 커밋 시점의 현재 사용자
    timestamp: datetime          # 생성 시각 (D-15)
    parents: tuple[str, ...]     # 0개 이상. 최초 커밋 = (), merge(보너스) = 2개
    branch: str                  # [설계] 생성 당시 브랜치 이름. 표시용 메타데이터 (D-16)
```

- `frozen=True`로 생성 후 변경할 수 없다. DAG 불변식(§2.4)의 근거가 된다.
- `parents`는 순서가 있는 튜플이다. merge 보너스에서 첫 부모 = 현재 HEAD, 둘째 부모 = 대상 브랜치 HEAD로 쓴다.

### 2.2 Hash — R-DAG-05, D-01, D-14

`HashGenerator`는 **세션 단위**(REPL 프로세스 1개) 객체로, Repository 바깥에 둔다. 반복 INIT으로 Repository가 바뀌어도 같은 생성기를 계속 쓰므로 세션 내 유일성이 유지된다.

- 후보 계산: `sha1(f"{counter}:{author}:{message}:{timestamp.isoformat()}")`의 앞 7자리. `counter`는 발급 요청마다 1 증가한다.
- 유한한 발급 범위: 7자리 소문자 16진수는 16^7 = **268,435,456개**뿐이다. 세션에서 이보다 많은 hash는 발급할 수 없다.
- 유일성 보장과 재시도 종료 조건:
  1. 생성기가 발급한 모든 hash를 `set`에 기록한다.
  2. 발급 전에 `len(issued) == 16^7`이면 `HashSpaceExhausted` 예외를 올린다(중복 발급 대신 실패).
  3. 후보가 이미 발급된 값이면 후보를 정수로 보고 `(값 + 1) mod 16^7`로 **선형 탐사**하여 처음 만나는 미발급 값을 쓴다.
  4. 2에 의해 미발급 값이 최소 1개 존재하므로 3은 최대 16^7 - 1회 안에 반드시 종료한다. 무작위 재시도처럼 종료가 확률에 의존하지 않는다. 발급 수가 범위보다 매우 작으면 기대 탐사 횟수는 O(1)이다.
  - 따라서 해시 함수의 충돌 확률과 무관하게 중복이 발생하지 않는다.
- 폭 고정: 항상 7자리(앞자리 0 포함, `f"{v:07x}"`)이다. PATH 사전순 비교의 전제가 된다(§3.2).
- 시험: 생성 함수를 주입할 수 있게 하여 고정 hash 목록·강제 충돌 시나리오를 재현한다.

### 2.3 Repository 상태 — R-DAG-04

| 필드 | 타입 | 의미 |
| --- | --- | --- |
| `_commits` | `dict[str, Commit]` | hash → Commit. 해시맵 O(1) 조회. 삽입 순서 = 생성 순서 |
| `_branches` | `dict[str, str \| None]` | 브랜치 이름 → 끝 커밋 hash. `None` = 커밋이 없는 브랜치(INIT 직후 main) |
| `_head` | `str` | 현재 브랜치 이름(심볼릭 HEAD). detached HEAD는 지원하지 않는다 |
| `_user` | `str` | 현재 사용자(author) |
| `_keyword_index` | `InvertedIndex` | keyword → hash 목록 |
| `_author_index` | `InvertedIndex` | author 키 → hash 목록 |
| `_hashgen` | `HashGenerator` | 세션에서 주입 |
| `_clock` | `Callable[[], datetime]` | 기본 `datetime.now`, 시험에서 주입 |

INIT 전에는 Repository가 존재하지 않는다. `repository.Session`(D-19)이 `HashGenerator`·시계와 Repository(없으면 `None`)를 보관하고, INIT 전에 Repository를 요청하면 `Not initialized`를 올린다(D-03).

### 2.4 DAG 불변식 — R-DAG-03, G-01

1. 새 커밋의 부모는 **이미 저장소에 있는** 커밋이어야 한다(`add_commit`에서 검증).
2. 커밋은 생성 후 변경되지 않는다(frozen).
3. 따라서 모든 간선은 "새 커밋 → 과거 커밋" 방향이다. 순환이 생기려면 과거 커밋이 미래 커밋을 부모로 가져야 하는데 2에 의해 불가능하다. 그러므로 그래프는 항상 DAG이다.
4. `add_commit`은 이미 있는 hash도 거부한다. 기존 커밋을 덮어써서 간선이 바뀌거나 순환이 생기는 것을 막는다. 두 위반은 사용자 입력 오류가 아닌 내부 계약 위반이므로 `ValueError`이다.
5. 방어 확인: `topological_order()`가 모든 노드를 출력하지 못하면 순환으로 판단해 예외를 올린다(시험으로만 도달 가능).

### 2.5 명령별 상태 변화

| 명령 | 전제 | 상태 변화 | 결과 데이터 |
| --- | --- | --- | --- |
| `INIT u` (최초) | — | 새 Repository, `_branches={"main": None}`, `_head="main"`, `_user=u` | 현재 브랜치, 사용자 |
| `INIT u` (반복) | 저장소 있음 | **D-02 (확정)** — 이력·브랜치·HEAD 유지, `_user`만 변경 | 재초기화 표시, 현재 브랜치, 사용자 |
| `BRANCH b` | HEAD에 커밋 있음(D-04), `b` 미존재(D-05) | `_branches[b] = _branches[_head]` | 브랜치 이름 |
| `SWITCH b` | `b` 존재(D-06) | `_head = b` | 브랜치 이름 |
| `COMMIT m` | — | parents = `(tip,)` 또는 `()`(빈 HEAD). 커밋 저장, `_branches[_head] = new`, 두 역색인 갱신 | 새 Commit |
| `LOG` 계열·`PATH`·`ANCESTORS`·`SEARCH` | — | 변화 없음(읽기 전용) | Commit 목록 / 경로 |

## 3. 알고리즘

공통 입력: `parents: Mapping[str, Sequence[str]]` — 키의 순회 순서는 생성 순서이다(dict 삽입 순서).
`V` = 커밋 수, `E` = 부모 연결 수.

### 3.1 부모 우선 LOG — `dag.topological_order()` — R-CMD-05, G-02

```python
def topological_order(parents: Mapping[str, Sequence[str]]) -> list[str]:
    """모든 노드를 부모 우선 순서로 반환. 미등록 부모·순환이면 ValueError."""
```

**Kahn 알고리즘**(진입 차수 기반 위상 정렬)을 사용한다.

1. `parents`로부터 children 인접 목록과 각 노드의 미처리 부모 수(indegree)를 만든다. children 목록은 생성 순서로 채운다.
2. 부모가 없는 노드(루트)를 생성 순서대로 FIFO 큐에 넣는다.
3. 큐에서 하나를 꺼내 출력하고, 각 자식의 indegree를 1 줄인다. 0이 된 자식을 큐에 넣는다.
4. 출력 개수 < V이면 순환이 있다는 뜻이므로 예외를 올린다.

- 보장: 어떤 커밋도 모든 부모가 출력되기 전에는 큐에 들어가지 않는다 → 부모가 항상 자식보다 먼저 출력된다.
- 복잡도: O(V + E). 큐는 `collections.deque`(기본 자료구조, 정렬·그래프 API 아님).
- [설계] D-07: 동률(동시에 준비된 노드) 처리 = FIFO + 생성 순서. 결정적이며, 생성 순서(=시간순)와 다른 결과가 나올 수 있어 "위상 순서 ≠ 시간순"을 관찰할 수 있다.
- [설계] D-18: LOG 대상은 HEAD에서 도달 가능한 커밋이 아니라 **저장소의 모든 커밋**이다(원문 참고 예시가 다른 브랜치 커밋도 출력함). 확정(§6).

### 3.2 최단 경로 — `path.shortest_path()` — R-CMD-08~10, G-03

```python
def shortest_path(parents: Mapping[str, Sequence[str]], start: str, goal: str) -> list[str] | None:
    """무방향 최단 경로(노드 목록, start·goal 포함). 경로가 없으면 None.
    start/goal 미등록, 미등록 부모, hash 폭 불일치이면 ValueError."""
```

정의 [공식]: 커밋-부모 연결을 **무방향 간선**으로 보고 간선 수가 최소인 경로. 여러 개면 `hash1->hash2->...` 문자열이 사전순 최소인 경로.

1. `parents`로 무방향 인접 목록을 만든다(부모 + 자식). O(V + E)
2. **목표 노드에서 BFS**하여 모든 노드의 목표까지 거리 `dist`를 구한다.
3. 시작 노드가 `dist`에 없으면 경로 없음 → `None` (CLI 출력 `No path`).
4. 시작 노드에서 출발해, 현재 노드의 이웃 중 `dist[n] == dist[cur] - 1`인 노드들 가운데 **hash 문자열이 가장 작은 것**을 다음 노드로 고른다(직접 구현한 최솟값 탐색). 목표에 도달할 때까지 반복한다.

**동률 규칙의 정당성**: 최단 경로들은 길이(노드 수 k+1)가 모두 같고, hash는 모두 7자리로 폭이 고정되어 있다(D-14). 따라서 `"->"`로 이은 문자열에서 처음 달라지는 위치는 반드시 같은 순번의 hash 안에 있고, 문자열의 사전순은 hash 순열의 사전순과 같다. 첫 노드(시작)는 모두 같으므로, 각 단계에서 최단 경로를 유지하는 이웃 중 가장 작은 hash를 고르는 탐욕 선택이 사전순 최소 경로를 만든다.

- 전제: hash 폭 고정. 함수는 입력 그래프의 모든 hash 길이가 같은지 확인하고, 다르면 `ValueError`를 올린다(전제가 깨진 입력에서 조용히 틀린 답을 내지 않기 위함). 시험에서 hash를 주입할 때도 같은 폭을 쓴다. 정당성은 소형 그래프의 **전수 탐색 참조 구현**(모든 최단 경로 문자열을 만들어 비교)과 결과를 대조해 검증한다(T-PATH-07).
- 같은 커밋 두 개(`PATH a a`): 길이 0 경로 `[a]` (D-09).
- 복잡도: O(V + E).

### 3.3 조상 탐색 — `ancestors.ancestors()` — R-CMD-11, G-03

```python
def ancestors(parents: Mapping[str, Sequence[str]], start: str) -> list[str]:
    """start에서 부모 방향으로 도달 가능한 모든 조상(자기 제외, 중복 없음). 미등록이면 ValueError."""
```

- 부모 방향으로만 BFS. `visited` 집합으로 다중 부모(공통 조상)에서 중복 방문을 막는다.
- [설계] D-11: 자기 자신은 제외한다. 출력 순서 = BFS 발견 순서(가까운 조상 먼저, 같은 거리는 parents 저장 순서). 루트 커밋은 `No ancestors`.
- 복잡도: O(V + E).

### 3.4 역색인 — `index.py` — R-IDX-01~04, R-CMD-12~13, G-05

```python
def tokenize(message: str) -> list[str]:
    """공백 기준 split 후 lower. 한 메시지 안 중복 토큰은 1회만(순서 유지)."""

class InvertedIndex:
    def add(self, key: str, commit_hash: str) -> None: ...
    def get(self, key: str) -> list[str]: ...   # 없으면 빈 목록
```

- 저장: `dict[str, list[str]]`. 커밋 생성 순서로 append되므로 posting 목록은 항상 생성 순서이다(추가 정렬 불필요).
- keyword 인덱스: `tokenize(message)`의 각 토큰 → hash. [공식] 최소 기준 그대로(split + lower). 구두점 제거는 하지 않는다(D-12).
- author 인덱스: 정규화한 작성자 키 → hash (D-13).
- 검색 비용: 키 조회 O(1) + 결과 크기 k에 비례 → O(k). 전체 순회는 O(V × 메시지 길이). 커밋 저장소를 순회하지 않는다(T-IDX-05에서 순회 시 예외를 내는 저장소로 검증).
- [설계] D-12 복수 단어 `SEARCH "add login"`: 질의를 같은 `tokenize`로 나눈 뒤 **모든 토큰을 포함한 커밋(AND, posting 교집합)**. 가장 짧은 posting을 기준으로 나머지 posting의 `set`과 대조한다. 비용 O(Σ posting 길이). 구(phrase)·부분 문자열 검색은 지원하지 않는다(`log`는 `login`과 일치하지 않음). 부분 문자열 검색은 현재의 **토큰 단위 색인**만으로는 후보를 바로 찾을 수 없다. 지원하려면 n-gram처럼 다른 색인이 필요하다.

### 3.5 직접 구현 정렬 — `sorting.merge_sort()` — R-SORT-01~02, R-CMD-06~07, G-04

```python
def merge_sort(items: Sequence[T], *, key: Callable[[T], Any] | None = None,
               reverse: bool = False) -> list[T]:
    """안정 병합 정렬. 원본을 바꾸지 않고 새 목록을 반환한다. key가 None이면 항목 자체를 비교한다."""
```

- 선택 이유: 평균·최악 모두 O(n log n), **안정 정렬**(같은 키의 원래 순서 보존), 추가 공간 O(n). 안정성을 이용해 동률 규칙을 단순하게 만든다.
- 비교 기준 교체 = `key` 함수 교체. 비교는 파이썬 기본 `<` 연산자만 사용한다(튜플·문자열·datetime 비교는 정렬 API가 아님).
- `reverse=True`도 안정성을 유지하도록 병합 단계의 비교 방향만 바꾼다(결과 뒤집기 아님).
- LOG 옵션 [설계] D-08: 입력은 **`topological_order()` 결과 목록**이다. 안정 정렬이므로 키가 같은 커밋은 부모 우선 순서를 유지한다.
  - `date`: key = `timestamp`, 오름차순(오래된 것 먼저).
  - `author`: key = `(author.casefold(), author)`, 오름차순. 동률 규칙은 다음 순서로 적용한다.
    1. `casefold()` 값 비교 — 대소문자를 무시한 이름순(`alice` = `Alice` < `Bob`).
    2. 1이 같으면 원래 문자열을 유니코드 코드 포인트로 비교 — 대문자가 소문자보다 앞선다(`"Alice"` < `"alice"`, `"ALICE"` < `"Alice"`).
    3. 2까지 같으면(완전히 같은 이름) 안정 정렬에 의해 위상 순서를 유지한다.
    - 결과적으로 검색(D-13)에서는 `Alice`·`alice`가 같은 작성자로 묶이지만, 정렬에서는 `Alice` 커밋 묶음이 `alice` 묶음보다 앞에 결정적으로 배치된다.
- 기본 LOG와의 관계: 정렬 옵션은 부모 우선 제약을 **대체하는 별도 보기**이다. `date`는 시계가 단조 증가하면 부모 우선을 유지하고, `author`는 부모 우선을 보장하지 않는다. 이 차이를 시험과 README에 명시한다.

## 4. CLI

### 4.1 파싱 — R-CLI-01~03, R-CLI-05

1. `shlex.split(line)`(POSIX 모드)로 토큰화. 따옴표 짝이 맞지 않으면 `Invalid args`.
2. 첫 토큰을 `casefold()`하여 명령 이름으로 사용(대소문자 무시).
3. 명령별 인자 개수를 **정확히** 검사한다. [설계] D-10: 공백이 있는 인자를 따옴표 없이 쓰면(`COMMIT Add login`) 인자 2개가 되어 `Invalid args`. 빈 문자열 인자(`COMMIT ""`)도 `Invalid args`.
4. 옵션: `--sort-by=<v>`, `--author=<v>` 형식만 허용. 옵션 이름과 `date|author` 값은 대소문자를 무시하고, author 값은 원문 그대로 받는다(일치 판정은 D-13). `--author="Alice Kim"`은 shlex가 `--author=Alice Kim` 한 토큰으로 만든다.
5. REPL: `mini-git> ` 프롬프트, 빈 줄 무시, `exit`/`quit`(대소문자 무시)·EOF·Ctrl-C로 종료(D-17).
6. 시험 가능성: `run_repl(input_fn, output_fn)`처럼 입출력 함수를 주입받는다.

### 4.2 오류 메시지 — R-CLI-04

| 메시지 | 상황 | 구분 |
| --- | --- | --- |
| `Invalid args` | 인자 개수·형식 오류, 잘못된 옵션, 빈 인자, 따옴표 오류, 잘못된 브랜치 이름 | [공식] 예시 |
| `Unknown branch: <name>` | SWITCH 대상 없음 | [공식] 예시 |
| `Unknown commit: <hash>` | PATH·ANCESTORS 대상 없음 | [공식] 예시 |
| `Unknown command: <name>` | 등록되지 않은 명령 | [설계] |
| `Not initialized` | INIT 전 다른 명령 | [설계] D-03 |
| `Hash space exhausted` | COMMIT 시 hash 발급 범위 고갈(`HashSpaceExhausted`) | [설계] D-22, Owner 지시 |
| `Branch already exists: <name>` | BRANCH 중복 | [설계] D-05 |
| `No commits yet` | 빈 HEAD에서 BRANCH, 빈 저장소에서 LOG | [설계] D-04 |

오류도 결과와 같이 표준 출력에 한 줄로 출력하고 REPL은 계속된다.

### 4.3 출력 형식 [설계] D-16

원문은 형식을 자유로 두고 참고 예시만 제공한다. 다음 형식을 사용한다.

| 명령 | 형식 |
| --- | --- |
| INIT | `Initialized repository.` / `Current branch: <b>` / `Current user: <u>` (반복 시 첫 줄 `Reinitialized existing repository.`) |
| BRANCH | `Created branch: <b>` |
| SWITCH | `Switched to branch: <b>` / 현재 브랜치면 `Already on: <b>` |
| COMMIT | `[<branch> <hash>] <message>` |
| LOG (기본) | 커밋마다 `commit <hash> (<author>, <YYYY-MM-DD HH:MM:SS>) [<생성 브랜치>]` + 다음 줄 `<message>` |
| LOG --sort-by | 위와 같되 브랜치 표시 생략 |
| PATH | `Path: <h1> -> <h2> -> ...` / `No path` |
| ANCESTORS | `Ancestors of <h> (<n>):` + `- <hash>: <message>` 반복 / `No ancestors` |
| SEARCH | `Found 1 commit:` 또는 `Found <n> commits:` + `- <hash>: <message>` 반복 / `No commits found.` |

## 5. 제약 준수 방법 — R-CON-01~06

- **Python 3.10+**: `match`, `X | Y` 타입 표기까지만 사용. `tomllib`, `typing.Self`, `except*` 등 3.11+ 기능 금지. `main.py`는 3.10 미만에서 안내 메시지 후 종료한다.
  - **정적 호환 검사**(T-CON-04, 매 실행): `ast.parse(source, feature_version=(3, 10))`로 문법을 확인하고, 3.11+ 전용 모듈·이름 사용을 AST로 검사한다. 실행 인터프리터가 3.12여도 수행할 수 있다. `feature_version`은 최선의 노력(best-effort) 검사이므로 정적 검사 통과를 3.10 실행 성공으로 간주하지 않는다.
  - **실제 실행 시험**(T-CON-06): Python 3.10 인터프리터로 전체 unittest를 실행한다. 3.10이 없는 환경에서는 `미검증`으로 기록한다(2026-12-22 교육장 Mac: 3.10·3.11 없음, 3.12.13만 있음).
- **정렬 API 금지**: `sorted`, `.sort(`, `heapq`, `bisect` 사용 금지. `min`/`max`는 정렬 API가 아니지만, 정렬·경로 선택 로직은 직접 반복문으로 작성하여 설명 가능성을 높인다.
- **그래프 라이브러리 금지**: `graphlib`(표준 라이브러리의 `TopologicalSorter` 포함), `networkx` 등 사용 금지.
- 위 금지 항목은 AST 기반 정적 시험(T-CON-01·02)으로 매 테스트 실행마다 검사한다.
- **docstring**: 모든 공개 모듈·클래스·함수에 docstring을 둔다(T-CON-05).
- **범위 제외**: 파일 내용 추적·네트워크·영속 저장 없음. 상태는 메모리에만 있다.

## 6. Owner 결정 항목

2026-12-22 Owner가 아래 5건의 **권고안을 승인**했다(M1.1 작업 지시). 이 결정은 확정이며 대안은 기록으로만 남긴다.

| 번호 | 결정 | 확정안 | 기각한 대안 | 영향 |
| --- | --- | --- | --- | --- |
| D-02 | 반복 INIT | **A. 이력·브랜치·HEAD 유지, 사용자만 변경** | B. 저장소 전체 초기화(hash 생성기는 유지) / C. 거부 | 원문 명령만으로 **작성자가 다른 커밋을 만들 수 있는 유일한 방법**. B·C에서는 다중 작성자 정렬·검색을 CLI 시연으로 보일 수 없고 단위 시험으로만 검증 |
| D-18 | LOG 대상 범위 | **저장소의 모든 커밋** | HEAD에서 도달 가능한 커밋만(실제 Git 방식) | 원문 참고 예시와 일치 여부 |
| D-12 | 복수 단어 SEARCH | **토큰 AND(교집합)** | OR(합집합) / 구 검색 | 결과 개수·설명 방식 |
| D-13 | author 일치 | **casefold 정규화 후 전체 이름 일치** | 대소문자 구분 정확 일치 | `alice`로 `Alice` 검색 가능 여부 |
| D-08 | LOG 정렬 방향 | **date·author 모두 오름차순** | date 내림차순(최신 먼저) | 출력 순서 |

## 7. 설계 결정 기록 (D-xx)

| ID | 주제 | 결정 | 근거 |
| --- | --- | --- | --- |
| D-01 | hash 유일성 | 세션 단위 생성기 + 발급 집합 + 충돌 시 재계산 | 원문 "세션 내 유일". 반복 INIT 후에도 유지 |
| D-02 | 반복 INIT | **확정**: 이력·브랜치·HEAD 유지, 사용자만 변경, 첫 줄 `Reinitialized existing repository.` | §6 |
| D-03 | INIT 전 명령 | `Not initialized` | 원문 미규정 |
| D-04 | 빈 HEAD | 최초 COMMIT은 parents `()`. 빈 HEAD에서 BRANCH는 `No commits yet`. 빈 저장소 LOG도 `No commits yet` | 원문: BRANCH는 "현재 커밋을 가리키는" 브랜치 → 가리킬 커밋이 없음 |
| D-05 | 브랜치 중복·이름 | 중복 `Branch already exists: <b>`. 이름은 비어 있지 않고 공백 없음, `-`로 시작 불가, 대소문자 구분 | 원문 미규정 |
| D-06 | 잘못된 SWITCH | 없는 브랜치 `Unknown branch: <b>`, 현재 브랜치 `Already on: <b>`(오류 아님) | 원문 오류 예시 |
| D-07 | LOG 동률 | Kahn FIFO + 생성 순서 | §3.1 |
| D-08 | LOG 정렬 | **확정**: 위상 순서 입력 + 안정 병합 정렬, date·author 오름차순, author 동률 = casefold → 코드 포인트 → 위상 순서 | §3.5, §6 |
| D-09 | PATH 특수 경우 | 같은 커밋은 `Path: <h>`. `No path`는 비연결 그래프에서만 발생 | 아래 주의 참고 |
| D-10 | 인자 엄격성 | 인자 개수 정확 일치, 따옴표 없는 공백 인자·빈 인자 = `Invalid args` | 원문 "공백 포함 시 따옴표" |
| D-11 | ANCESTORS | 자기 제외, BFS 순서, 루트는 `No ancestors` | 원문 "조상" |
| D-12 | SEARCH 의미 | **확정**: 토큰 정확 일치, 복수 토큰 AND, 부분 문자열·구두점 정규화 없음 | §3.4, §6 |
| D-13 | author 키 | **확정**: 앞뒤 공백 제거 + casefold, 전체 이름 일치, 표시는 원래 이름 | §6 |
| D-14 | hash 형식 | 7자리 소문자 16진수 고정 폭(16^7개 유한 범위, 선형 탐사, 고갈 시 예외). 입력 hash는 정확 일치(축약 prefix 미지원) | PATH 사전순 전제, §2.2 |
| D-15 | timestamp | `datetime.now()` 로컬 시각, 마이크로초까지 저장, 초 단위 표시. 시계 주입 가능 | 시스템 시계가 뒤로 가면 date 정렬이 부모 우선과 달라질 수 있음(위험 기록) |
| D-16 | 출력 형식 | §4.3 | 원문 "형식 자유" |
| D-17 | 종료 | `exit`/`quit`/EOF/Ctrl-C | 원문 exit/quit |
| D-18 | LOG 범위 | **확정**: 저장소의 모든 커밋 | §6 |
| D-19 | 세션 객체 | `repository.Session`이 HashGenerator·시계·Repository를 보관. 최초 INIT은 Repository 생성, 반복 INIT은 사용자만 변경 | D-02·D-03을 CLI 없이 시험. M1.3 Lead 결정 |
| D-20 | 공백·상태 일관성 | 공백만 있는 사용자명·메시지·검색어는 빈 인자와 같이 `Invalid args`. BRANCH 검사 순서는 이름 형식 → 빈 HEAD → 중복. COMMIT은 실패할 수 있는 계산을 모두 마친 뒤 상태를 변경 | 원문 미규정. M1.3 Lead 결정 |
| D-21 | CLI 해석 순서 | 따옴표 해석 → 명령 이름 → 인자 개수·옵션·빈 인자 → INIT 여부 → Repository 검사. SEARCH에서 `--`로 시작하는 인자는 옵션으로만 해석하고(`--author=<name>` 외에는 `Invalid args`), 그 밖에 `-`로 시작하는 값은 키워드이다. `-author`·`-author=...`는 옵션 오타로 보고 `Invalid args`이다. `SEARCH -- <keyword>`는 `--` 뒤를 항상 키워드로 처리하므로 `--force` 같은 단어도 검색할 수 있다. 사용자명·메시지는 `-`로 시작할 수 있다. `exit`·`quit`에 인자를 붙이면 `Invalid args`이고 종료하지 않는다. 명령 이름이 빈 문자열이면 `Invalid args`. `Unknown command`의 이름은 소문자로 바꿔 표시한다 | 원문 미규정. M1.4 Lead 결정, 하이픈 키워드 규칙은 GPT 검토·Owner 지시로 개정 |
| D-22 | REPL 지속·문자 처리 | 표준 오류와 `Hash space exhausted`는 한 줄 출력 후 REPL 유지. 그 밖의 예외는 프로그램 결함이므로 숨기지 않는다. 화면 인코딩으로 표시할 수 없는 문자는 이스케이프해 출력하고 종료하지 않는다 | Owner 지시(M1.4), 문자 처리는 Lead 결정 |

**주의 — 선형 이력과 연결 그래프의 구분, `No path`의 CLI 재현성**

- **선형 이력**(linear history): 모든 커밋이 한 줄로 이어져 각 커밋의 자식이 최대 1개인 그래프. BRANCH 없이 COMMIT만 반복한 경우이다.
- **연결 그래프**(connected graph): 간선을 무방향으로 보았을 때 모든 커밋 쌍 사이에 경로가 있는 그래프. 분기가 있어도 된다.
- 필수 명령(INIT·BRANCH·SWITCH·COMMIT)만으로 만든 이력은 선형이 **아니다**. BRANCH로 분기하면 한 커밋이 여러 자식을 갖는다. 그러나 merge가 없으므로 각 커밋의 부모는 0개(최초 커밋) 또는 1개이고, 빈 HEAD에서는 BRANCH가 불가능(D-04)하므로 루트는 저장소당 최초 커밋 1개뿐이다. 반복 INIT(D-02 확정안)도 이력을 유지하므로 새 루트가 생기지 않는다.
- 따라서 필수 명령으로 만든 커밋 그래프는 **루트 1개의 트리(연결 그래프)**이고, 어떤 두 커밋 사이에도 무방향 경로가 존재한다. `No path`는 필수 CLI 조작으로 재현되지 않는다.
- 검증 방법: ① 알고리즘 — `shortest_path()`에 비연결 그래프를 넣는 단위 시험(T-PATH-04, M1.1). ② CLI 출력 — 비연결 그래프를 미리 넣은 Repository를 시험에서 주입하고 `PATH` 명령의 출력이 정확히 `No path`인지 확인(T-CLI-07, M1.4).
- 다중 부모 그래프 역시 merge(보너스) 전에는 단위 시험으로만 검증한다.
