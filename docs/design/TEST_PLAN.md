# B5-2 테스트 계획 (M0)

- 프레임워크: 표준 `unittest` (외부 패키지 없음, `pytest` 미설치 확인)
- 실행: `python3.12 -m unittest discover -s tests -v`
- 3.10 호환 확인은 두 가지로 **구분**한다.
  - 정적 호환 검사(T-CON-04): 3.12에서 `ast.parse(..., feature_version=(3, 10))` + 3.11+ 전용 모듈·이름 AST 검사. 매 실행.
  - 실제 실행 시험(T-CON-06): Python 3.10 인터프리터로 전체 시험 실행. 인터프리터가 없으면 `미검증`으로 기록하며 정적 검사 통과로 대체하지 않는다.
- 상태: M1.1 개정(2026-12-22). 단계별 구현 대상은 §0. 아직 존재하지 않는 모듈의 시험은 `미진행`이며 통과로 간주하지 않는다.

## 0. 단계별 시험 범위 (M1 세분)

| 단계 | 구현 대상 | 시험 |
| --- | --- | --- |
| **M1.1** | `minigit/algorithms/` (sorting·dag·path·ancestors) | T-SORT-01~05, T-DAG-01~06, T-PATH-01~08, T-ANC-01~05, T-CON-01~05 |
| M1.2 | `models.py`·`hashing.py`·`index.py` | T-MOD-01·02, T-HASH-01~03·05, T-IDX-01~04 |
| M1.3 | `repository.py`·`errors.py` | T-MOD-03·04, T-HASH-04, T-IDX-05, T-REPO-01~11 |
| M1.4 | `cli.py`·`main.py` | T-CLI-01~07, T-E2E-01~07 |
| 환경 | Python 3.10 인터프리터 | T-CON-06 (인터프리터가 있을 때만) |

T-CON-01~05는 각 단계에서 그 시점에 존재하는 파일 전체를 대상으로 다시 실행한다.

## 1. 시험 원칙

1. **알고리즘은 Repository 없이 순수 함수로 시험한다.** 직접 만든 그래프(아래 고정 그래프)를 넣어 다중 부모·다중 루트·비연결 그래프처럼 필수 CLI로 만들 수 없는 경우를 검증한다.
2. **시계와 hash 생성기를 주입한다.** 같은 시각·다른 작성자·강제 충돌을 재현 가능하게 만든다.
3. **CLI 시험은 입출력 주입**(`run_repl(input_fn, output_fn)`)으로, 최종 확인은 `main.py`를 실제 프로세스로 실행(stdin 입력)하여 수행한다.
4. **제약 위반은 정적 검사로 매번 확인한다.** 사람의 리뷰에만 맡기지 않는다.
5. 공식 요구 시험과 설계 결정(D-xx) 시험을 이름으로 구분한다(`test_d02_...`).

## 2. 고정 시험 그래프

hash는 모두 7자리 고정 폭이다(D-14 전제).

| 이름 | 구조 (자식 → 부모) | 용도 |
| --- | --- | --- |
| G-LINE | `c2→c1`, `c3→c2` | 선형 이력(각 커밋의 자식 ≤ 1) |
| G-FORK | `f1→r`, `m1→r` (원문 참고 예시와 같은 모양) | 기본 분기: 비선형이지만 연결된 트리 |
| G-TREE | `r` 아래 2단계 분기(필수 CLI로 만들 수 있는 모양) | 루트 1개 연결 트리, 모든 쌍에 경로 존재 |
| G-DIAMOND | `a→r`, `b→r`, `m→(a, b)` | 다중 부모, 공통 조상, PATH 동률 |
| G-TIE-DEEP | 두 최단 경로의 **두 번째 이후 hash**에서 사전순이 갈리는 그래프 | 탐욕 선택 정당성 |
| G-DISJOINT | `{r1, x1→r1}`, `{r2, x2→r2}` | 루트 2개 비연결 그래프, `No path` (필수 CLI로는 만들 수 없음) |
| G-SHUFFLED | 삽입 순서가 위상 순서가 아닌 dict(자식이 부모보다 먼저) | 위상 정렬이 삽입 순서에 의존하지 않음 |
| G-RANDOM | 고정 seed로 생성한 소형 무작위 DAG 30개(노드 ≤ 9) | 전수 탐색 참조 구현과 대조 |

## 3. 단위 시험

### 3.1 모델·hash — `test_models.py`, `test_hashing.py`

