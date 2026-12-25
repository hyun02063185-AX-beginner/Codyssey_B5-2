# RESUME — B5-2 Mini Git

- Updated: 2026-12-25
- Repo / Branch: https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2 · `docs/b52-ai-review-r2`
- Base: `main@a44151f` (= `origin/main`, 2026-12-25 fetch로 확인). Owner가 M1~M3(PR #1~#3), AI 평가 사전점검(PR #4), 1차 평가 반영 R1(PR #5)을 모두 병합했다
- 브랜치 커밋: 2차 AI 평가 기록(R2) 문서 커밋(`git log a44151f..`로 확인)
- Remote: `docs/b52-ai-review-r2`는 작성 시점에 push 전이며 Owner가 push한다(`git status -sb`로 확인)
- Notion 미션 카드: https://app.notion.com/p/3d462d4e0380816eb1cec9a4338c6e49
- 운영 표준: v1.4 (2026-12-12) https://app.notion.com/p/42962d4e03808166a75fd2f5383b0d9e

## Phase / Gate

- M1.1~M1.4: **완료** — 단계마다 GPT 독립 검수 적합(30·47·71·89개 재실행, Notion 미션 카드 기록)
- M1 기능 마감: **완료** — GPT 재검수 적합(Python 3.12.16에서 90/90 재실행, D-21 보완 적합), Owner main 병합 완료
- M2 학습자료: **완료** — GPT 검토 5건 보완 후 재검토 적합(Notion 미션 카드 기록), Owner main 병합 완료
- M3 동료평가 시연자료: **완료** — GPT 독립 검토 적합(Notion 미션 카드 기록), Owner main 병합 완료
- AI 평가 사전점검: **완료** — GPT 독립 검토 적합(Notion 미션 카드 기록), Owner main 병합 완료. [기록](#1차-ai-평가-사전점검-2026-12-25-기준-main399e6b8)
- 1차 AI 평가 반영(R1): **완료** — GPT 독립 검토 적합(Notion 미션 카드 기록), Owner main 병합 완료
- AI 사전평가: **2차 18/18(100%)**, 전 항목 PASS([2차 기록](ai-review-r2.md)). 1차는 17/18(94%), FAIL #17([1차 기록](ai-review-r1.md)). 남은 기회 1회이며 3차는 진행하지 않는다
- Phase: **2차 평가 기록(R2) 작성 완료, Owner 검토 대기**. 다음은 학습자 실습·동료평가와 M4 스토리 기획(별도 지시)
- 학습 완료: **미진행** — 학습자 본인의 실습과 학습 목표 설명(G-01~G-05)은 아직 없다
- 동료평가: **미진행** — 시연자료만 준비됨. 공식 평가항목은 미확인
- START_GATE: **PASS** (2026-12-22) — [START.md](START.md#start_gate-pass-2026-12-22)
- FEATURE_GATE: **PARTIAL** — 필수 36개 중 35개 PASS, R-CON-01만 Python 3.10 실제 실행 미검증. main 병합과 별개로 이 상태를 유지한다. 근거는 아래 [FEATURE_GATE](#feature_gate-판정-근거-2026-12-22)

## 2차 AI 평가 기록 R2 (2026-12-25, 기준 `main@a44151f`)

- 범위: [ai-review-r2.md](ai-review-r2.md) 작성(18개 항목 결과, 스토리에 활용할 권고), README·START·증거 색인·이 문서의 상태 갱신. 1차 기록은 변경하지 않음
- 담당: Claude Opus 5.6 단독. 결과의 출처는 Owner가 전달하고 Notion 미션 카드에 정리된 요약이다
- 제외(미착수): 소스 수정, 권고의 추가 반영, 보너스 과제, 스토리 제작, 3차 평가
- 유지: FEATURE_GATE PARTIAL, Python 3.10 실제 실행·교육장 Mac 최종 실행·공식 플랫폼 원문 직접 대조 미검증, 학습자 실습·동료평가 미진행
- 검증(Windows, Python 3.14.6): `python -m unittest discover -s tests` **Ran 90 — OK**, 문서 링크와 코드 위치 이상 0, `git diff --check` 이상 없음

## 1차 AI 평가 반영 R1 (2026-12-25, 기준 `main@0de4df3`)

- 범위: FAIL #17 보완, PASS 권고 선별 반영, 평가 기록. 소스·시험 변경 없음
- 담당: Claude Opus 5.6 단독. 이 보완의 독립 검토는 아직 없다
- 제외(미착수): 2차 AI 평가, 성능 개선 구현, 보너스 과제, 미션 스토리
- 항목별 결과, 보완 위치, PASS 권고 판단: [ai-review-r1.md](ai-review-r1.md)
- 평가 기록: Owner가 제공한 18개 항목의 판정·잘한 점·권고를 모두 옮겼다. PASS 17개 권고는 R1에서 보완 3, 기존 자료에 있음 9, 일부만 있음 5(#2·8·11·13·18, 미반영)이다. #17은 보완 완료·재평가 대기

| 파일 | 내용 |
| --- | --- |
| [DESIGN.md §8](../design/DESIGN.md#8-규모-증가에-따른-병목과-개선-전략) | 병목 5종의 현재 구현·예상 병목·개선 방안(미구현)·장단점, 1천·1만·10만 커밋 비교 |
| README, 학습 가이드 7.6, 시연 가이드 Q17~Q21 | 요약, 쉬운 설명, 예상 질문 |
| 학습 가이드 1.3·5.5, 시연 가이드 Q16 | HEAD·반복 INIT·루트 조상 설명 보완 |
| [r1-windows-performance.txt](../evidence/r1-windows-performance.txt) | 측정 조건·결과·스크립트 |

| 검증 (Windows, Python 3.14.6) | 결과 |
| --- | --- |
| `python -m unittest discover -s tests` | **Ran 90 — OK** |
| 시연 STEP 8의 명령 2개 | 5/5, 8/8 PASS |
| 문서의 CLI 예시를 실제 `python main.py`로 재생 | 시연 35개, 실습 49개, README 7개 명령에서 불일치 0. 예시는 `0de4df3`과 동일 |
| 문서 링크와 코드 위치, `>>>` 예시 26개 | 이상 0 |
| 개선 방안 시제품(저장소 밖)과 현재 구현의 결과 비교 | 무작위 그래프 3,000개에서 불일치 0 |
| `git diff --check` | 이상 없음 |

## 1차 AI 평가 사전점검 (2026-12-25, 기준 `main@399e6b8`)

- 범위: 필수 요구사항 36개와 학습 목표 5개의 근거 대조, 문서 정비, 회귀 확인. 소스·시험 변경 없음
- 담당: Claude Opus 5.6 단독. 이 점검의 독립 검토는 아직 없다
- 제외(미착수): 실제 AI 평가, 미션 스토리, 보너스 과제

**판정 READY의 뜻**: 제출물(`main.py`, README)과 근거 문서에서 제출을 막는 결함을 찾지 못했다. 공식 평가항목을 확인하지 못했으므로 평가 결과는 예상하지 않는다. FEATURE_GATE는 PARTIAL 그대로이다.

- 제출 전 조건: 이 브랜치의 push와 main 병합
- 남은 미검증: Python 3.10 실제 실행(R-CON-01), 공식 플랫폼 원문 직접 대조, 공식 평가항목, 교육장 Mac 실행

| 대조 | 결과 |
| --- | --- |
| 필수 36개 | 근거 확인 35, 실제 3.10 실행 미검증 1(R-CON-01). R-CON-06은 자동 시험 없이 소스 검토로 확인 |
| 학습 목표 5개 | 학습 가이드 2~6강, 시연 STEP 2~6, 예상 질문 Q1~Q8에 모두 연결. 학습자 본인의 설명은 미작성 |
| 찾기 어려웠던 근거 | 요구사항에서 코드와 시험 메서드로 바로 가는 표가 없었음 → [REQUIREMENTS.md §3](REQUIREMENTS.md#3-요구사항별-구현시험-위치) 추가 |

| 문서 수정 | 내용 |
| --- | --- |
| README·START·RESUME | M3 병합 전 문구 정정, 목적별 바로 가기, 알고리즘 표에 코드 링크와 기호 설명 추가 |
| peer-review STEP 9 | 이전 회차 hash가 반드시 오류를 낸다는 단정 표현 수정 |
| REQUIREMENTS | 36개 구현·시험 위치 표, 학습 목표와 자료 연결 추가 |
| DESIGN §3.4·§3.5 | 부분 문자열 검색 설명을 토큰 단위 색인 범위로 한정(M0 GPT 권고 미반영분), `merge_sort` 기본값을 실제 코드와 일치 |

| 검증 (Windows, Python 3.14.6) | 결과 |
| --- | --- |
| `python -m unittest discover -s tests` | 수정 전·후 각각 **Ran 90 — OK** |
| 문서의 CLI 예시를 실제 `python main.py`로 재생 | 시연 35개, 실습 49개, README 7개 명령에서 불일치 0 |
| 참고 시나리오와 오류 입력 | 정상 동작, 종료 코드 0 |
| 시연 STEP 8의 명령 2개 | 5/5, 8/8 PASS |
| 문서 링크와 코드 위치, `>>>` 예시 26개 | 이상 0 |

기능 보완이 꼭 필요한 항목은 찾지 못했다. 평가에서 질문받을 수 있는 설계 선택은 단어 전체가 같아야 하는 검색(D-12), 부모 우선을 보장하지 않는 `--sort-by=author`(D-08), CLI로 재현되지 않는 `No path`(D-09)이다.

## M3 동료평가 시연자료 (2026-12-23, 기준 `main@1455f97`)

- 범위: [docs/peer-review.md](../peer-review.md) 작성, README·START·증거 색인·이 문서 갱신. 소스·시험 변경 없음
- 제외(미착수): 미션 스토리, 보너스 과제
- 담당: Claude Opus 5.6(실제 세션 모델, 지정은 Opus 5.5 High). Codex worker 미사용. 이 자료의 독립 검토는 아직 없다
- 구성: STEP 0~9(시연 명령 → 예상 결과 → 관찰 내용 → 핵심 원리), 필수 요구사항 36개 연결표, 코드 위치, 예상 질문 15개, 3회 반복 방법과 기록표
- 다중 부모·동률 최단 경로·`No path`는 CLI와 구분해 내부 테스트로 시연
- **공식 평가항목 미확인**: Owner 제공 원문에 별도 평가항목이 없어 필수 요구사항과 학습 목표를 기준으로 작성

| 검증 (Windows, Python 3.14.6) | 결과 |
| --- | --- |
| `python -m unittest discover -s tests` | 작성 전·후 각각 **Ran 90 — OK** |
| CLI 시연 절차 3회 반복(매회 종료·재실행) | 명령 105개, 불일치 0. [실행 기록](../evidence/m3-windows-peer-review-cli.txt) |
| STEP 8 내부 테스트 명령 2개 | 5/5, 8/8 PASS |
| 코드 위치 20개, 요구사항 ID 36개, 문서 링크 | 모두 일치 |

## M2 학습자료 (2026-12-23, 기준 `main@bddc64b`)

- 범위: 학습 가이드, 직접 실습 가이드, 실행 증거, README·RESUME·START 상태 최신화. 소스·시험 변경 없음
- 제외(미착수): 동료평가 자료, 미션 스토리, 보너스 과제
- 담당: Claude Opus 5.6(실제 세션 모델, 지정은 Opus 5.5 High). Codex worker 미사용. 독립 검토는 GPT가 `f597766` 기준으로 수행(아래)
- 참고: B5-1 학습 자료의 구성을 읽기만 했다(변경 없음)

| 파일 | 내용 |
| --- | --- |
| [docs/learning-guide.md](../learning-guide.md) | 0~7강. 이론·설계·실제 Git 구분, 단계별 그림, 실제 소스, 복잡도, 확인 질문 |
| [docs/hands-on-guide.md](../hands-on-guide.md) | Windows·교육장 Mac 실행, 단계별 실습, 재시작 초기화, 내부 시험 안내, 학습자 기록표 |
| [docs/mission/evidence.md](evidence.md), [docs/evidence/m2-windows-learning-cli.txt](../evidence/m2-windows-learning-cli.txt) | 증거 색인, 실습 시나리오 실제 출력 전체 |

| 검증 (Windows, Python 3.14.6) | 결과 |
| --- | --- |
| `python -m unittest discover -s tests` | 문서 작성 전·후 각각 **Ran 90 — OK** |
| 실습 가이드 전체를 실제 CLI로 재생 | 세션 2개, 명령 49개, 불일치 0 |
| `>>>` 예시 26개, 소스 인용 16개, 문서 내부 링크 | 모두 일치, 깨진 링크 0 |

### M2 문서 보완 (2026-12-23, 기준 `f597766`)

GPT 독립 검토(Notion 미션 카드 기록): Python 3.12.16에서 90/90, 실습 명령 49개 불일치 0, 예시 26개 통과로 적합. 이론 설명 5건의 보완 권고를 두 가이드에 반영했다. 0~7강 구성, 기존 그림, 실습 순서와 입력은 그대로이며 소스·시험은 변경하지 않았다.

| 검토 사항 | 보완 내용 | 위치 |
| --- | --- | --- |
| Kahn 진입 차수와 간선 방향 | 저장 방향(자식 → 부모)과 처리 방향(부모 → 자식)을 그림으로 구분. `indegree` = 뒤집은 그래프의 진입 차수 = 부모 수 | 학습 3.2 |
| hash 유일성 범위 | 한 세션 안에서만 보장. 재실행 사이에는 보통 다르지만 보장하지 않음 | 학습 2.4·7.5, 실습 1.5·8 |
| 실제 Git hash 형식 | SHA-1 40자리와 SHA-256 64자리 구분 | 학습 2.4·7.5 |
| 복잡도의 조건 | 해시맵 평균 가정, 고정 길이 hash, 이름·검색어 길이, 낮은 hash 점유율, 출력 제외 명시 | 학습 0.4, 1.6, 2.5, 3.5, 4.5, 5.7, 6.4, 7.4 |
| 고정 폭과 사전순 | "같을 때만 옳다"는 **틀린 설명을 정정**. 고정 폭은 충분조건이며 필요조건이 아님 | 학습 5.3, 실습 10 |

보완 후 재검증(Windows, Python 3.14.6): 시험 **Ran 90 — OK**, 실습 명령 49개 불일치 0, `>>>` 예시 26개와 소스 인용 17개 일치, 깨진 링크 0, 두 가이드의 제목 구성과 실습 입력이 `f597766`과 같음. 새로 적은 사실은 Git 2.54.0에서 두 형식의 hash 길이(40·64자리)를, 무작위 경로 30만 쌍에서 고정 폭·가변 폭 16진수의 순서 일치를 확인했다. 이후 GPT 재검토에서 5건 모두 보완 적합으로 확인됐다(Notion 미션 카드 기록).

## 기능 마감 보완 (2026-12-22, 기준 `e83dce7`)

- 원인: GPT 검토에서 D-21의 "하이픈으로 시작하는 키워드는 검색 불가"가 원문에 없는 제한으로 지적됨
- 변경: `SEARCH -fix`는 키워드 검색. `--`로 시작하면 옵션으로만 해석(오타는 `Invalid args`). `SEARCH -- <keyword>`는 항상 키워드 검색. `-author=x`는 계속 `Invalid args`
- 파일: `minigit/cli.py`, `tests/test_{cli,e2e}.py`(Codex), `DESIGN.md`·`TEST_PLAN.md`·`README.md`·`START.md`·이 문서(Claude)

| 검증 | 결과 |
| --- | --- |
| 전체 시험(Windows 3.14.6, WSL 3.14.4·3.13.13) | 각각 **Ran 90 — OK**. 기존 89개 이름이 모두 남아 있음을 `e83dce7`과 대조 |
| `python -O`, `PYTHONHASHSEED=0` | OK |
| 기존 시험 변경 | 단언 2건(`SEARCH "-term"`, `SEARCH -`)만 Invalid args 목록에서 제외. 규칙 변경에 따른 것 |
| 하이픈 단어 12종 × 입력 형식 대조(Lead 작성) | 62건 불일치 0 |
| 무작위 명령 출력 재대조 | 4,997줄 불일치 0 |
| 변이 시험 | M1.4 변이 29개 + 새 규칙 변이 9개 = 38개 모두 검출. 처음에는 새 규칙 변이 2개(`-authors`, 인자 3개)를 놓쳐 Lead가 시험 입력 2건을 추가한 뒤 재확인 |

독립 검토: Claude Opus 5.6(구현 비담당)이 변경 전체를 읽음. 구현 수정은 없었고 시험 빈틈 2건만 보완함.

## M1.4 착수 기록 (2026-12-22, Windows)

- 범위: `main.py`, `minigit/cli.py`, `minigit/errors.py`(문구 추가만), `tests/{test_cli,test_e2e}.py`, README. 보너스·학습·시연·스토리 자료 제외
- 시험: T-CLI-01~07, T-E2E-01~07 + 기존 71개 회귀
- 착수 전 회귀: Ran 71, OK (Python 3.14.6)
- 설계: D-19·D-20은 M1.4 작업 지시로 반영 확정. CLI 세부 규칙 D-21·D-22 추가
- 모델: Claude 지정 Opus 5.5 High, **실제 세션 Opus 5.6** / Codex GPT-6.2 Sol High(지정과 같음)
- Codex 한도: 5시간 32% 사용, 주간 67% 사용 → 착수 가능

## M1.4 결과 (2026-12-22, Lead 독립 검증)

| 파일 | 내용 | 담당 |
| --- | --- | --- |
| `main.py` | 버전 검사(3.10 미만은 종료 코드 1), 입출력 문자 오류 처리, REPL 실행 | Codex |
| `minigit/cli.py` | 명령 해석·실행·출력 형식·REPL | Codex |
| `minigit/errors.py` | `HASH_SPACE_EXHAUSTED`, `unknown_command` 추가 | Codex |
| `tests/test_{cli,e2e}.py` | 신규 시험 18개 | Codex |
| `README.md`, `DESIGN.md`(D-21·D-22), `START.md` | 실행 방법·기능 설명, CLI 규칙, 단계 | Claude (Lead) |

| 검증 | 결과 |
| --- | --- |
| Windows Python 3.14.6 `python -m unittest discover -s tests -v` | **Ran 89 — OK** (기존 71 + 신규 18) |
| WSL Ubuntu Python 3.14.4·3.13.13 전체 시험 | 각각 Ran 89 — OK |
| `PYTHONHASHSEED=0/1/random`, `python -O` | 4회 모두 OK |
| T-CLI-01~07, T-E2E-01~07, T-CON-01~05 | PASS |
| `No path` 주입 시험(T-CLI-07) | PASS — 비연결 그래프에서 출력이 정확히 `No path` |
| 무작위 명령 출력 대조(기대 출력은 Lead가 별도 작성) | 9,454줄 불일치 0. 잡음 입력 12,000줄에서 REPL 중단 0. LOG·PATH 순서 자체는 M1.3 참조 모델로 검증 |
| 변이 시험 30개(저장소 밖 복사본) | 30개 모두 검출 |

실제 프로그램 실행(Windows Terminal 계열 pane, PowerShell 7, `python main.py` 직접 입력):

- 공식 참고 시나리오(init → commit → branch → switch → commit → switch → commit → log → path → search → log --sort-by=author)의 모든 명령이 참고 예시와 같은 순서·구조로 출력됨. 차이: hash 7자리, 검색 결과의 빈 줄 없음(형식은 원문이 자유로 둠)
- 이어서 ancestors, `--author`, `--sort-by=date`, 한글·이모지 메시지, 잘못된 입력 2종 뒤 계속 동작 확인
- Ctrl-C로 종료 → 종료 코드 0

독립 검토: Claude Opus 5.6(구현 비담당)이 소스·시험 전체를 읽고 DESIGN §4와 일치함을 확인했다. 수정이 필요한 지적은 없었다. 알고리즘·모델·색인·Repository와 기존 시험은 변경하지 않았다.

## FEATURE_GATE 판정 근거 (2026-12-22)

- 충족: 필수 36개 중 35개 PASS(아래 대응표), 필수 명령 전부 실제 실행 확인, 자동 시험 90개 통과, 구현 비담당 독립 검토와 GPT 검토 완료(지적된 D-21은 보완), 미검증 항목 분리
- 미충족: R-CON-01의 **Python 3.10 실제 실행**. 정적 호환 검사(T-CON-04)와 3.13·3.14 실제 실행(90개), GPT의 3.12.16 실행(보완 전 89개)은 통과했으나 3.10 실행으로 대체하지 않는다
- PASS 전환 조건: Python 3.10에서 `python -m unittest discover -s tests` 90개 통과(T-CON-06). 또는 Owner가 미검증 상태를 수용하여 결정
- 기능 완료 판정일 뿐이다. 학습 완료·제출·동료평가·공개는 별도이다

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

## 필수 요구사항 36개 최종 대응표 (M1.4)

2026-12-22 기능 마감 보완 후 갱신. 집계: **PASS 35 / 실제 3.10 실행 미검증 1 = 36**. 요구 내용은 [REQUIREMENTS.md](REQUIREMENTS.md), 시험 내용은 [TEST_PLAN.md](../design/TEST_PLAN.md) 참조.

이전 단계 집계(통합 전 상태 포함): M1.1 = 4·10·부분 1·정적 1·미진행 20, M1.2 = 4·17·1·1·13, M1.3 = 4·24·정적 1·미진행 7.

| ID | 요구 | 상태 | 근거 |
| --- | --- | --- | --- |
| R-CLI-01 | 명령 대소문자 무시 | PASS | T-CLI-01 |
| R-CLI-02 | 따옴표 문자열 인자 | PASS | T-CLI-02·03 |
| R-CLI-03 | 옵션 표기 | PASS | T-CLI-04(하이픈 키워드와의 구별 포함) |
| R-CLI-04 | 표준 오류 메시지 | PASS | T-CLI-05 |
| R-CLI-05 | REPL 반복·exit/quit | PASS | T-CLI-06, T-E2E-01, 실제 실행 |
| R-DAG-01 | 커밋 필드 5개 | PASS | T-MOD-01, T-REPO-09 |
| R-DAG-02 | 0개 이상 부모 | PASS | T-MOD-02, 다중 부모 그래프 주입 시험 |
| R-DAG-03 | DAG 유지 | PASS | T-MOD-03, T-DAG-06 |
| R-DAG-04 | hash로 빠른 조회 | PASS | T-MOD-04 |
| R-DAG-05 | hash 세션 내 유일 | PASS | T-HASH-01~05, T-REPO-11 |
| R-IDX-01 | 전체 순회 없는 검색 | PASS | T-IDX-05 |
| R-IDX-02 | split·lower 토큰 | PASS | T-IDX-01 |
| R-IDX-03 | keyword 색인 | PASS | T-IDX-02, T-REPO-10 |
| R-IDX-04 | author 색인 | PASS | T-IDX-03, T-REPO-10 |
| R-SORT-01 | `sorted()`·`list.sort()` 금지 | PASS | T-CON-01 |
| R-SORT-02 | 비교 기준 교체 정렬 | PASS | T-SORT-01~05 |
| R-CMD-01 | INIT | PASS | T-REPO-01~03, T-E2E-02 |
| R-CMD-02 | BRANCH | PASS | T-REPO-04~06, T-E2E-02 |
| R-CMD-03 | SWITCH | PASS | T-REPO-07·08, T-E2E-02 |
| R-CMD-04 | COMMIT·색인 갱신 | PASS | T-REPO-09~11, T-E2E-02 |
| R-CMD-05 | LOG 부모 우선·4개 정보 | PASS | T-DAG-01~05, T-E2E-02 |
| R-CMD-06 | LOG --sort-by=date | PASS | T-SORT-03, T-E2E-03 |
| R-CMD-07 | LOG --sort-by=author | PASS | T-SORT-04, T-E2E-04 |
| R-CMD-08 | PATH 무방향 최단 경로 | PASS | T-PATH-01~03, T-E2E-07 |
| R-CMD-09 | `No path` | PASS | T-PATH-04, T-CLI-07(주입 시험. 필수 명령만으로는 재현되지 않음) |
| R-CMD-10 | PATH 사전순 동률 | PASS | T-PATH-05~07, Repository 주입 시험 |
| R-CMD-11 | ANCESTORS 전체 조상 | PASS | T-ANC-01~05, T-E2E-07 |
| R-CMD-12 | SEARCH keyword | PASS | T-IDX-02·04, T-E2E-05, 하이픈 키워드는 T-CLI-04 |
| R-CMD-13 | SEARCH --author | PASS | T-IDX-03, T-E2E-06 |
| R-CON-01 | Python 3.10 이상 | **실제 3.10 실행 미검증** | T-CON-04 정적 PASS, 3.13·3.14 실행 PASS, T-CON-06 미검증 |
| R-CON-02 | 그래프 라이브러리 금지 | PASS | T-CON-02 |
| R-CON-03 | 정렬 표준 API 전부 금지 | PASS | T-CON-01, 소스 검토 |
| R-CON-04 | 알고리즘 분리 | PASS | T-CON-03, 소스 검토 |
| R-CON-05 | docstring | PASS | T-CON-05 |
| R-CON-06 | 파일 추적·네트워크 없음 | PASS | 소스 검토: 파일·네트워크 API 사용 없음, 표준 라이브러리 import 7종만 사용 |
| R-SUB-01 | `main.py` + README | PASS | T-E2E-01, README 갱신 |

## 미검증 항목

- T-CON-06 Python 3.10 실제 실행: 교육장 Mac·Windows·WSL 어디에도 3.10이 설치되어 있지 않음(기능 마감 시 Windows·WSL 재확인). 임시 폴더에 받은 공식 3.10.11 패키지로 실행하려 했으나 세션 권한 단계에서 거부되어 실행하지 않음
- 공식 플랫폼 원문 직접 대조(Owner 제공 전문 기준으로만 확인)
- 정적 검사 한계: `getattr` 문자열 접근은 자동 검출하지 못해 소스 검토로 보완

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

## M1.4 작업 기록 (운영 표준 §5-A.4)

```txt
WORK_LEVEL: L2
LEAD_AGENT: Claude Opus 5.6 (지정 Opus 5.5 High와 다름 — 세션 실제 모델)
REVIEW_AGENT: Claude Opus 5.6 (구현 비담당 독립 검토)
IMPL_AGENT: Codex GPT-6.2 Sol High (b52-m13 재사용, --no-daemon)
SCOPE: main.py, minigit/cli.py, tests 2개 신규, errors.py 추가, 문서 4개 / 보호: 알고리즘·모델·색인·Repository·기존 시험
REUSED_BASELINE: 82e87d7 (M1.3, 71 tests)
QA_RUN: python -m unittest discover -s tests -v → Ran 89, OK (Windows 3.14, Linux 3.13·3.14) + 출력 대조, 변이 30개, 실제 실행
CONTEXT_HANDOFF: docs/mission/RESUME.md + feat/m1-core
USAGE: Codex 5시간 32% → 51% 사용, 주간 67% → 70% 사용(세션 기록값). 기능 마감 보완 후 5시간 잔량 42%(TUI 표시). Claude 미측정
TOKEN_WASTE_OBSERVED: none
```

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

1. **Owner**: R2 기록 검토, `docs/b52-ai-review-r2` push와 main 병합
2. **학습자**: [직접 실습 가이드](../hands-on-guide.md) 실습 후 11절 기록표와 [학습 목표 점검표](../learning-guide.md#학습-목표-점검) 작성. 이후 [시연 가이드](../peer-review.md)로 연습하고 실제 동료평가 결과를 기록
3. 공식 평가항목 확인, 교육장 Mac에서 시험 90개·실습·시연 확인, Python 3.10 실제 실행(T-CON-06)
4. 스토리·개념지도, 보너스는 각각 별도 지시 후 착수. 스토리 기획 때 [평가 권고 정리](ai-review-r2.md#미션-스토리에-활용할-권고)를 참고

## Pending Owner decision

- R2 기록 승인과 push·병합
- M4 스토리 기획 착수 시점
- Python 3.10 실행 방법(3.10이 있는 PC에서 실행 또는 실행 허용), 또는 미검증 상태 수용
- Claude 모델: 지정 Opus 5.5 High와 실제 Opus 5.6의 차이
- M1에서 쓴 worker pane `b52-m13` 유지 또는 종료

## 새 PC에서 재구성

```bash
git clone https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2.git
cd Codyssey_B5-2
python3.12 --version                        # 3.10 이상
python3.12 -m unittest discover -s tests -v # 기능 마감 기준 90 tests OK (Windows는 python)
```

기본 브랜치 `main`에 필수 기능 전체와 M2 학습자료, M3 시연자료가 있다. 1차 AI 평가 반영(R1) 문서도 있다. 2차 평가 기록(R2)은 `docs/b52-ai-review-r2`를 push·병합한 뒤 원격에서 받을 수 있다.
