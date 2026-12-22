# RESUME — B5-2 Mini Git

- Updated: 2026-12-22
- Repo / Branch: https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2 · `feat/m1-core`
- Base: `main@fdc1e87` (`origin/main`과 같음, main 미병합)
- 브랜치 커밋: `1087605` 설계 문서 개정 → `9deec00` M1.1 알고리즘 구현·시험 → `2284c26` M1.1 결과 기록 → M1.2 커밋(`git log 2284c26..`로 확인)
- Remote: `origin/feat/m1-core` = `2284c26` (M1.1까지 push 완료, 2026-12-22 Windows에서 fetch로 확인). M1.2 커밋은 **push 안 함**
- Notion 미션 카드: https://app.notion.com/p/3d462d4e0380816eb1cec9a4338c6e49
- 운영 표준: v1.4 (2026-12-12) https://app.notion.com/p/42962d4e03808166a75fd2f5383b0d9e

## Phase / Gate

- M1.1 핵심 알고리즘: **완료** — GPT 독립 검수 적합(알고리즘 범위, 시험 30/30 재실행, Notion 미션 카드 기록), 원격 push 완료
- Phase: **M1.2 — 커밋 모델·Hash 생성기·역색인 (진행 중, 2026-12-22 Owner 작업 지시)**
- START_GATE: **PASS** (2026-12-22) — [START.md](START.md#start_gate-pass-2026-12-22)
- FEATURE_GATE: 미진행 (M1.4 이후)

## M1.2 착수 기록 (2026-12-22, Windows)

- 범위: `minigit/{models,hashing,index}.py`, `tests/{test_models,test_hashing,test_index}.py`. Repository·CLI·보너스·스토리 제외, M1.1 알고리즘 변경 금지
- 시험: T-MOD-01·02, T-HASH-01~03·05, T-IDX-01~04 + 기존 30개 회귀
- 환경: Windows 11 Pro, Git 2.54.0, Python 3.14.6(`python`). 3.10~3.13 인터프리터 없음 → T-CON-06 계속 미검증
- 착수 전 회귀: `python -m unittest discover -s tests -v` → Ran 30, OK
- Codex 한도: 5시간 12% 사용, 주간 64% 사용(22:47 세션 기록값) → 착수 가능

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

`PASS(알고리즘)` = 순수 함수 수준에서 검증, Repository·CLI 통합은 미진행. 통합 전에는 요구사항 완료로 보지 않는다.

M1.1 종료 시점 집계(아래 표 기준 정정): 현재 파일 검사 PASS 4 / 알고리즘 PASS 10 / 부분 1(R-DAG-03) / 정적 PASS·실행 미검증 1(R-CON-01) / 미진행 20 = 36. 이전 보고의 7·6·1·1·21은 오류였다.

| 요구사항 | 상태 | 근거 |
| --- | --- | --- |
| R-SORT-01 정렬 API 금지 | PASS (현재 파일) | T-CON-01, 이후 단계마다 재실행 |
| R-SORT-02 비교 기준 교체 | PASS (알고리즘) | T-SORT-01~05 |
| R-CON-02 그래프 라이브러리 금지 | PASS (현재 파일) | T-CON-02 |
| R-CON-03 정렬 관련 API 전부 금지 | PASS (현재 파일) | T-CON-01 (동적 `getattr` 접근은 리뷰로 보완) |
| R-CON-04 알고리즘 분리 | PASS (알고리즘) | T-CON-03 |
| R-CON-05 docstring | PASS (현재 파일) | T-CON-05 |
| R-CON-01 Python 3.10+ | 정적 PASS / **실제 실행 미검증** | T-CON-04 PASS, T-CON-06 미진행(3.10 인터프리터 없음) |
| R-DAG-02 0개 이상 부모 | PASS (알고리즘) | 다중 부모·다중 루트 그래프 시험. 모델은 M1.2 |
| R-DAG-03 DAG | 부분 | 순환 입력 ValueError(T-DAG-06). 불변식 강제는 M1.3 |
| R-CMD-05 LOG 부모 우선 | PASS (알고리즘) | T-DAG-01~05. CLI는 M1.4 |
| R-CMD-06·07 LOG 정렬 | PASS (알고리즘) | T-SORT-03·04. CLI는 M1.4 |
| R-CMD-08·09·10 PATH | PASS (알고리즘) | T-PATH-01~08. CLI `No path` 출력은 T-CLI-07(M1.4) |
| R-CMD-11 ANCESTORS | PASS (알고리즘) | T-ANC-01~05 |
| R-CLI-01~05, R-DAG-01·04·05, R-IDX-01~04, R-CMD-01~04·12·13, R-CON-06, R-SUB-01 | 미진행 | M1.2~M1.4 범위 |

## 미진행·미검증 시험

- 미진행(모듈 없음, 통과로 간주하지 않음): T-MOD-01~04, T-HASH-01~05, T-IDX-01~05, T-REPO-01~11, T-CLI-01~07, T-E2E-01~07
- 미검증: T-CON-06 Python 3.10 실제 실행(2026-12-22 교육장 Mac에 3.10·3.11 없음), 공식 플랫폼 원문 직접 대조

## Herdr worker 환경 (실측)

- Lead: Claude Opus 5.5 High, pane `w4:p1`
- Worker: `b52-impl`, pane `w4:p2`(Lead가 생성), Codex CLI 0.179.0, `--model gpt-6.2-sol -c model_reasoning_effort=high --sandbox workspace-write --ask-for-approval on-request`, Herdr 0.9.5
- 최초 실행 시 Codex 폴더 신뢰 화면 → Owner가 직접 승인(에이전트 자동 입력 없음)
- workspace-write 구현 동작 확인(파일 생성·시험 실행 정상, 허용 범위 밖 변경 없음, Git 상태 변경 없음)
- 다른 미션 pane(`w3:p1`, B5-1 계열)은 조회만 하고 조작하지 않음

## 작업 기록 (운영 표준 §5-A.4)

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

1. **Owner**: M1.1 결과 승인, `feat/m1-core` push 여부, M1.2 착수 결정
2. **M1.2 (승인 후)**: `models.py`·`hashing.py`·`index.py` + T-MOD-01·02, T-HASH-01~03·05, T-IDX-01~04
   - 착수 전 Codex 사용 한도 확인 필요(M1.1 종료 시 5h 잔량 14%)
   - 착수 시 이 RESUME을 먼저 M1.2 상태로 갱신하여 worker가 오래된 상태를 대조하지 않게 한다
3. M1.3 Repository → M1.4 CLI·종단 시험(T-CLI-07 `No path` 주입 시험 포함)

## Pending Owner decision

- M1.1 승인 및 다음 단계(M1.2) 착수
- `feat/m1-core` 원격 push 여부
- worker pane `w4:p2`(b52-impl) 유지 또는 종료

## 새 Mac에서 재구성

```bash
git clone https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2.git
cd Codyssey_B5-2
git switch feat/m1-core                     # push 이후 가능
python3.12 --version                        # 3.10 이상
python3.12 -m unittest discover -s tests -v # 30 tests OK 기대
```

`feat/m1-core` push 전에는 교육장 Mac의 `~/Codyssey_B5-2` 로컬 커밋에만 존재한다.
