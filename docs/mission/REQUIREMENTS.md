# B5-2 요구사항 대응표

공식 원문(비공개 Notion 보관)의 요구사항을 **요약**하여 ID를 붙이고, 설계 위치와 테스트에 대응시킨다. 문구는 원문 전문 복제가 아닌 요약이다. 원문에 없는 동작은 이 표에 넣지 않고 [DESIGN.md](../design/DESIGN.md)의 설계 결정(D-xx)으로 분리한다.

- 설계 위치: `DESIGN §n` = [DESIGN.md](../design/DESIGN.md)의 절
- 테스트: [TEST_PLAN.md](../design/TEST_PLAN.md)의 테스트 ID
- 필수 요구사항 수: **36개** (R-CLI 5 + R-DAG 5 + R-IDX 4 + R-SORT 2 + R-CMD 13 + R-CON 6 + R-SUB 1). 학습 목표 G-* 5개, 보너스 B-* 3개는 별도.
- 상태: 요구사항별 구현·검증 상태는 [RESUME.md](RESUME.md)에 기록한다.

## 1. 필수 요구사항

### 1-1. CLI 공통 규칙

| ID | 요구 요약 | 설계 위치 | 테스트 |
| --- | --- | --- | --- |
| R-CLI-01 | 명령어는 대소문자를 구분하지 않는다 | DESIGN §4.1 | T-CLI-01 |
| R-CLI-02 | 문자열 인자(사용자명·메시지·키워드)는 공백을 포함할 수 있으며, 공백 포함 시 따옴표로 감싼다 | DESIGN §4.1, D-10 | T-CLI-02, T-CLI-03 |
| R-CLI-03 | 옵션 표기는 `SEARCH --author=<name>`, `LOG --sort-by=date\|author` 형식으로 통일한다 | DESIGN §4.1 | T-CLI-04 |
| R-CLI-04 | 잘못된 입력의 최소 오류 메시지를 표준화한다(예: `Invalid args`, `Unknown branch: <name>`, `Unknown commit: <hash>`) | DESIGN §4.2 | T-CLI-05 |
| R-CLI-05 | `mini-git>` 프롬프트에서 파싱 → 실행 → 출력을 반복하고 `exit`/`quit`로 종료한다 | DESIGN §4.1 | T-CLI-06 |

### 1-2. 커밋 그래프

| ID | 요구 요약 | 설계 위치 | 테스트 |
| --- | --- | --- | --- |
| R-DAG-01 | 커밋 노드 최소 필드: hash, message, author, timestamp, parents | DESIGN §2.1 | T-MOD-01 |
| R-DAG-02 | 각 커밋은 0개 이상의 부모를 가진다 | DESIGN §2.1 | T-MOD-02, T-ALG-* (다중 부모 그래프) |
| R-DAG-03 | 커밋 그래프는 DAG여야 한다 | DESIGN §2.4 | T-MOD-03 |
| R-DAG-04 | 커밋 hash로 빠르게 조회한다(해시맵 기반) | DESIGN §2.3 | T-MOD-04 |
| R-DAG-05 | 커밋 hash는 세션 내 유일하며 중복이 없도록 보장한다 | DESIGN §2.2, D-01 | T-HASH-01~04 |

### 1-3. 역색인

| ID | 요구 요약 | 설계 위치 | 테스트 |
| --- | --- | --- | --- |
| R-IDX-01 | 검색 시 전체 커밋을 순회하지 않고 후보를 가져온다 | DESIGN §3.4 | T-IDX-05 |
| R-IDX-02 | 키워드 = 메시지를 공백 기준 split 후 lower로 정규화한 토큰 | DESIGN §3.4 | T-IDX-01 |
| R-IDX-03 | `keyword -> commit_hash 목록` 인덱스 | DESIGN §3.4 | T-IDX-02 |
| R-IDX-04 | `author -> commit_hash 목록` 인덱스 | DESIGN §3.4 | T-IDX-03 |

### 1-4. 정렬 직접 구현

| ID | 요구 요약 | 설계 위치 | 테스트 |
| --- | --- | --- | --- |
| R-SORT-01 | `sorted()`, `list.sort()` 사용 금지 | DESIGN §3.5 | T-CON-01 |
| R-SORT-02 | 비교 기준을 바꿔 정렬할 수 있다(날짜·작성자 등) | DESIGN §3.5 | T-SORT-01~05 |

### 1-5. 명령어

