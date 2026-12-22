# B5-2 Mini Git

커밋 그래프(DAG), 그래프 탐색, 역색인, 직접 구현 정렬을 사용해 CLI 기반 Mini Git을 구현하는 코디세이 미션 저장소이다.

- 미션 ID: B5-2 · 분야: AI/SW 기초 · 구분: 자료구조와 알고리즘
- 공식 제목: 파일이 언제 어떻게 바뀌었는지 기록하는 작은 프로그램 만들기
- 공식 원문: 비공개 Notion 보관(전문은 이 저장소에 복제하지 않는다). 위치는 [docs/mission/START.md](docs/mission/START.md) 참조.

## 현재 상태

| 항목 | 상태 |
| --- | --- |
| 단계 | **M1.3 — Repository 구현·모듈 통합** (`feat/m1-core`) |
| 기능 구현 | M1.1 알고리즘, M1.2 모델·Hash·역색인 완료. M1.3 Repository 진행, CLI·`main.py`는 M1.4 |
| 보너스 과제 | 범위 외 (필수 기능 완료 후 별도 승인) |
| START_GATE | PASS (2026-12-22) — 근거는 [START.md](docs/mission/START.md) |

## 목표 기능 (필수)

| 영역 | 명령 |
| --- | --- |
| 저장소·브랜치 | `INIT <user_name>`, `BRANCH <branch_name>`, `SWITCH <branch_name>`, `COMMIT <message>` |
| 로그·탐색 | `LOG`, `PATH <commit1> <commit2>`, `ANCESTORS <commit_hash>` |
| 검색·정렬 | `SEARCH <keyword>`, `SEARCH --author=<name>`, `LOG --sort-by=date\|author` |
| REPL | `mini-git>` 프롬프트, `exit` / `quit` 종료 |

## 실행 (M1 이후)

Python 3.10 이상이 필요하다. 교육장 Mac의 기본 `python3`는 3.9.6이므로 3.12를 명시해 실행한다.

```bash
python3.12 main.py                       # REPL 실행
python3.12 -m unittest discover -s tests # 테스트 실행
```

외부 패키지는 사용하지 않는다(표준 라이브러리만 사용, 그래프 전용 라이브러리·표준 정렬 API 금지).

## 문서 길잡이

| 문서 | 내용 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 에이전트 작업 진입 규칙 |
| [docs/mission/START.md](docs/mission/START.md) | 미션 시작 정보·제약·START_GATE |
| [docs/mission/RESUME.md](docs/mission/RESUME.md) | 최근 상태·다음 작업(환경 독립 재개) |
| [docs/mission/REQUIREMENTS.md](docs/mission/REQUIREMENTS.md) | 필수/보너스 요구사항 대응표 |
| [docs/design/DESIGN.md](docs/design/DESIGN.md) | 데이터 모델·모듈 구조·알고리즘·설계 결정 |
| [docs/design/TEST_PLAN.md](docs/design/TEST_PLAN.md) | 요구사항별 테스트 계획 |

## 계획된 구조 (M1 구현 대상)

```text
main.py                 # 엔트리 포인트 (REPL 실행)
minigit/
  models.py             # Commit 데이터 모델
  hashing.py            # 세션 유일 hash 생성기
  repository.py         # Repository: 브랜치·HEAD·커밋 저장소·명령 로직
  index.py              # 역색인 (keyword / author)
  errors.py             # 표준 오류 메시지
  cli.py                # 입력 파싱·명령 분배·출력 형식
  algorithms/
    dag.py              # 부모 우선 순서 (Kahn 위상 정렬)
    path.py             # 무방향 BFS 최단 경로 + 사전순 동률 처리
    ancestors.py        # 조상 탐색
    sorting.py          # 직접 구현 병합 정렬 (key 교체 가능)
tests/
```

## 범위 밖

파일 내용 추적, 네트워크 통신, 데이터 영속성(파일 저장)은 구현하지 않는다. 모든 상태는 REPL 세션 메모리에만 존재한다.