| ID | 요구 | 시험 내용 |
| --- | --- | --- |
| T-MOD-01 | R-DAG-01 | Commit에 hash·message·author·timestamp·parents 필드가 있고 frozen(변경 시 예외) |
| T-MOD-02 | R-DAG-02 | parents 0개(최초)·1개·2개 커밋 생성 가능 |
| T-MOD-03 | R-DAG-03 | 존재하지 않는 부모를 가진 커밋 추가는 거부된다. 순환 그래프를 `topological_order()`에 넣으면 예외 |
| T-MOD-04 | R-DAG-04 | 저장소가 dict 기반이며 hash로 Commit을 조회한다 |
| T-HASH-01 | R-DAG-05 | 1,000개 발급 결과에 중복 없음, 모두 7자리 소문자 16진수 |
| T-HASH-02 | R-DAG-05, D-01 | 같은 message·author·timestamp 입력을 반복해도 서로 다른 hash |
| T-HASH-03 | R-DAG-05, D-01 | 주입한 함수가 충돌 hash를 내면 재계산하여 다른 hash를 발급 |
| T-HASH-04 | R-DAG-05, D-02 | 반복 INIT 전후에 발급한 hash가 겹치지 않음(세션 생성기 공유) |
| T-HASH-05 | D-14 | 발급 범위를 작게 주입(예: 폭 1 → 16개)하면 16개까지 모두 서로 다르게 발급되고 17번째에 `HashSpaceExhausted`. 선형 탐사가 반드시 종료 |

### 3.2 역색인 — `test_index.py`

| ID | 요구 | 시험 내용 |
| --- | --- | --- |
| T-IDX-01 | R-IDX-02 | `tokenize("Add Login  feature")` = `["add", "login", "feature"]`, 한 메시지의 중복 토큰은 1회 |
| T-IDX-02 | R-IDX-03, R-CMD-12 | keyword posting이 생성 순서로 쌓이고 대소문자 무관(`LOGIN` 질의 → `login` 토큰) |
| T-IDX-03 | R-IDX-04, R-CMD-13, D-13 | 작성자가 다른 커밋(Alice/Bob/alice)에서 author 검색 결과가 정확. `alice` 질의는 `Alice`·`alice` 커밋 모두 반환 |
| T-IDX-04 | D-12 | 복수 단어 `"add login"`은 두 토큰 모두 있는 커밋만. `log`는 `login`과 불일치. 없는 키워드는 빈 결과 |
| T-IDX-05 | R-IDX-01 | 커밋 저장소를 **순회하면 예외를 내는 dict 하위 클래스**로 바꾼 뒤에도 SEARCH가 정상 동작(hash 조회만 사용) |

### 3.3 정렬 — `test_sorting.py`

| ID | 요구 | 시험 내용 |
| --- | --- | --- |
| T-SORT-01 | R-SORT-02 | 빈 목록·1개·이미 정렬·역순·중복 값에서 결과가 정답과 같음(정답은 직접 작성한 기대 목록) |
| T-SORT-02 | R-SORT-02 | 안정성: 같은 키의 원래 순서 보존. `reverse=True`에서도 보존 |
| T-SORT-03 | R-CMD-06, D-08 | date 키: 주입한 시계로 만든 커밋이 timestamp 오름차순. 같은 timestamp는 위상 순서 유지 |
| T-SORT-04 | R-CMD-07, D-08 | author 키 `(casefold, 원문)`: 입력 `Bob, alice, Alice, Carol, ALICE, alice` → `ALICE, Alice, alice, alice, Bob, Carol`. 같은 이름(`alice` 2개)은 입력(위상) 순서 유지 |
| T-SORT-05 | R-SORT-02 | 원본 목록을 변경하지 않음 |

### 3.4 그래프 알고리즘 — `test_dag.py`, `test_path.py`, `test_ancestors.py`