| ID | 명령 | 요구 요약 | 설계 위치 | 테스트 |
| --- | --- | --- | --- | --- |
| R-CMD-01 | `INIT <user_name>` | 저장소 초기화, main 브랜치 생성·HEAD 설정, 현재 사용자 설정 | DESIGN §2.5, D-02, D-03 | T-REPO-01~03 |
| R-CMD-02 | `BRANCH <branch_name>` | 현재 커밋(HEAD)을 가리키는 새 브랜치 생성 | DESIGN §2.5, D-04, D-05 | T-REPO-04~06 |
| R-CMD-03 | `SWITCH <branch_name>` | HEAD를 지정 브랜치로 이동 | DESIGN §2.5, D-06 | T-REPO-07~08 |
| R-CMD-04 | `COMMIT <message>` | 현재 HEAD를 부모로 하는 새 커밋 생성, 생성 시 역색인 갱신 | DESIGN §2.5 | T-REPO-09~11 |
| R-CMD-05 | `LOG` | 최신순이 아니라 부모가 항상 자식보다 먼저 출력(위상 정렬 성격). hash/author/timestamp/message 식별 가능 | DESIGN §3.1, D-07 | T-DAG-01~05, T-E2E-02 |
| R-CMD-06 | `LOG --sort-by=date` | timestamp 기준 정렬(동률 규칙 자유) | DESIGN §3.5, D-08 | T-SORT-03, T-E2E-03 |
| R-CMD-07 | `LOG --sort-by=author` | 작성자 이름 기준 정렬(동률 규칙 자유) | DESIGN §3.5, D-08 | T-SORT-04, T-E2E-04 |
| R-CMD-08 | `PATH <c1> <c2>` | 커밋-부모 연결을 무방향 간선으로 본 최단 경로(간선 수 최소) | DESIGN §3.2 | T-PATH-01~03 |
| R-CMD-09 | `PATH` (경로 없음) | 경로가 없으면 `No path` 출력 | DESIGN §3.2, D-09 | T-PATH-04 |
| R-CMD-10 | `PATH` (동률) | 최단 경로가 여러 개면 `hash1->hash2->...` 문자열이 사전순 최소인 경로 선택 | DESIGN §3.2 | T-PATH-05~07 |
| R-CMD-11 | `ANCESTORS <hash>` | 도달 가능한 모든 조상 커밋을 빠짐없이 출력 | DESIGN §3.3, D-11 | T-ANC-01~04 |
| R-CMD-12 | `SEARCH <keyword>` | 키워드가 포함된 메시지의 커밋을 역색인 기반으로 출력 | DESIGN §3.4, D-12 | T-IDX-02, T-IDX-04, T-E2E-05 |
| R-CMD-13 | `SEARCH --author=<name>` | 특정 작성자의 커밋을 역색인 기반으로 출력 | DESIGN §3.4, D-13 | T-IDX-03, T-E2E-06 |

### 1-6. 제약·구조·제출

| ID | 요구 요약 | 설계 위치 | 테스트 |
| --- | --- | --- | --- |
| R-CON-01 | Python 3.10 이상 | DESIGN §5 | T-CON-04 |
| R-CON-02 | 그래프 전용 라이브러리 사용 금지 | DESIGN §5 | T-CON-02 |
| R-CON-03 | 정렬 관련 표준 API 전부 금지 | DESIGN §5 | T-CON-01 |
| R-CON-04 | 탐색·정렬·인덱싱 로직을 독립 함수/클래스로 분리 | DESIGN §1 | T-CON-03 (구조 확인) |
| R-CON-05 | 주요 함수·클래스에 주석 또는 docstring | DESIGN §5 | T-CON-05 |
| R-CON-06 | 파일 내용 추적·네트워크 통신 구현 안 함, 영속성은 선택(메모리 동작) | DESIGN §5 | 리뷰 확인 |
| R-SUB-01 | 엔트리 포인트 1개(`main.py`) + `README.md` 1개, `python main.py`로 실행 | DESIGN §1 | T-E2E-01 |

### 1-7. 학습 목표 (M2에서 설명 자료로 검증)

| ID | 설명 대상 | 연결 |
| --- | --- | --- |
| G-01 | 커밋 그래프가 왜 DAG인가 | R-DAG-03, DESIGN §2.4 |
| G-02 | 부모 우선 로그에 필요한 접근(위상 정렬 성격) | R-CMD-05, DESIGN §3.1 |
| G-03 | 두 커밋 간 최단 경로·모든 조상 탐색 방법 | R-CMD-08~11, DESIGN §3.2~3.3 |
| G-04 | 직접 구현 정렬의 평균/최악 시간복잡도·안정성 | R-SORT-*, DESIGN §3.5 |
| G-05 | 역색인 원리와 순회 검색보다 빠른 이유(시간복잡도) | R-IDX-*, DESIGN §3.4 |

학습 목표는 AI가 학습자의 설명을 대신 작성하지 않는다. M2에서 학습자 본인의 설명을 기록하고 정확성만 검증한다.

## 2. 보너스 과제 (필수와 분리 — M0/M1 범위 외)

| ID | 과제 요약 | 필수 설계와의 관계 |
| --- | --- | --- |
| B-01 | `diff <file1> <file2>`: 두 텍스트 파일 줄 단위 비교, 추가/삭제/공통 구분 | 독립 모듈 추가(`algorithms/diff.py` 예정). 필수 기능 영향 없음 |
| B-02 | `merge <branch_name>`: 현재 HEAD와 대상 브랜치 HEAD를 부모로 하는 2-부모 커밋 생성 | 데이터 모델은 이미 다중 부모 지원(R-DAG-02). LOG·PATH·ANCESTORS 알고리즘은 재설계 없이 동작하도록 설계 |
| B-03 | 정렬 알고리즘 2종 이상 구현·입력 크기별 실행 시간 비교 | `algorithms/sorting.py`에 알고리즘 추가 + 별도 벤치마크 스크립트 |

보너스 착수는 필수 요구사항 FEATURE_GATE 이후 Owner 별도 승인으로 결정한다.
