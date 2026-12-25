# B5-2 Mini Git

커밋 그래프(DAG), 그래프 탐색, 역색인, 직접 구현 정렬을 사용해 CLI 기반 Mini Git을 구현하는 코디세이 미션 저장소이다.

- 미션 ID: B5-2 · 분야: AI/SW 기초 · 구분: 자료구조와 알고리즘
- 공식 제목: 파일이 언제 어떻게 바뀌었는지 기록하는 작은 프로그램 만들기
- 공식 원문: 비공개 Notion 보관(전문은 이 저장소에 복제하지 않는다). 위치는 [docs/mission/START.md](docs/mission/START.md) 참조.

## 현재 상태

| 항목 | 상태 |
| --- | --- |
| 단계 | **AI 사전평가 완료, 학습자 실습·동료평가 준비**. M1 필수 기능, M2 학습자료, M3 시연자료, 평가 보완은 모두 main 병합 완료(PR #1~#5, `a44151f`) |
| 필수 기능 | 모두 구현. 시험 90개 통과(Windows 3.14, Linux 3.13·3.14) |
| FEATURE_GATE | **PARTIAL** — 필수 36개 중 35개 PASS, Python 3.10 실제 실행만 미검증 |
| AI 사전평가 | 2차 **18/18(100%)** — [2차 기록](docs/mission/ai-review-r2.md). 1차 17/18(94%) 후 성능 분석(#17) 보완 — [1차 기록](docs/mission/ai-review-r1.md) |
| 학습·평가 | 자료 작성 완료, **학습자 본인의 실습과 실제 동료평가는 미진행** |
| 기타 미검증 | 공식 플랫폼 원문 직접 대조, 공식 평가항목 |
| 보너스 과제 | 미구현, 범위 외 (별도 승인) |
| 상세 기록 | [RESUME.md](docs/mission/RESUME.md) |

## 목적별 바로 가기

| 하려는 일 | 문서 |
| --- | --- |
| 바로 실행하기 | 아래 [실행](#실행), [명령](#명령) |
| 요구사항이 어디에 구현·시험됐는지 확인하기 | [요구사항별 구현·시험 위치](docs/mission/REQUIREMENTS.md#3-요구사항별-구현시험-위치) |
| 원리 배우기 | [학습 가이드](docs/learning-guide.md) |
| 직접 실습하기 | [실습 가이드](docs/hands-on-guide.md) |
| 동료평가 시연하기 | [시연 가이드](docs/peer-review.md) |
| 실제 실행 결과 보기 | [실행 증거 색인](docs/mission/evidence.md) |

## 실행

Python 3.10 이상이 필요하고 외부 패키지는 필요 없다.

```bash
python main.py                          # REPL 실행
python -m unittest discover -s tests    # 시험 실행
```

`python`이 3.10보다 낮거나 없으면 `python3.12`처럼 버전을 지정한다(교육장 Mac의 기본 `python3`는 3.9.6이다).

## 명령

| 명령 | 동작 |
| --- | --- |
| `INIT <user_name>` | 저장소와 `main` 브랜치를 만들고 사용자를 설정한다. 다시 실행하면 이력은 유지하고 사용자만 바꾼다 |
| `BRANCH <branch_name>` | 현재 커밋을 가리키는 브랜치를 만든다. 커밋이 있어야 한다 |
| `SWITCH <branch_name>` | HEAD를 지정한 브랜치로 옮긴다 |
| `COMMIT <message>` | 현재 HEAD를 부모로 커밋을 만들고 검색 색인을 갱신한다 |
| `LOG` | 모든 브랜치의 커밋을 부모가 자식보다 먼저 나오게 출력한다 |
| `LOG --sort-by=date\|author` | 시각 또는 작성자 이름의 오름차순으로 출력한다. 작성자순은 부모 우선을 보장하지 않는다 |
| `PATH <commit1> <commit2>` | 부모 연결을 양방향으로 보고 최단 경로를 출력한다. 여러 개면 사전순으로 가장 앞선 경로, 없으면 `No path` |
| `ANCESTORS <commit_hash>` | 모든 조상을 가까운 순서로 출력한다 |
| `SEARCH <keyword>` | 메시지에 그 단어가 있는 커밋을 찾는다. 여러 단어는 모두 포함해야 하며 단어의 일부로는 찾지 않는다 |
| `SEARCH --author=<name>` | 작성자의 전체 이름으로 찾는다(대소문자 무시) |
| `exit` / `quit` | 종료한다. EOF와 Ctrl-C로도 종료된다 |

- 명령 이름과 옵션 이름은 대소문자를 구분하지 않는다.
- `-fix`처럼 `-`로 시작하는 단어도 검색할 수 있다. `--`로 시작하는 단어는 옵션과 구별하기 위해 `SEARCH -- --force`처럼 `--`를 먼저 쓴다.
- 공백이 있는 값은 따옴표로 감싼다: `COMMIT "Add login feature"`, `SEARCH --author="Alice Kim"`
- commit hash는 7자리 전체를 입력한다.
- 잘못된 입력은 `Invalid args`, `Unknown branch: <name>`, `Unknown commit: <hash>` 같은 한 줄 오류를 출력하고 계속 입력을 받는다. 전체 목록은 [DESIGN.md §4.2](docs/design/DESIGN.md#42-오류-메시지--r-cli-04)에 있다.

실행 예(실제 출력, hash와 시각은 실행마다 다르다):

```text
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Initial commit"
[main 6788d0d] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature f611733] Add login feature
mini-git> log
commit 6788d0d (Alice, 2026-12-22 23:40:41) [main]
Initial commit
commit f611733 (Alice, 2026-12-22 23:40:43) [feature]
Add login feature
mini-git> search login
Found 1 commit:
- f611733: Add login feature
```

## 직접 구현한 알고리즘

| 기능 | 방법 | 시간복잡도 | 코드 |
| --- | --- | --- | --- |
| `LOG` | Kahn 위상 정렬 | O(V + E) | [dag.py](minigit/algorithms/dag.py) |
| `LOG --sort-by` | 안정 병합 정렬(비교 기준 교체 가능) | 정렬 단계는 평균·최악 모두 O(n log n) | [sorting.py](minigit/algorithms/sorting.py) |
| `PATH` | 무방향 BFS와 사전순 이웃 선택 | O(V + E) | [path.py](minigit/algorithms/path.py) |
| `ANCESTORS` | 부모 방향 BFS | O(V + E) | [ancestors.py](minigit/algorithms/ancestors.py) |
| `SEARCH` | 역색인(keyword, author) | 색인에서 찾은 목록 길이에 비례 | [index.py](minigit/index.py) |

V는 커밋 수, E는 부모 연결 수, n은 정렬할 커밋 수이다. 해시맵 조회는 평균 O(1)로 본다. 원리와 자세한 조건은 [학습 가이드](docs/learning-guide.md)에서 설명한다.

`sorted()`·`list.sort()` 등 표준 정렬 API와 그래프 전용 라이브러리는 사용하지 않는다.

### 커밋이 많아지면

커밋이 늘어도 `COMMIT`과 드문 단어의 `SEARCH`는 거의 느려지지 않는다. 먼저 느려지는 곳과 개선 방향은 다음과 같다. **개선 방향은 설계 분석이며 구현하지 않았다.**

| 병목 | 이유 | 개선 방향 |
| --- | --- | --- |
| `LOG`·`PATH`·`ANCESTORS` | 실행할 때마다 전체 커밋의 연결 표를 다시 만든다 | 커밋할 때 인접 목록을 함께 갱신하고 필요한 만큼만 탐색 |
| `LOG --sort-by` | 매번 전체를 O(n log n)으로 정렬한다 | 작성자별로 묶고 이름만 정렬 |
| 흔한 단어의 `SEARCH` | 긴 목록을 통째로 복사하고 비교한다 | 목록에 집합을 함께 저장 |
| 7자리 hash | 값이 유한해 커밋이 늘수록 후보가 자주 겹친다(중복 발급은 없음) | 자릿수 확대 |
| 출력 | `LOG`는 커밋마다 2줄을 쓴다 | 한 줄씩 생성, 나누어 보기 |

1천·1만·10만 커밋의 비교와 장단점은 [DESIGN.md §8](docs/design/DESIGN.md#8-규모-증가에-따른-병목과-개선-전략)에 있다.

## 문서 길잡이

| 문서 | 내용 |
| --- | --- |
| [docs/learning-guide.md](docs/learning-guide.md) | 학습 가이드 0~7강: 자료구조·알고리즘의 원리와 변화 과정 |
| [docs/hands-on-guide.md](docs/hands-on-guide.md) | 직접 실습 가이드: 입력·예상 출력·관찰할 내용 |
| [docs/peer-review.md](docs/peer-review.md) | 동료평가 시연 가이드: 시연 순서, 요구사항 연결, 코드 위치, 예상 질문 |
| [docs/mission/evidence.md](docs/mission/evidence.md) | 실제 실행 증거 색인 |
| [AGENTS.md](AGENTS.md) | 에이전트 작업 진입 규칙 |
| [docs/mission/START.md](docs/mission/START.md) | 미션 시작 정보·제약·START_GATE |
| [docs/mission/RESUME.md](docs/mission/RESUME.md) | 최근 상태·다음 작업(환경 독립 재개) |
| [docs/mission/REQUIREMENTS.md](docs/mission/REQUIREMENTS.md) | 필수/보너스 요구사항 대응표, 구현·시험 위치, 학습 목표 연결 |
| [docs/design/DESIGN.md](docs/design/DESIGN.md) | 데이터 모델·모듈 구조·알고리즘·설계 결정·성능 병목 분석 |
| [docs/design/TEST_PLAN.md](docs/design/TEST_PLAN.md) | 요구사항별 테스트 계획 |

## 구조

```text
main.py                 # 엔트리 포인트 (REPL 실행)
minigit/
  models.py             # Commit 데이터 모델
  hashing.py            # 세션 유일 hash 생성기
  repository.py         # Session·Repository: 브랜치·HEAD·커밋 저장소·명령 로직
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
