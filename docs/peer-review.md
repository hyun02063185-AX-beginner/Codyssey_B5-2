# Mini Git 동료평가 시연 가이드

동료평가에서 Mini Git을 실행하며 설명하는 순서를 정리한 문서이다. [직접 실습 가이드](hands-on-guide.md)와 같은 커밋 그래프(`C1`~`C5`)를 사용한다. 원리의 자세한 설명은 반복하지 않고 [학습 가이드](learning-guide.md)의 해당 절로 연결한다.

> **확인되지 않은 것**
>
> - **공식 평가항목은 확인하지 못했다.** 이 문서는 미션의 필수 요구사항과 학습 목표를 기준으로 만들었다. 실제 평가표나 진행 방식이 제시되면 그것을 먼저 따른다.
> - **학습자의 직접 실습과 실제 동료평가는 아직 진행하지 않았다.** 이 문서의 실행 결과는 AI 에이전트가 2026-12-23 Windows 11 · Python 3.14.6에서 확인한 것이다([실행 기록](evidence/m3-windows-peer-review-cli.txt)).

## 시연 흐름

| STEP | 보여 줄 것 | 실행하는 곳 |
| --- | --- | --- |
| [0](#step-0-준비) | 환경과 자동 테스트 | 터미널 |
| [1](#step-1-초기화와-첫-커밋) | 초기화와 첫 커밋 | Mini Git |
| [2](#step-2-브랜치-분기) | 브랜치 분기 | Mini Git |
| [3](#step-3-부모가-먼저-나오는-로그) | 부모가 먼저 나오는 로그 | Mini Git |
| [4](#step-4-날짜순과-작성자순-정렬) | 날짜순과 작성자순 정렬 | Mini Git |
| [5](#step-5-경로와-조상) | 경로와 조상 | Mini Git |
| [6](#step-6-역색인-검색) | 역색인 검색 | Mini Git |
| [7](#step-7-오류-처리) | 오류 처리 | Mini Git |
| [8](#step-8-내부-테스트로-보는-경우) | 다중 부모, 동률 경로, No path | 터미널(내부 테스트) |
| [9](#step-9-초기화하고-다시-시연하기) | 종료와 초기화 | 터미널 → Mini Git |

STEP 1~7은 **한 번 실행한 프로그램 안에서** 순서대로 진행한다. STEP 3~6은 모두 STEP 2에서 완성한 그래프를 사용한다. 시간이 부족하면 STEP 1~2로 그래프를 만든 다음 필요한 STEP만 골라도 된다.

각 STEP은 **시연 명령 → 예상 결과 → 관찰 내용 → 핵심 원리** 순서이다. 말로 설명할 때도 같은 순서를 따르면 된다.

## STEP 0. 준비

저장소 루트(`main.py`가 있는 폴더)에서 실행한다.

| 할 일 | Windows (PowerShell) | 교육장 Mac (터미널) |
| --- | --- | --- |
| 버전 확인 | `python --version` | `python3.12 --version` |
| 자동 테스트 | `python -m unittest discover -s tests` | `python3.12 -m unittest discover -s tests` |
| 프로그램 실행 | `python main.py` | `python3.12 main.py` |

테스트 결과의 마지막에 `Ran 90 tests`와 `OK`가 나와야 한다. 교육장 Mac에서는 이 시연과 테스트 90개를 아직 실행하지 않았으므로 평가 전에 미리 확인한다.

**hash 기록표.** hash는 커밋을 만들어야 알 수 있다. 커밋할 때마다 출력에 나온 7자리를 적고, 뒤의 명령에서 `<C3>` 같은 자리에 자신의 값을 넣는다. `<`와 `>`는 입력하지 않는다.

| 별명 | 메시지 | 브랜치 · 작성자 | 1회 | 2회 | 3회 |
| --- | --- | --- | --- | --- | --- |
| `<C1>` | Add login page | main · Alice | | | |
| `<C2>` | Fix login error | main · Alice | | | |
| `<C3>` | Update login text | main · Alice | | | |
| `<C4>` | Add search page | feature · Bob | | | |
| `<C5>` | Test search result | feature · Alice | | | |

## STEP 1. 초기화와 첫 커밋

**시연 명령**

```text
log
init Alice
commit "Add login page"
```

**예상 결과**

<!-- session: main -->

```text
mini-git> log
Not initialized
mini-git> init Alice
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Add login page"
[main <C1>] Add login page
```

**관찰 내용**

- 첫 `log`의 `Not initialized`는 빈 상태에서 시작했다는 증거이다.
- `main` 브랜치와 현재 사용자가 함께 설정된다.
- 커밋 결과에 브랜치 이름, hash, 메시지가 나온다.

**핵심 원리**: 커밋은 hash·메시지·작성자·시각·부모를 담은 **바뀌지 않는 기록**이다. 첫 커밋은 부모가 0개이다. hash는 한 세션 안에서 겹치지 않도록, 이미 발급한 값이면 다음 값을 시도한다. ([학습 1.1](learning-guide.md#11-커밋은-바뀌지-않는-기록이다), [2.4](learning-guide.md#24-겹치지-않는-hash-만들기))

**코드 위치**

- [`Commit`](../minigit/models.py#L8) — 커밋의 필드와 `frozen=True`
- [`Session.init`](../minigit/repository.py#L33) — 최초 초기화와 사용자 변경 구분
- [`HashGenerator.issue`](../minigit/hashing.py#L36) — hash 발급과 충돌 처리

## STEP 2. 브랜치 분기

**시연 명령**

```text
branch feature
commit "Fix login error"
commit "Update login text"
switch feature
init Bob
commit "Add search page"
init Alice
commit "Test search result"
```

**예상 결과**

```text
mini-git> branch feature
Created branch: feature
mini-git> commit "Fix login error"
[main <C2>] Fix login error
mini-git> commit "Update login text"
[main <C3>] Update login text
mini-git> switch feature
Switched to branch: feature
mini-git> init Bob
Reinitialized existing repository.
Current branch: feature
Current user: Bob
mini-git> commit "Add search page"
[feature <C4>] Add search page
mini-git> init Alice
Reinitialized existing repository.
Current branch: feature
Current user: Alice
mini-git> commit "Test search result"
[feature <C5>] Test search result
```

**관찰 내용**

- `branch` 뒤의 커밋은 여전히 `[main ...]`이다. `switch`를 해야 `[feature ...]`로 바뀐다.
- 완성된 그래프를 종이나 화면에 그려 놓고 이후 STEP에서 계속 가리키며 설명한다.

```text
<C1> <── <C2> <── <C3>
^                 ^
|                 main
└── <C4> <── <C5>
             ^
             feature          화살표: 자식 → 부모
```

**핵심 원리**: 브랜치는 커밋의 복사본이 아니라 **커밋을 가리키는 이름표**이다. 새 커밋의 부모는 이미 저장된 커밋이어야 하고 커밋은 나중에 바뀌지 않는다. 그래서 화살표는 항상 과거를 향하며, 되돌아오는 순환이 없는 **DAG**가 된다. ([학습 1.3](learning-guide.md#13-브랜치는-복사본이-아니라-포인터이다), [2.2](learning-guide.md#22-커밋-그래프에-순환이-생기지-않는-이유))

`init Bob`으로 작성자를 바꾸는 것은 이 프로그램의 설계 선택이다. 실제 Git에서는 `git config user.name`을 사용한다.

**코드 위치**

- [`Repository.create_branch`](../minigit/repository.py#L95), [`switch_branch`](../minigit/repository.py#L109) — 포인터와 HEAD 변경
- [`Repository.commit`](../minigit/repository.py#L121) — 부모 지정과 포인터 이동
- [`Repository.add_commit`](../minigit/repository.py#L140) — 부모 존재 검사와 색인 갱신

## STEP 3. 부모가 먼저 나오는 로그

실행하기 전에 평가자에게 "어떤 순서로 나올까요?"라고 물어보면 좋다.

**시연 명령**

```text
log
```

**예상 결과**

```text
mini-git> log
commit <C1> (Alice, <시각>) [main]
Add login page
commit <C2> (Alice, <시각>) [main]
Fix login error
commit <C4> (Bob, <시각>) [feature]
Add search page
commit <C3> (Alice, <시각>) [main]
Update login text
commit <C5> (Alice, <시각>) [feature]
Test search result
```

**관찰 내용**

- 순서는 `C1 C2 C4 C3 C5`이다. 나중에 만든 `C4`가 `C3`보다 먼저 나왔다.
- 그래프와 비교하면 모든 커밋의 부모가 위에 있다.
- 두 브랜치의 커밋이 모두 나온다.

**핵심 원리**: **Kahn 위상 정렬**을 사용한다. 아직 출력하지 않은 부모의 수를 세고, 0이 된 커밋을 큐에 넣어 차례로 출력한다. 부모가 출력되어야 수가 줄어드므로 자식이 먼저 나올 수 없다. 시간복잡도는 평균 O(V + E)이다. ([학습 3.2](learning-guide.md#32-kahn-알고리즘)의 큐 변화 표를 함께 보여 준다)

**코드 위치**: [`topological_order`](../minigit/algorithms/dag.py#L7)

## STEP 4. 날짜순과 작성자순 정렬

**시연 명령**

```text
log --sort-by=date
log --sort-by=author
```

**예상 결과**

```text
mini-git> log --sort-by=date
commit <C1> (Alice, <시각>)
Add login page
commit <C2> (Alice, <시각>)
Fix login error
commit <C3> (Alice, <시각>)
Update login text
commit <C4> (Bob, <시각>)
Add search page
commit <C5> (Alice, <시각>)
Test search result
mini-git> log --sort-by=author
commit <C1> (Alice, <시각>)
Add login page
commit <C2> (Alice, <시각>)
Fix login error
commit <C3> (Alice, <시각>)
Update login text
commit <C5> (Alice, <시각>)
Test search result
commit <C4> (Bob, <시각>)
Add search page
```

**관찰 내용**

| 보기 | 순서 | 기준 |
| --- | --- | --- |
| `log` | C1 C2 C4 C3 C5 | 부모 우선 |
| `log --sort-by=date` | C1 C2 C3 C4 C5 | 만든 시각 |
| `log --sort-by=author` | C1 C2 C3 C5 C4 | 작성자 이름 |

- 작성자순에서 Alice의 커밋끼리는 `log`에 나온 순서를 유지한다.
- 작성자순에서는 `C5`가 부모 `C4`보다 먼저 나온다. 기준이 달라졌으므로 부모 우선은 보장되지 않는다.

**핵심 원리**: `sorted()`를 쓰지 않고 **병합 정렬**을 직접 구현했다. 절반씩 나눈 뒤 정렬된 두 목록을 합치며, 평균과 최악 모두 O(n log n)이다. 비교하는 값이 같으면 왼쪽을 먼저 꺼내므로 원래 순서가 유지되는 **안정 정렬**이다. 정렬 절차는 하나이고 `key` 함수만 바꾸어 날짜와 작성자 기준을 바꾼다. ([학습 4.2~4.4](learning-guide.md#42-안정-정렬-같은-값의-순서를-지킨다))

**코드 위치**

- [`merge_sort`](../minigit/algorithms/sorting.py#L9), [`_sort_pairs`](../minigit/algorithms/sorting.py#L24) — 나누기와 합치기
- [`Repository.log`](../minigit/repository.py#L171) — 정렬 기준 선택

## STEP 5. 경로와 조상

**시연 명령**

```text
path <C3> <C5>
ancestors <C5>
ancestors <C1>
```

**예상 결과**

```text
mini-git> path <C3> <C5>
Path: <C3> -> <C2> -> <C1> -> <C4> -> <C5>
mini-git> ancestors <C5>
Ancestors of <C5> (2):
- <C4>: Add search page
- <C1>: Add login page
mini-git> ancestors <C1>
No ancestors
```

**관찰 내용**

- `path`는 `C3`에서 부모 쪽으로 내려갔다가 `C1`에서 자식 쪽으로 이동했다.
- `C2`는 경로에는 있지만 `C5`의 조상에는 없다.
- 첫 커밋 `C1`에는 조상이 없다.

**핵심 원리**: 둘 다 **너비 우선 탐색(BFS)** 이지만 움직이는 방향이 다르다. `PATH`는 부모 연결을 양방향으로 보고, 목표에서 거리를 잰 뒤 거리가 1씩 줄어드는 이웃을 따라간다. `ANCESTORS`는 부모 방향으로만 가며, 방문한 커밋을 집합에 적어 중복을 막는다. 시간복잡도는 둘 다 평균 O(V + E)이다. ([학습 5.2](learning-guide.md#52-path---목표에서-거리-재기), [5.5](learning-guide.md#55-ancestors--부모-쪽으로만))

**코드 위치**

- [`shortest_path`](../minigit/algorithms/path.py#L7)
- [`ancestors`](../minigit/algorithms/ancestors.py#L7)
- [`Repository.get_commit`](../minigit/repository.py#L160) — 해시맵으로 커밋 조회

## STEP 6. 역색인 검색

**시연 명령**

```text
SEARCH LOGIN
search "login page"
search log
search --author=bob
```

**예상 결과**

```text
mini-git> SEARCH LOGIN
Found 3 commits:
- <C1>: Add login page
- <C2>: Fix login error
- <C3>: Update login text
mini-git> search "login page"
Found 1 commit:
- <C1>: Add login page
mini-git> search log
No commits found.
mini-git> search --author=bob
Found 1 commit:
- <C4>: Add search page
```

**관찰 내용**

- 명령과 검색어의 대소문자를 구분하지 않는다.
- 단어가 여러 개면 모두 들어 있는 커밋만 나온다.
- `log`로는 `login`을 찾지 못한다. 단어 전체가 같아야 한다.

**핵심 원리**: 커밋할 때 "단어 → 커밋 목록"과 "작성자 → 커밋 목록"을 미리 만들어 둔다. 이것이 **역색인**이다. 검색할 때 모든 메시지를 읽지 않고 목록을 바로 찾으므로, 한 단어 검색은 검색어 길이를 상수로 보면 결과 수 k에 비례하는 평균 O(k)이다. 대신 색인을 저장할 메모리와 커밋할 때의 작업이 더 필요하다. ([학습 6.4](learning-guide.md#64-왜-순회-검색보다-빠른가))

**코드 위치**

- [`tokenize`](../minigit/index.py#L4) — 메시지를 소문자 단어로 나누기
- [`InvertedIndex`](../minigit/index.py#L24), [`search_keywords`](../minigit/index.py#L42) — 색인과 교집합 검색

## STEP 7. 오류 처리

**시연 명령**

```text
commit Add login
commit "Add login
switch unknown
ancestors 1234
log --sort-by=name
merge main
search --author=bob
```

**예상 결과**

```text
mini-git> commit Add login
Invalid args
mini-git> commit "Add login
Invalid args
mini-git> switch unknown
Unknown branch: unknown
mini-git> ancestors 1234
Unknown commit: 1234
mini-git> log --sort-by=name
Invalid args
mini-git> merge main
Unknown command: merge
mini-git> search --author=bob
Found 1 commit:
- <C4>: Add search page
```

**관찰 내용**

- 오류가 나도 프로그램이 끝나지 않고, 마지막 검색 결과로 앞의 데이터가 그대로임을 확인한다.
- 공백이 있는 메시지는 따옴표로 감싸야 한다.
- `merge`는 보너스 과제이며 구현하지 않았다. 그래서 알 수 없는 명령으로 처리된다.

**핵심 원리**: 저장소는 문제가 있으면 예외를 일으키고, REPL이 이를 잡아 한 줄로 출력한 다음 입력을 계속 받는다. 검사를 마친 뒤에 저장소를 바꾸므로 실패한 명령은 데이터를 남기지 않는다. ([학습 7.2](learning-guide.md#72-오류가-나도-멈추지-않는다))

**코드 위치**

- [`_parse`](../minigit/cli.py#L44) — 따옴표와 인자 검사
- [`_execute`](../minigit/cli.py#L97) — 명령 실행
- [`run_repl`](../minigit/cli.py#L132) — 반복과 오류 출력

### 평가자가 다른 입력을 요청할 때

같은 그래프에서 바로 답을 예상할 수 있는 명령이다. 결과를 먼저 말한 뒤 실행하면 이해한 것을 보여 주기 좋다.

```text
mini-git> path <C2> <C4>
Path: <C2> -> <C1> -> <C4>
mini-git> ancestors <C3>
Ancestors of <C3> (2):
- <C2>: Fix login error
- <C1>: Add login page
mini-git> search search
Found 2 commits:
- <C4>: Add search page
- <C5>: Test search result
mini-git> search --author=Ali
No commits found.
```

## STEP 8. 내부 테스트로 보는 경우

부모가 둘인 커밋, 길이가 같은 최단 경로, 이어지지 않은 커밋은 **CLI 명령으로 만들 수 없다.** `merge`가 없어 부모가 최대 1개이고, 모든 커밋이 첫 커밋과 이어지기 때문이다. 이 경우는 테스트가 그래프를 직접 만들어 확인한다. 시연할 때 "CLI 결과"가 아니라 "내부 테스트 결과"라고 분명히 말한다.

**시연 명령**

Mini Git에서 `quit`으로 나온 뒤 **터미널**에서 실행한다. 교육장 Mac에서는 `python`을 `python3.12`로 바꾼다.

```text
mini-git> quit
```

```bash
python -m unittest discover -s tests -v -k test_no_path -k test_disconnected -k diamond -k deep_tie
```

**예상 결과**

각 테스트가 `ok`로 끝나고 마지막에 `Ran 5 tests`와 `OK`가 나온다. 나오는 순서는 표와 다를 수 있다.

| 테스트 | 확인하는 경우 |
| --- | --- |
| `test_diamond_and_duplicate_parents` | 다중 부모: 공통 조상을 한 번만 출력한다 |
| `test_diamond_tie` | 동률 최단 경로: 사전순으로 앞선 경로를 고른다 |
| `test_deep_tie_and_longer_detour` | 동률이 여러 단계 이어지는 경우와 더 긴 우회로 |
| `test_disconnected` | 이어지지 않은 그래프: 경로 함수가 `None`을 돌려준다 |
| `test_no_path` | 이어지지 않은 저장소: 화면 출력이 정확히 `No path`이다 |

**관찰 내용**: [test_path.py](../tests/test_path.py)와 [test_cli.py](../tests/test_cli.py)를 열어 입력 그래프와 기대 결과를 보여 준다.

**핵심 원리**: 알고리즘 함수는 저장소를 모르고 "커밋 → 부모들"이라는 표만 받는다. 그래서 표만 만들면 어떤 그래프도 시험할 수 있다. 동률이면 각 단계에서 거리가 줄어드는 이웃 중 가장 작은 hash를 고른다. ([학습 5.3](learning-guide.md#53-path---길이가-같으면-사전순으로), [5.4](learning-guide.md#54-길이-없는-경우))

### 함께 보여 줄 수 있는 테스트

구현 제약과, 화면만으로는 알 수 없는 성질을 확인하는 테스트이다.

```bash
python -m unittest discover -s tests -v -k test_constraints -k without_commit_iteration -k invalid_parents_and_duplicate -k hash_uniqueness
```

마지막에 `Ran 8 tests`와 `OK`가 나온다. 정렬 API와 그래프 라이브러리를 쓰지 않았는지, 검색할 때 전체 커밋을 순회하지 않는지, 잘못된 부모와 순환을 거부하는지, 같은 조건에서도 hash가 겹치지 않는지 확인한다.

## STEP 9. 초기화하고 다시 시연하기

데이터는 메모리에만 있으므로 **프로그램을 종료했다가 다시 실행하면 초기화된다.** 지울 파일은 없다. `init`을 다시 입력하면 이력이 남아 있으므로 초기화 방법이 아니다.

**시연 명령**

1. Mini Git이 실행 중이면 `quit`을 입력한다. STEP 8에서 이미 종료했다면 생략한다.
2. 터미널에서 `python main.py`(교육장 Mac은 `python3.12 main.py`)를 실행한다.
3. `log`를 입력한다.

**예상 결과**

<!-- session: restart -->

```text
mini-git> log
Not initialized
mini-git> quit
```

**관찰 내용**: `Not initialized`가 나오면 빈 상태이다. 이전 시연의 커밋은 남아 있지 않다.

**핵심 원리**: 커밋·브랜치·색인이 모두 실행 중인 프로그램의 메모리에 있다. 파일 저장은 미션의 필수 범위가 아니다.

### 세 번 반복하기

평가자가 바뀔 때마다 다음 순서를 처음부터 반복한다.

1. `quit` → `python main.py`로 다시 실행한다.
2. STEP 1의 첫 명령 `log`에서 `Not initialized`를 확인한다.
3. hash 기록표에서 다음 회차의 빈 열을 사용한다. **이번 회차에서 새로 나온 hash만 사용한다.** 이전 회차의 커밋은 사라졌으므로 그때의 hash를 입력하면 보통 `Unknown commit`이 나온다. 다만 hash의 유일성은 한 세션 안에서만 보장되므로, 드물게 같은 값이 새 커밋에 쓰였다면 그 커밋을 가리킬 수 있다.
4. STEP 1~8을 진행한다. 이전 회차와 hash·시각은 달라도 `C1`~`C5`의 순서와 나머지 출력은 같다.

입력을 틀려 그래프가 달라졌다면 고치려 하지 말고 1번으로 돌아간다. 커밋을 지우는 명령은 없다.

## 필수 요구사항과 시연 연결

ID는 [요구사항 대응표](mission/REQUIREMENTS.md)를 따른다.

| 요구사항 | ID | 확인하는 곳 |
| --- | --- | --- |
| 명령 대소문자 무시 | R-CLI-01 | STEP 6의 `SEARCH LOGIN` |
| 공백이 있는 문자열과 따옴표 | R-CLI-02 | STEP 1, 7 |
| 옵션 형식 | R-CLI-03 | STEP 4, 6, 7 |
| 표준 오류 메시지 | R-CLI-04 | STEP 7 |
| 프롬프트 반복과 종료 | R-CLI-05 | STEP 1~7, 9 |
| 커밋 필드와 0개 이상의 부모 | R-DAG-01, 02 | STEP 1~3, 다중 부모는 STEP 8 |
| DAG 구조 | R-DAG-03 | STEP 2의 설명, STEP 8의 추가 테스트 |
| hash로 빠른 조회, 세션 내 유일성 | R-DAG-04, 05 | STEP 5, STEP 8의 추가 테스트 |
| 순회 없는 검색, 토큰 규칙, 두 종류의 색인 | R-IDX-01~04 | STEP 6, STEP 8의 추가 테스트 |
| 정렬 직접 구현과 기준 변경 | R-SORT-01, 02 | STEP 4, STEP 8의 추가 테스트 |
| INIT, BRANCH, SWITCH, COMMIT | R-CMD-01~04 | STEP 1, 2 |
| LOG, 날짜순, 작성자순 | R-CMD-05~07 | STEP 3, 4 |
| PATH 최단 경로 | R-CMD-08 | STEP 5 |
| PATH의 `No path`와 동률 | R-CMD-09, 10 | STEP 8(내부 테스트) |
| ANCESTORS | R-CMD-11 | STEP 5 |
| SEARCH 단어·작성자 | R-CMD-12, 13 | STEP 6 |
| Python 3.10 이상 | R-CON-01 | STEP 0. **3.10에서의 실제 실행은 미검증** |
| 라이브러리 제한 | R-CON-02, 03 | STEP 8의 추가 테스트 |
| 알고리즘 분리와 docstring | R-CON-04, 05 | 각 STEP의 코드 위치, STEP 8의 추가 테스트 |
| 파일 추적·네트워크 제외 | R-CON-06 | STEP 9, 소스 확인 |
| 엔트리 포인트와 README | R-SUB-01 | STEP 0, [README.md](../README.md) |

## 예상 질문과 답변

공식 질문 목록이 아니라 학습 목표를 바탕으로 예상한 것이다. 답변은 **내용이 맞는지 확인하기 위한 예시**이므로 외워서 읽지 말고, 직접 실습한 뒤 자신의 말로 바꾼다.

### 학습 목표와 관련된 질문

**Q1. 커밋 그래프는 왜 DAG인가?** (G-01)

간선에 자식 → 부모라는 방향이 있다. 부모는 이미 저장된 커밋만 될 수 있고, 커밋은 만든 뒤 바뀌지 않는다. 그래서 간선은 항상 과거로 향하고, 따라가서 제자리로 돌아올 수 없다.

**Q2. 로그에서 부모가 먼저 나온다는 것을 어떻게 보장하는가?** (G-02)

커밋마다 출력되지 않은 부모의 수를 센다. 이 수가 0일 때만 큐에 들어가고, 부모가 출력될 때만 수가 줄어든다. 따라서 모든 부모가 나온 뒤에야 출력된다.

**Q3. 저장된 간선은 자식 → 부모인데 진입 차수는 왜 부모의 수인가?** (G-02)

부모를 먼저 출력하려고 간선을 부모 → 자식으로 뒤집은 그래프에서 처리하기 때문이다. 뒤집은 그래프에서 어떤 커밋으로 들어오는 간선의 수는 그 커밋의 부모 수이다.

**Q4. 최단 경로는 어떻게 찾는가? 왜 목표에서 시작하는가?** (G-03)

BFS는 가까운 커밋부터 방문하므로 처음 발견한 거리가 최단 거리이다. 목표에서 거리를 재면 출발점부터 "거리가 1 줄어드는 이웃"만 고르면 된다. 경로가 여러 개일 때 그중 가장 작은 hash를 앞에서부터 고를 수 있어 사전순 규칙도 함께 만족한다.

**Q5. PATH와 ANCESTORS는 무엇이 다른가?** (G-03)

이동 방향과 결과가 다르다. PATH는 양방향으로 이동해 가장 짧은 길 하나를 찾고, ANCESTORS는 부모 방향으로만 이동해 도달하는 모든 커밋을 찾는다.

**Q6. 병합 정렬을 고른 이유와 시간복잡도는?** (G-04)

평균과 최악 모두 O(n log n)이고 안정 정렬이기 때문이다. 대신 합친 결과를 담을 O(n)의 공간이 더 필요하다. 이 시간은 두 키를 비교하는 비용이 일정하다고 볼 때의 값이다.

**Q7. 안정 정렬이라는 것을 화면에서 어떻게 확인하는가?** (G-04)

작성자순에서 Alice의 커밋 `C1 C2 C3 C5`가 `log`에 나온 순서를 그대로 유지한다. 코드에서는 오른쪽 값이 더 작을 때만 오른쪽을 먼저 꺼낸다.

**Q8. 역색인이 순회 검색보다 빠른 이유는? 항상 빠른가?** (G-05)

순회 검색은 모든 메시지를 읽지만 역색인은 단어에 연결된 목록을 바로 찾는다. 결과가 적을수록 유리하다. 모든 커밋에 들어 있는 단어라면 결과 자체가 V개이므로 O(V)가 들고, 커밋할 때 색인을 만드는 비용도 있다.

### 구현과 설계에 관한 질문

**Q9. hash가 겹치면 어떻게 되는가?**

발급한 값을 집합에 기록해 두고, 이미 있으면 1을 더한 값을 차례로 시도한다. 이 보장은 한 번 실행한 세션 안에서만 성립한다. 다시 실행하면 기록이 비워진다.

**Q10. 브랜치를 많이 만들면 메모리를 많이 쓰는가?**

브랜치마다 이름과 커밋 hash 하나만 저장한다. 커밋은 복사하지 않는다.

**Q11. `No path`를 CLI에서 보여 줄 수 있는가?**

현재 명령으로는 만들 수 없다. 모든 커밋이 첫 커밋과 이어져 있기 때문이다. 이어지지 않은 저장소를 테스트에서 만들어 출력이 `No path`인지 확인한다(STEP 8).

**Q12. 정렬 API를 쓰지 않았다는 것을 어떻게 확인하는가?**

테스트가 소스의 구문을 분석해 `sorted`, `.sort` 등의 사용을 찾는다. 정렬 코드도 직접 보여 줄 수 있다. 문자열로 이름을 만들어 호출하는 방식까지 자동으로 찾지는 못하므로 소스 검토를 함께 했다.

**Q13. 실제 Git과 가장 다른 점은?**

파일 내용을 저장하지 않고, 종료하면 데이터가 사라진다. 로그 순서와 hash 형식도 다르다. 자세한 비교는 [학습 7.5](learning-guide.md#75-실제-git과-mini-git-비교)에 있다.

**Q14. merge를 추가하려면 무엇을 바꾸어야 하는가?**

커밋은 이미 부모를 여러 개 담을 수 있고 로그·경로·조상 함수도 다중 부모 그래프로 시험했다. 두 브랜치의 마지막 커밋을 부모로 하는 커밋을 만드는 명령이 더 필요하다. 지금은 구현하지 않은 보너스 과제이다.

**Q15. Python 3.10에서 실행해 보았는가?**

3.10 문법과 맞는지는 자동으로 검사했지만 3.10에서 실제로 실행하지는 못했다. 실제 실행은 Windows의 3.14와 Linux의 3.13·3.14, 그리고 별도 검토에서 3.12로 확인했다.

**Q16. HEAD와 브랜치는 어떻게 다른가? `init`을 다시 하면 어떻게 되는가?**

HEAD는 지금 작업 중인 **브랜치의 이름**이고, 브랜치는 **커밋의 hash**를 가리킨다. `switch`는 HEAD만 바꾸고, `commit`은 현재 브랜치가 가리키는 커밋을 바꾼다. `init Bob`을 다시 하면 이 둘과 이력은 그대로이고 사용자만 바뀐다. 사용자를 바꾸는 다른 명령이 없어 이렇게 설계했다(D-02).

### 규모와 성능에 관한 질문

개선 방안은 **구현하지 않은 설계 분석**이다. "이렇게 고쳤다"가 아니라 "이렇게 고칠 수 있다"고 말한다. 원리는 [학습 7.6](learning-guide.md#76-커밋이-많아지면-어디가-느려질까), 장단점과 측정값은 [DESIGN.md §8](design/DESIGN.md#8-규모-증가에-따른-병목과-개선-전략)에 있다.

**Q17. 커밋이 1천 개에서 10만 개로 늘면 어디가 먼저 느려지는가?**

`LOG`·`PATH`·`ANCESTORS`이다. 실행할 때마다 모든 커밋의 부모 표를 새로 만들고 버리기 때문이다. 일의 양은 V + E이므로 커밋이 100배면 약 100배가 된다. 바로 옆 커밋의 `PATH`처럼 답이 작아도 마찬가지이다. 반대로 `COMMIT`과 드문 단어의 `SEARCH`는 거의 그대로이다.

**Q18. 그 병목은 어떤 자료구조로 개선할 수 있는가?**

부모와 자식을 적은 **인접 목록을 저장소에 계속 두고**, 커밋할 때 새 커밋의 연결만 추가한다. 커밋은 바뀌지 않으므로 추가만 하면 된다. `PATH`는 출발점을 찾으면 멈추고, `ANCESTORS`는 실제 조상만 방문하면 된다. 대신 메모리를 계속 쓰고, 커밋할 때 함께 갱신할 상태가 늘어난다. `LOG`는 모든 커밋을 출력하므로 O(V + E)보다 줄일 수 없다.

**Q19. 정렬과 검색은 규모가 커지면 어떻게 되는가?**

병합 정렬은 O(n log n)이라 커밋이 10배면 약 12~13배의 일을 한다. 작성자가 적다면 이름별로 묶고 이름만 정렬해 줄일 수 있다. 검색은 전체 커밋 수가 아니라 단어의 목록 길이에 좌우된다. 흔한 단어는 목록이 길어 느려지며, 목록 옆에 집합을 저장하면 여러 단어 검색이 빨라진다. 대신 메모리가 늘어난다.

**Q20. 7자리 hash로 커밋 10만 개를 감당할 수 있는가?**

감당할 수 있다. 값은 약 2억 7천만 개이고 10만 개는 그중 0.04%이다. 후보가 겹치는 일은 이론상 약 19번 생기지만 다음 빈 값을 쓰므로 중복은 발급되지 않는다. 훨씬 큰 규모라면 자릿수를 늘린다. 대신 사용자가 입력할 글자가 많아진다.

**Q21. 개선할 수 있는데 왜 지금 하지 않았는가?**

지금 규모에서는 충분히 빠르고, 알고리즘이 표 하나만 받는 단순한 함수라 시험하기 쉽기 때문이다. 개선한다면 먼저 측정하고, 효과가 가장 큰 인접 목록부터 바꾼 뒤, 이전 결과와 같은지 비교하겠다.

## 동료평가 기록

실제로 진행한 뒤에만 기록한다.

| 항목 | 1회 | 2회 | 3회 |
| --- | --- | --- | --- |
| 날짜와 환경 | 미진행 | 미진행 | 미진행 |
| STEP 1~7 CLI 시연 | 미진행 | 미진행 | 미진행 |
| STEP 8 내부 테스트 시연 | 미진행 | 미진행 | 미진행 |
| 받은 질문 | 미진행 | 미진행 | 미진행 |
| 대답하지 못한 질문과 보완할 점 | 미진행 | 미진행 | 미진행 |

평가 전에 확인할 것

- [ ] [직접 실습 가이드](hands-on-guide.md#11-학습자-기록)를 직접 실행하고 기록했다.
- [ ] 문서를 보지 않고 Q1~Q8과 Q17~Q18을 자신의 말로 설명할 수 있다.
- [ ] 평가에 사용할 PC에서 STEP 0을 실행했다.
- [ ] 공식 평가항목과 진행 방식을 확인했다.