| ID | 요구 | 시험 내용 |
| --- | --- | --- |
| T-DAG-01 | R-CMD-05 | 모든 고정 그래프에서 출력된 각 커밋의 모든 부모가 그 커밋보다 앞에 있음(성질 검사) |
| T-DAG-02 | R-CMD-05 | G-SHUFFLED에서도 부모 우선 성질 유지(삽입 순서 비의존) |
| T-DAG-03 | D-07 | G-FORK 결과 = `r, f1, m1`. 동률 처리 결정적(같은 입력 2회 동일) |
| T-DAG-04 | D-07 | 위상 순서가 시간순과 다를 수 있음을 보이는 그래프에서 기대 순서 일치 |
| T-DAG-05 | R-CMD-05 | 모든 노드가 정확히 1회 출력. 빈 입력은 빈 목록 |
| T-DAG-06 | R-DAG-03 | 순환 그래프·미등록 부모 입력은 `ValueError` |
| T-PATH-01 | R-CMD-08 | G-LINE `c1→c3` = `c1, c2, c3` |
| T-PATH-02 | R-CMD-08 | 무방향: 자식→부모, 부모→자식, 형제 사이(G-FORK `f1→m1` = `f1, r, m1`) |
| T-PATH-03 | D-09 | 같은 커밋 = 길이 0 경로 `[h]` |
| T-PATH-04 | R-CMD-09 | G-DISJOINT의 다른 성분 사이 = `None` → CLI `No path` |
| T-PATH-05 | R-CMD-10 | G-DIAMOND `r→m`: 두 경로 중 hash가 작은 쪽 선택 |
| T-PATH-06 | R-CMD-10 | G-TIE-DEEP: 첫 단계가 아닌 이후 단계에서 갈리는 동률 |
| T-PATH-07 | R-CMD-10 | G-RANDOM 모든 노드 쌍(비연결 포함): 결과 = 전수 탐색 참조 구현의 최소 `"->".join(path)` 문자열, 길이 = 참조 최단 거리, 경로 없음 일치 |
| T-PATH-08 | §3.2 | 미등록 start/goal, 미등록 부모, hash 폭이 섞인 그래프는 `ValueError` |
| T-ANC-01 | R-CMD-11 | G-LINE `c3` 조상 = `c2, c1` |
| T-ANC-02 | R-CMD-11 | G-DIAMOND `m` 조상 = `{a, b, r}`, `r` 중복 없음 |
| T-ANC-03 | D-11 | 루트의 조상 = 빈 목록, 자기 자신 미포함 |
| T-ANC-04 | R-CMD-11 | G-RANDOM: 결과 집합 = 참조 구현(재귀 DFS)의 도달 가능 집합, 중복 없음 |
| T-ANC-05 | D-11 | BFS 순서: 가까운 조상 먼저, 같은 거리는 parents 저장 순서. 미등록 start는 `ValueError` |

## 4. Repository 시험 — `test_repository.py`

| ID | 요구 | 시험 내용 |
| --- | --- | --- |
| T-REPO-01 | R-CMD-01 | INIT 후 브랜치 `{main: None}`, HEAD = main, user 설정 |
| T-REPO-02 | D-03 | INIT 전 다른 명령 = `Not initialized` |
| T-REPO-03 | D-02 | 반복 INIT(확정안): 커밋·브랜치·HEAD 유지, user 변경, 이후 커밋의 author가 새 사용자 |
| T-REPO-04 | R-CMD-02 | BRANCH가 현재 HEAD 커밋을 가리킴, HEAD는 바뀌지 않음 |
| T-REPO-05 | D-04 | 빈 HEAD에서 BRANCH = `No commits yet` |
| T-REPO-06 | D-05 | 중복 BRANCH = `Branch already exists: <b>`, 잘못된 이름 = `Invalid args`, 상태 불변 |
| T-REPO-07 | R-CMD-03 | SWITCH 후 COMMIT은 전환한 브랜치만 전진, 다른 브랜치 tip 불변 |
| T-REPO-08 | D-06 | 없는 브랜치 SWITCH = `Unknown branch: <b>`, HEAD 불변. 현재 브랜치 = `Already on: <b>` |
| T-REPO-09 | R-CMD-04, D-04 | 최초 COMMIT parents = `()`, 다음 COMMIT parents = `(이전 tip,)` |
| T-REPO-10 | R-CMD-04 | COMMIT 직후 keyword·author 인덱스에 새 hash 등록 |
| T-REPO-11 | R-DAG-05 | 짧은 시간 다수 COMMIT(고정 시계)에서도 hash 중복 없음 |

## 5. CLI 시험 — `test_cli.py`

| ID | 요구 | 시험 내용 |
| --- | --- | --- |
| T-CLI-01 | R-CLI-01 | `init`·`INIT`·`Init`, `log`·`LOG` 모두 동작 |
| T-CLI-02 | R-CLI-02 | `COMMIT "Add login feature"`, `INIT "Alice Kim"`, `SEARCH "add login"` 인자 1개로 처리 |
| T-CLI-03 | D-10 | 따옴표 없는 공백 인자·빈 인자·짝 없는 따옴표 = `Invalid args` |
| T-CLI-04 | R-CLI-03 | `--sort-by=date`, `--sort-by=author`, `--author=Alice`, `--author="Alice Kim"` 허용. `--sort-by=size`, `--sort-by`, `--author=`, `-author=x` = `Invalid args`. 하이픈 키워드(D-21): `SEARCH -fix`, `SEARCH -- --force`, `SEARCH -- --author=Alice`는 키워드 검색 |
| T-CLI-05 | R-CLI-04 | 표준 오류 문구 정확 일치(DESIGN §4.2 표 전부), 오류 후 REPL 계속 |
| T-CLI-06 | R-CLI-05 | 프롬프트 `mini-git> ` 출력, `exit`·`QUIT`·EOF로 종료, 빈 줄 무시, `Unknown command: <x>` |
| T-CLI-07 | R-CMD-09 | **경로 없음 CLI 출력**: 비연결 그래프(G-DISJOINT)를 미리 넣은 Repository를 세션에 주입하고 `PATH x1 x2` 출력이 정확히 `No path`인지 확인. 필수 CLI 조작만으로는 비연결 그래프를 만들 수 없으므로(DESIGN §7 주의) 주입 방식으로 검증 |

