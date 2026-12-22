# RESUME — B5-2 Mini Git

- Updated: 2026-12-22
- Repo / Branch: https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2 · `main`
- Base / HEAD: 기준 없음(빈 저장소) → M0 최초 로컬 커밋. 실제 SHA는 `git log -1`로 확인한다(문서가 자기 SHA를 담을 수 없음).
- Remote: **push 안 함**. 원격 `main`은 아직 비어 있다.
- Notion 미션 카드: https://app.notion.com/p/3d462d4e0380816eb1cec9a4338c6e49
- 운영 표준: v1.4 (2026-12-12) https://app.notion.com/p/42962d4e03808166a75fd2f5383b0d9e

## Phase / Gate

- Phase: **M0 — 초기 구성 및 설계 (완료, 검토 대기)**
- START_GATE: **PARTIAL** — 근거는 [START.md](START.md#start_gate-partial)
- FEATURE_GATE 이후 게이트: 미진행

## 이번 단계 변경 파일

| 파일 | 내용 |
| --- | --- |
| `README.md` | 미션 개요·상태·실행·문서 길잡이 |
| `AGENTS.md` | 에이전트 진입 규칙·고정 제약·권한 |
| `.gitignore` | Python·가상환경·편집기·로컬 비밀값 제외 |
| `docs/mission/START.md` | 시작 정보·완료 조건·환경·START_GATE |
| `docs/mission/RESUME.md` | 이 문서 |
| `docs/mission/REQUIREMENTS.md` | 필수(R-*)·학습(G-*)·보너스(B-*) 대응표 |
| `docs/design/DESIGN.md` | 데이터 모델·모듈 구조·알고리즘·CLI·설계 결정 D-01~D-18 |
| `docs/design/TEST_PLAN.md` | 요구사항별 테스트 ID·고정 그래프·제약 정적 검사 |

소스 코드(`main.py`, `minigit/`, `tests/`)는 아직 없다.

## 완료 / 미검증

- 완료: Git 상태·origin·Python 확인, 공식 원문(Notion)·운영 표준 v1.4·시작 템플릿 읽기, M0 문서 작성, 최초 로컬 커밋
- 미검증:
  - 공식 플랫폼 원문 직접 대조
  - Python 3.10 실제 인터프리터 실행(로컬 3.10 없음)
  - Herdr worker 실행 환경
  - 설계 결정 D-02·D-08·D-12·D-13·D-18의 Owner 승인

## 검증 명령 / 결과 (M0)

| 명령 | 결과 |
| --- | --- |
| `git status` | 커밋 전 `No commits yet`, 작업 트리 비어 있음 |
| `git remote -v` | origin = Codyssey_B5-2 (fetch/push) |
| `python3 --version` | 3.9.6 (미달) |
| `/usr/local/bin/python3.12 --version` | 3.12.13 |
| `python3.12 -c "import pytest"` | ModuleNotFoundError → `unittest` 채택 |
| 테스트 | 미실행(소스 없음) |

## 작업 기록 (운영 표준 §5-A.4)

```txt
WORK_LEVEL: L2 (문서·설계, 코드 없음)
LEAD_AGENT: Claude Opus 5.5 (High)
REVIEW_AGENT: pending (GPT 독립 검토)
SCOPE: 위 8개 파일 신규 / 보호: B5-1 작업 영역, 공식 원문 전문(비공개)
REUSED_BASELINE: none
QA_RUN: not run — 소스 없음
CONTEXT_HANDOFF: docs/mission/RESUME.md + M0 최초 커밋
USAGE: not measured
TOKEN_WASTE_OBSERVED: none
```

## 권한 경계

- Claude: 로컬 파일 작성·로컬 커밋까지. push·PR·병합은 Owner 승인 후.
- 다른 미션 저장소(B5-1 등)·세션 변경 금지.

## 다음 담당 / 다음 작업

1. **GPT**: DESIGN.md·TEST_PLAN.md 독립 검토 — 특히 §6 Owner 결정 대기 항목과 PATH 동률 정당성(§3.2)
2. **Owner**: D-02·D-08·D-12·D-13·D-18 결정, M0 승인, 원격 push 여부 결정
3. **M1 (승인 후)**: 구현 순서 제안
   1. `algorithms/sorting.py` + 시험 → 2. `dag.py`·`ancestors.py`·`path.py` + 고정 그래프 시험
   3. `models.py`·`hashing.py`·`index.py` → 4. `repository.py` → 5. `cli.py`·`main.py` → 6. 종단·제약 시험
   - 순수 알고리즘부터 만들어 Repository·CLI 없이 먼저 검증한다.

## Pending Owner decision

[DESIGN.md §6](../design/DESIGN.md#6-owner-결정-대기-항목) 표 5건.

## 새 Mac에서 재구성

```bash
git clone https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2.git   # push 이후 가능
cd Codyssey_B5-2
python3.12 --version                        # 3.10 이상
python3.12 -m unittest discover -s tests -v # M1 이후
```

push 전에는 교육장 Mac의 `~/Codyssey_B5-2` 로컬 커밋에만 존재한다.
