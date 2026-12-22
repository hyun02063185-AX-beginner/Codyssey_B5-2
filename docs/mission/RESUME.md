# RESUME — B5-2 Mini Git

- Updated: 2026-12-22
- Repo / Branch: https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2 · `feat/m1-core`
- Base: `main@fdc1e87` (`origin/main`과 같음, main 미병합)
- 브랜치 커밋: `1087605` 설계 문서 개정 → `9deec00` M1.1 알고리즘 구현·시험 → `2284c26` M1.1 결과 기록 → `b4b2655`·`a6b21fb`·`78aa42f` M1.2 → `afe50fd`·`ba6dc45`·`82e87d7` M1.3 → M1.4 커밋(`git log 82e87d7..`로 확인)
- Remote: `origin/feat/m1-core` = `82e87d7` (M1.3까지 push 완료, fetch로 확인). M1.4 커밋은 **push 안 함**
- Notion 미션 카드: https://app.notion.com/p/3d462d4e0380816eb1cec9a4338c6e49
- 운영 표준: v1.4 (2026-12-12) https://app.notion.com/p/42962d4e03808166a75fd2f5383b0d9e

## Phase / Gate

- M1.1 핵심 알고리즘: **완료** — GPT 독립 검수 적합(알고리즘 범위, 시험 30/30 재실행, Notion 미션 카드 기록), 원격 push 완료
- M1.2 커밋 모델·Hash·역색인: **완료** — GPT 독립 검수 적합(Python 3.12.16에서 47/47 재실행, Notion 미션 카드 기록), 원격 push 완료
- M1.3 Repository·모듈 통합: **완료** — GPT 독립 검수 적합(Python 3.12.16에서 71/71 재실행, D-19·D-20 수용 권고, Notion 미션 카드 기록), 원격 push 완료
- Phase: **M1.4 — CLI 통합·최종 기능 검증 (진행 중, 2026-12-22 Owner 작업 지시)**
- START_GATE: **PASS** (2026-12-22) — [START.md](START.md#start_gate-pass-2026-12-22)
- FEATURE_GATE: 미진행 (M1.4 이후)

## M1.4 착수 기록 (2026-12-22, Windows)

- 범위: `main.py`, `minigit/cli.py`, `minigit/errors.py`(문구 추가만), `tests/{test_cli,test_e2e}.py`, README. 보너스·학습·시연·스토리 자료 제외
- 시험: T-CLI-01~07, T-E2E-01~07 + 기존 71개 회귀
- 착수 전 회귀: Ran 71, OK (Python 3.14.6)
- 설계: D-19·D-20은 M1.4 작업 지시로 반영 확정. CLI 세부 규칙 D-21·D-22 추가
- 모델: Claude 지정 Opus 5.5 High, **실제 세션 Opus 5.6** / Codex GPT-6.2 Sol High(지정과 같음)
- Codex 한도: 5시간 32% 사용, 주간 67% 사용 → 착수 가능

## M1.3 착수 기록 (2026-12-22, Windows)

- 범위: `minigit/{repository,errors}.py`, `tests/test_repository.py`. CLI·`main.py`·보너스·스토리 제외, 기존 알고리즘·모듈 변경 금지
- 시험: T-MOD-03·04, T-HASH-04, T-IDX-05, T-REPO-01~11 + 기존 47개 회귀
- 착수 전 회귀: `python -m unittest discover -s tests` → Ran 47, OK (Python 3.14.6)
- 모델: Claude 지정 Opus 5.5 High, **실제 세션 Opus 5.6** / Codex GPT-6.2 Sol High(지정과 같음)
- Codex 한도: 5시간 17% 사용, 주간 65% 사용(23:05 세션 기록값) → 착수 가능

## M1.3 결과 (2026-12-22, Lead 독립 검증)

| 파일 | 내용 | 담당 |
| --- | --- | --- |
| `minigit/errors.py` | `MiniGitError`, 표준 오류 문구 | Codex |
| `minigit/repository.py` | `Session`(D-19), `Repository`: 브랜치·HEAD·커밋·색인·LOG·PATH·ANCESTORS·SEARCH 연결 | Codex |
| `tests/test_repository.py` | 신규 시험 24개 | Codex |
| `DESIGN.md`·`START.md`·`README.md` | 오래된 문구 정정, D-19·D-20 추가 | Claude (Lead) |

| 검증 | 결과 |
| --- | --- |
| `python -m unittest discover -s tests -v` (Python 3.14.6) | **Ran 71 — OK** (기존 47 + 신규 24) |
| `PYTHONHASHSEED=0/1/random`, `python -O` | 4회 모두 OK |
| T-MOD-03·04, T-HASH-04, T-IDX-05, T-REPO-01~11, T-CON-01~05 | PASS |
| 무작위 명령열 대조(Lead가 따로 만든 참조 모델) | 명령열 360개·커밋 5,042개에서 불일치 0. LOG 2,320 / PATH 1,520 / ANCESTORS 849 / 키워드 1,635 / 작성자 1,671회 비교 |
| 변이 시험 27개(저장소 밖 복사본) | 27개 모두 검출 |

| 중요 검증 항목 | 근거 |
| --- | --- |
| 전환 시 다른 브랜치 포인터 불변 | T-REPO-07(교대 COMMIT 6회), 변이 "모든 tip 이동"·"전환 시 tip 복사" 검출 |
| 반복 INIT 후 이력·hash 유일성 | T-REPO-03·T-HASH-04(같은 후보 강제), 변이 "저장소 재생성" 검출 |
| 커밋 실패 시 일관성 | 빈 메시지·시계·hash 생성·고갈·미등록 부모·중복 hash·색인 준비 예외마다 전체 상태 비교 후 정상 COMMIT 확인 |
| 없는 부모·순환 방지 | T-MOD-03. 미등록·자기 부모와 중복 hash 거부 |
| 검색 시 전체 순회 없음 | T-IDX-05(순회하면 예외를 내는 dict), 변이 "저장소 순회 검색" 2종 검출 |

독립 검토: Claude Opus 5.6(구현 비담당)이 소스·시험 전체를 읽고 DESIGN §2.3~§2.5·§3과 일치함을 확인했다. 수정이 필요한 지적은 없었다. 기존 알고리즘·모듈·시험 파일은 변경하지 않았다.

M1.4에서 처리할 점: `HashSpaceExhausted`는 `MiniGitError`가 아니므로 CLI가 따로 처리해야 REPL이 계속된다. 표시 문구는 DESIGN에 아직 없다.

## M1.2 착수 기록 (2026-12-22, Windows)

- 범위: `minigit/{models,hashing,index}.py`, `tests/{test_models,test_hashing,test_index}.py`. Repository·CLI·보너스·스토리 제외, M1.1 알고리즘 변경 금지
- 시험: T-MOD-01·02, T-HASH-01~03·05, T-IDX-01~04 + 기존 30개 회귀
- 환경: Windows 11 Pro, Git 2.54.0, Python 3.14.6(`python`). 3.10~3.13 인터프리터 없음 → T-CON-06 계속 미검증
- 착수 전 회귀: `python -m unittest discover -s tests -v` → Ran 30, OK
- Codex 한도: 5시간 12% 사용, 주간 64% 사용(22:47 세션 기록값) → 착수 가능

## M1.2 결과 (2026-12-22, Lead 독립 검증)

| 파일 | 내용 | 담당 |
| --- | --- | --- |
| `minigit/models.py` | `Commit` frozen dataclass. 필수 5개 필드 + `branch`(D-16) | Codex |
| `minigit/hashing.py` | `HashGenerator.issue()`, `HashSpaceExhausted` | Codex |
| `minigit/index.py` | `tokenize`, `normalize_author`, `InvertedIndex`, `search_keywords`(AND) | Codex |
| `tests/test_{models,hashing,index}.py` | 신규 시험 17개 | Codex |

DESIGN에 없어 Lead가 정한 세부: `parents`가 tuple이 아니면 `TypeError`, hash 폭은 1~40, 잘못된 후보는 `ValueError`, 발급 요청이 실패해도 counter 증가, `get()`은 복사본 반환, 토큰이 없는 질의는 빈 결과.

| 검증 | 결과 |
| --- | --- |
| `python -m unittest discover -s tests -v` (Python 3.14.6) | **Ran 47 — OK** (기존 30 + 신규 17) |
| `PYTHONHASHSEED=0/1/42/12345/random`, `python -O` | 6회 모두 OK |
| T-MOD-01·02, T-HASH-01·02·03·05, T-IDX-01~04 | PASS |
| T-CON-01~05 (새 파일 포함) | PASS |
| 검색 무작위 대조(메시지 직접 순회 참조 구현) | 질의 10,000개 불일치 0 (복수 토큰이며 결과가 있는 질의 2,101개) |
| Hash 무작위 대조(폭 1·2, 전 범위 소진 40회) | 발급 5,440개 불일치 0, 모두 고갈 예외 확인 |
| 기본 7자리 Hash 200,000개 발급 | 중복 0 |
| 변이 시험 24개(저장소 밖 복사본) | 23개 검출. 미검출 1개는 최단 posting 선택을 뒤집은 것으로 결과가 같고 성능만 다름 |

독립 검토: Claude Opus 5.6(구현 비담당)이 소스·시험 전체를 읽고 DESIGN §2.1·§2.2·§3.4와 일치함을 확인했다. 수정이 필요한 지적은 없었다. M1.1 파일은 변경하지 않았다.

## M1.1 변경 파일

| 커밋 | 파일 | 담당 |
| --- | --- | --- |
| `1087605` | `DESIGN.md`, `TEST_PLAN.md`, `REQUIREMENTS.md`, `START.md`, `README.md` | Claude (Lead) |
| `9deec00` | `minigit/__init__.py`, `minigit/algorithms/{__init__,sorting,dag,path,ancestors}.py` | Codex (구현) |
| `9deec00` | `tests/{graph_fixtures,test_sorting,test_dag,test_path,test_ancestors,test_constraints}.py` | Codex (시험) |
| 이 커밋 | `docs/mission/RESUME.md` | Claude (Lead) |

M0 검토 사항 반영(`1087605`): D-02·D-08·D-12·D-13·D-18 확정, 필수 요구사항 36개 명시, 선형 이력과 연결 그래프 구분, `No path` CLI 검증 T-CLI-07(M1.4) 추가, 16^7 hash 범위·선형 탐사·고갈 예외, author 동률 규칙(casefold → 코드 포인트 → 위상 순서), 3.10 정적 검사(T-CON-04)와 실제 실행(T-CON-06) 분리.

## M1.1 시험 결과 (2026-12-22, Lead 독립 재실행)

환경: 교육장 Mac, Darwin 24.6.0, Python 3.12.13 (`/usr/local/bin/python3.12`), 외부 패키지 없음.

| 명령 | 결과 |
| --- | --- |
| `python3.12 -m unittest discover -s tests -v` | **Ran 30 tests — OK** |
| `PYTHONHASHSEED=0/1/42/12345/random` 각 1회 | 5회 모두 OK (set·dict 순회 순서와 무관) |
| `python3.12 -O -m unittest discover -s tests` | OK (assert 제거 모드에서도 동작) |

| 시험 ID | 메서드 수 | 결과 | 비고 |
| --- | --- | --- | --- |
| T-SORT-01~05 | 5 | PASS | 안정성(역순 포함), date·author 키는 시험용 레코드로 대체(Commit 모델은 M1.2) |
| T-DAG-01~06 | 6 | PASS | 무작위 DAG는 삽입 순서를 섞어 넣음, 다중 루트·다중 부모 발생 단언 |
| T-PATH-01~08 | 8 | PASS | T-PATH-07: 무작위 DAG 30개 × 모든 순서쌍 897개를 DFS 전수 탐색과 대조. 그중 동률(최단 경로 2개 이상) 50쌍, 경로 없음 174쌍 |
| T-ANC-01~05 | 6 | PASS | T-ANC-05는 순서·오류 2개 메서드 |
| T-CON-01~05 | 5 | PASS | 그 시점에 존재하는 `minigit/`·`tests/` 대상 |

### 정적 검사 변이 시험 (Lead, 저장소 밖 복사본)

일부러 위반을 넣어 시험이 실패하는지 확인했다.

| 넣은 위반 | 결과 |
| --- | --- |
| `sorted()` 호출 / `.sort()` 호출 / `f = sorted` 간접 참조 | 검출 |
| `import heapq` / `import graphlib` | 검출 |
| algorithms 모듈의 `minigit` 내부 import | 검출 |
| `except*` / `from typing import Self` | 검출 |
| 공개 함수 docstring 누락 | 검출 |
| 병합 비교를 `<=`로 변경(불안정) / PATH 동률 최대 선택 / Kahn LIFO | 검출 |
| `getattr(x, "sort")` 문자열 동적 접근 | **미검출 — 정적 검사 한계(알려진 공백)**, 코드 리뷰로 보완 |

## M1.1 독립 검토 기록

- 검토자: Claude Opus 5.5 High (구현 담당 아님). 전 소스·시험 정독, 재실행, 변이 시험.
- 1차 지적 4건 → Codex 수정 1회 → 지적 영역 재확인 완료.
  - F1 T-CON-01이 `sorted` 간접 참조를 놓침 → 모든 이름·속성 참조 금지로 확대 — 해결
  - F2 T-PATH-07이 동률 사례가 실제 대조되었는지 단언하지 않음 → 동률 쌍 수 > 0 단언 — 해결
  - F3 `dag.py`의 `set()` 순회로 오류 검출 순서 비결정 → `dict.fromkeys` — 해결
  - F4 `path.py`의 `assert`가 `-O`에서 사라짐 → `RuntimeError` — 해결
- 설계 일치 확인: 함수 시그니처·ValueError 조건·FIFO 동률·BFS 순서·안정 역순 정렬이 DESIGN §3과 일치. 알고리즘 구현에 `min`/`max` 미사용.

## 요구사항별 상태 (필수 36개)

`PASS(알고리즘)`·`PASS(모듈)` = 순수 함수·개별 모듈 수준에서 검증, Repository·CLI 통합은 미진행. 통합 전에는 요구사항 완료로 보지 않는다.

M1.1 종료 시점 집계(아래 표 기준 정정): 현재 파일 검사 PASS 4 / 알고리즘 PASS 10 / 부분 1(R-DAG-03) / 정적 PASS·실행 미검증 1(R-CON-01) / 미진행 20 = 36. 이전 보고의 7·6·1·1·21은 오류였다.

M1.2 종료 시점 집계: 현재 파일 검사 PASS 4 / 알고리즘·모듈 PASS 17 / 부분 1 / 정적 PASS·실행 미검증 1 / 미진행 13 = 36.

**M1.3 종료 시점 집계(아래 표)**: 현재 파일 검사 PASS 4 / Repository 통합까지 PASS 24 / 정적 PASS·실행 미검증 1 / 미진행 7 = 36. `PASS(통합)`도 CLI 출력은 확인하지 않은 상태이다.

| 요구사항 | 상태 | 근거 |
| --- | --- | --- |
| R-SORT-01 정렬 API 금지 | PASS (현재 파일) | T-CON-01, 이후 단계마다 재실행 |
| R-SORT-02 비교 기준 교체 | PASS (통합) | T-SORT-01~05, Repository LOG 정렬 시험 |
| R-CON-02 그래프 라이브러리 금지 | PASS (현재 파일) | T-CON-02 |
| R-CON-03 정렬 관련 API 전부 금지 | PASS (현재 파일) | T-CON-01 (동적 `getattr` 접근은 리뷰로 보완) |
| R-CON-04 알고리즘 분리 | PASS (통합) | T-CON-03, Repository는 기존 함수를 호출만 함 |
| R-CON-05 docstring | PASS (현재 파일) | T-CON-05 |
| R-CON-01 Python 3.10+ | 정적 PASS / **실제 실행 미검증** | T-CON-04 PASS, T-CON-06 미진행(3.10 인터프리터 없음) |
| R-DAG-01 커밋 필드 | PASS (통합) | T-MOD-01, T-REPO-09 |
| R-DAG-02 0개 이상 부모 | PASS (통합) | T-MOD-02, 다중 부모·다중 루트 그래프 주입 시험 |
| R-DAG-03 DAG | PASS (통합) | T-MOD-03, T-DAG-06 |
| R-DAG-04 hash 조회 | PASS (통합) | T-MOD-04 |
| R-DAG-05 hash 유일성 | PASS (통합) | T-HASH-01~05, T-REPO-11 |
| R-IDX-01 전체 순회 없는 검색 | PASS (통합) | T-IDX-05 |
| R-IDX-02·03·04 토큰·keyword·author 색인 | PASS (통합) | T-IDX-01~04, T-REPO-10 |
| R-CMD-01·02·03·04 INIT·BRANCH·SWITCH·COMMIT | PASS (통합) | T-REPO-01~11. CLI는 M1.4 |
| R-CMD-05·06·07 LOG | PASS (통합) | T-DAG-01~05, T-SORT-03·04. CLI는 M1.4 |
| R-CMD-08·09·10 PATH | PASS (통합) | T-PATH-01~08. CLI `No path` 출력은 T-CLI-07(M1.4) |
| R-CMD-11 ANCESTORS | PASS (통합) | T-ANC-01~05. CLI는 M1.4 |
| R-CMD-12·13 SEARCH | PASS (통합) | T-IDX-02~05. CLI는 M1.4 |
| R-CLI-01~05, R-CON-06, R-SUB-01 | 미진행 | M1.4 범위 |

## 미진행·미검증 시험

- 미진행(모듈 없음, 통과로 간주하지 않음): T-CLI-01~07, T-E2E-01~07
- 미검증: T-CON-06 Python 3.10 실제 실행(2026-12-22 교육장 Mac·Windows 모두 3.10 없음), 공식 플랫폼 원문 직접 대조

## Herdr worker 환경 — Windows (M1.3 실측)

- `b52-m13`(`w9:p4`, Lead가 생성): M1.2와 같은 방식(WindowsApps 제외 PATH + `--no-daemon`)으로 정상 동작. 세션 기록에서 gpt-6.2-sol·high·workspace-write·on-request 확인
- M1.2의 두 worker pane은 M1.3 시작 시 이미 닫혀 있었음
- 주의: `herdr agent prompt --wait`가 작업 시작 직후 조기 반환된 적이 있다. 완료 판단 전에 `agent get` 상태와 산출 파일을 확인한다

## Herdr worker 환경 — Windows (M1.2 실측)

- 기존 `b52-impl`(`w9:p2`, 공유 daemon 사용): `CreateProcessAsUserW failed: 5`로 명령 실행 실패, 파일 변경 없음. 종료하지 않고 그대로 둠
- `b52-impl2`(`w9:p3`, Lead가 생성): 운영 표준 시작 게이트 §7-A 방식(pane PATH에서 WindowsApps 제외 + `--no-daemon`) → **workspace-write 파일 쓰기·시험 실행 정상**
- 실행 인자: `-m gpt-6.2-sol -c model_reasoning_effort=high -s workspace-write -a on-request --no-daemon`

## Herdr worker 환경 — 교육장 Mac (M1.1 실측)

- Lead: Claude Opus 5.5 High, pane `w4:p1`
- Worker: `b52-impl`, pane `w4:p2`(Lead가 생성), Codex CLI 0.179.0, `--model gpt-6.2-sol -c model_reasoning_effort=high --sandbox workspace-write --ask-for-approval on-request`, Herdr 0.9.5
- 최초 실행 시 Codex 폴더 신뢰 화면 → Owner가 직접 승인(에이전트 자동 입력 없음)
- workspace-write 구현 동작 확인(파일 생성·시험 실행 정상, 허용 범위 밖 변경 없음, Git 상태 변경 없음)
- 다른 미션 pane(`w3:p1`, B5-1 계열)은 조회만 하고 조작하지 않음

## M1.3 작업 기록 (운영 표준 §5-A.4)

```txt
WORK_LEVEL: L2
LEAD_AGENT: Claude Opus 5.6 (지정 Opus 5.5 High와 다름 — 세션 실제 모델)
REVIEW_AGENT: Claude Opus 5.6 (구현 비담당 독립 검토)
IMPL_AGENT: Codex GPT-6.2 Sol High (b52-m13)
SCOPE: minigit/{repository,errors}.py, tests/test_repository.py 신규, 문서 4개 / 보호: 기존 모듈·시험, 다른 저장소
REUSED_BASELINE: 78aa42f (M1.2, 47 tests)
QA_RUN: python -m unittest discover -s tests -v → Ran 71, OK (+ 해시 시드 3종, -O, 참조 모델 대조, 변이 27개)
CONTEXT_HANDOFF: docs/mission/RESUME.md + feat/m1-core
USAGE: Codex 5시간 17% → 32% 사용, 주간 65% → 67% 사용(세션 기록값). Claude 미측정
TOKEN_WASTE_OBSERVED: worker 대기 조기 반환으로 검증 명령을 한 번 헛실행
```

## M1.2 작업 기록 (운영 표준 §5-A.4)

```txt
WORK_LEVEL: L2
LEAD_AGENT: Claude Opus 5.6 (지시서 기준 Opus 5.5 High와 다름 — 세션 실제 모델)
REVIEW_AGENT: Claude Opus 5.6 (구현 비담당 독립 검토)
IMPL_AGENT: Codex GPT-6.2 Sol High (b52-impl2)
SCOPE: minigit/{models,hashing,index}.py, tests 3개 신규, RESUME / 보호: M1.1 파일, B5-1, 다른 저장소
REUSED_BASELINE: 2284c26 (M1.1, 30 tests)
QA_RUN: python -m unittest discover -s tests -v → Ran 47, OK (+ 해시 시드 5종, -O, 변이·무작위 대조)
CONTEXT_HANDOFF: docs/mission/RESUME.md + feat/m1-core
USAGE: Codex 5시간 12% → 17% 사용, 주간 64% → 65% 사용(세션 기록값). Claude 미측정
TOKEN_WASTE_OBSERVED: 첫 worker가 --no-daemon 없이 실행되어 지시를 한 번 더 보냄
```

## M1.1 작업 기록 (운영 표준 §5-A.4)

```txt
WORK_LEVEL: L2
LEAD_AGENT: Claude Opus 5.5 High (설계 문서 개정·독립 검토·커밋)
REVIEW_AGENT: Claude Opus 5.5 High (구현 비담당 독립 검토)
IMPL_AGENT: Codex GPT-6.2 Sol High (b52-impl)
SCOPE: minigit/algorithms/*, tests/* 신규, docs 5개 개정 / 보호: B5-1 영역, 공식 원문 전문
REUSED_BASELINE: main@fdc1e87 (M0 문서)
QA_RUN: python3.12 -m unittest discover -s tests -v → Ran 30, OK (+ 해시 시드 5종, -O, 변이 시험)
CONTEXT_HANDOFF: docs/mission/RESUME.md + feat/m1-core
USAGE: Codex 5h 한도 잔량 33% → 14% (Codex TUI 표시값). Claude 미측정
TOKEN_WASTE_OBSERVED: Codex가 착수 시 M0 상태로 남은 RESUME과 개정된 START를 대조하는 데 시간 사용(RESUME 선갱신 누락)
```

## 권한 경계

- Claude: 로컬 작업·로컬 커밋까지. push·PR·병합은 Owner 결정 후.
- Codex: 허용 파일 쓰기·시험 실행만. Git 상태 변경 금지.
- 다른 미션 저장소(B5-1 등)·세션 변경 금지.

## 다음 담당 / 다음 작업

1. **Owner**: M1.3 결과 승인, `feat/m1-core` push, M1.4 착수 결정
2. **M1.4 (승인 후)**: `cli.py`·`main.py` + T-CLI-01~07(`No path` 주입 시험 포함), T-E2E-01~07, R-CON-06 리뷰
3. M1.4 이후 FEATURE_GATE 판정

## Pending Owner decision

- M1.3 승인(D-19·D-20 포함) 및 M1.4 착수
- M1.3 커밋의 원격 push
- Claude 모델: 지정 Opus 5.5 High와 실제 Opus 5.6의 차이 유지 또는 변경
- Hash 고갈 시 CLI에 표시할 문구(M1.4)
- worker pane `b52-m13` 유지 또는 종료

## 새 PC에서 재구성

```bash
git clone https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2.git
cd Codyssey_B5-2
git switch feat/m1-core
python3.12 --version                        # 3.10 이상
python3.12 -m unittest discover -s tests -v # M1.3 기준 71 tests OK (Windows는 python)
```

M1.3 커밋은 push 전까지 집 Windows의 로컬 저장소에만 있다. 원격에서 받으면 M1.2(47 tests)까지만 있다.