## 6. 종단 시험 — `test_e2e.py` (`main.py` 실제 실행)

`subprocess`로 `sys.executable main.py`를 실행하고 stdin으로 명령을 보낸다. hash·시각은 출력에서 추출해 이후 명령에 사용한다.

| ID | 요구 | 시나리오 |
| --- | --- | --- |
| T-E2E-01 | R-SUB-01 | `main.py` 실행 → 프롬프트 → `exit` 정상 종료(exit code 0) |
| T-E2E-02 | R-CMD-05 | init → commit → branch feature → switch feature → commit → switch main → commit → `log`: 부모 우선, 4개 필드 식별 가능 |
| T-E2E-03 | R-CMD-06 | 위 이력에서 `log --sort-by=date` 순서가 timestamp 오름차순 |
| T-E2E-04 | R-CMD-07, D-02 | INIT 재실행으로 작성자를 바꿔 Bob·Alice·alice 커밋 생성 → `log --sort-by=author` 순서 확인(D-02 확정안) |
| T-E2E-05 | R-CMD-12 | `search login`, `search "add login"`, `search none` |
| T-E2E-06 | R-CMD-13 | `search --author=Alice`, `search --author=bob` |
| T-E2E-07 | R-CMD-08, R-CMD-11 | `path`·`ancestors`로 분기 이력 탐색, 없는 hash = `Unknown commit: <h>` |

## 7. 제약 정적 시험 — `test_constraints.py`

`ast`로 `main.py`, `minigit/**/*.py`를 파싱해 검사한다. `tests/`는 import 허용 목록(T-CON-02)에서 제외하되, 참조 구현도 정렬 API를 쓰지 않도록 T-CON-01은 `tests/`에도 적용한다.

| ID | 요구 | 검사 |
| --- | --- | --- |
| T-CON-01 | R-SORT-01, R-CON-03 | `sorted` 이름 호출, `.sort` 속성 호출, `heapq`·`bisect` import 없음 |
| T-CON-02 | R-CON-02 | `graphlib`·`networkx`·`igraph` 등 그래프 라이브러리 import 없음. import는 허용 목록(표준 라이브러리 일부)만 |
| T-CON-03 | R-CON-04 | `minigit/algorithms/`의 각 모듈이 `minigit`의 다른 모듈을 import하지 않음(순수성) |
| T-CON-04 | R-CON-01 | **정적 호환 검사**: `ast.parse(..., feature_version=(3, 10))` 통과, 3.11+ 전용 모듈(`tomllib`)·구문(`except*`)·`typing.Self` 미사용 |
| T-CON-05 | R-CON-05 | 공개 모듈·클래스·함수에 docstring 존재 |
| T-CON-06 | R-CON-01 | **실제 실행 시험**: Python 3.10 인터프리터로 전체 시험 실행. 인터프리터 없으면 `미검증`(정적 검사로 대체하지 않음) |

## 8. 경계 조건 대응 확인

| 경계 조건 | 결정 | 시험 |
| --- | --- | --- |
| 최초 커밋과 빈 HEAD | D-04 | T-REPO-05, T-REPO-09 |
| hash 세션 내 유일성 | D-01 | T-HASH-01~04, T-REPO-11 |
| 브랜치 중복 생성·잘못된 전환 | D-05, D-06 | T-REPO-06, T-REPO-08 |
| PATH 동률 사전순 | §3.2 | T-PATH-05~07 |
| 기본 LOG와 정렬 옵션의 관계 | D-08 | T-SORT-03~04, T-DAG-04 |
| 복수 단어 검색 | D-12 | T-IDX-04, T-CLI-02 |
| 작성자가 다른 커밋의 정렬·검색 | D-02, D-13 | T-IDX-03, T-SORT-04, T-E2E-04 |
| 반복 INIT 상태 규칙 | D-02 | T-REPO-03, T-HASH-04 |
| 표준 정렬 API·그래프 라이브러리 금지 | §5 | T-CON-01~02 |

## 9. 미검증으로 남는 항목 (M0 시점)

- Python 3.10 실제 인터프리터 실행(T-CON-06) — 2026-12-22 교육장 Mac에 3.10·3.11 없음
- Herdr worker 환경에서의 실행
- 공식 플랫폼 원문과의 직접 대조
- merge(보너스) 이후 CLI 기반 다중 부모 시나리오
