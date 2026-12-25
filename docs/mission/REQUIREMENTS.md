# B5-2 요구사항 대응표

공식 원문(비공개 Notion 보관)의 요구사항을 **요약**하여 ID를 붙이고, 설계 위치와 테스트에 대응시킨다. 문구는 원문 전문 복제가 아닌 요약이다. 원문에 없는 동작은 이 표에 넣지 않고 [DESIGN.md](../design/DESIGN.md)의 설계 결정(D-xx)으로 분리한다.

- 설계 위치: `DESIGN §n` = [DESIGN.md](../design/DESIGN.md)의 절
- 테스트: [TEST_PLAN.md](../design/TEST_PLAN.md)의 테스트 ID
- 필수 요구사항 수: **36개** (R-CLI 5 + R-DAG 5 + R-IDX 4 + R-SORT 2 + R-CMD 13 + R-CON 6 + R-SUB 1). 학습 목표 G-* 5개, 보너스 B-* 3개는 별도.
- 상태: 요구사항별 구현·검증 상태는 [RESUME.md](RESUME.md#필수-요구사항-36개-최종-대응표-m14)에 기록한다.
- 구현과 시험 코드의 위치: [§3](#3-요구사항별-구현시험-위치)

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

| ID | 설명 대상 | 연결 | 학습자료 | 시연자료 |
| --- | --- | --- | --- | --- |
| G-01 | 커밋 그래프가 왜 DAG인가 | R-DAG-03, DESIGN §2.4 | [2강](../learning-guide.md#2강-dag와-hash) | [STEP 2](../peer-review.md#step-2-브랜치-분기), Q1 |
| G-02 | 부모 우선 로그에 필요한 접근(위상 정렬 성격) | R-CMD-05, DESIGN §3.1 | [3강](../learning-guide.md#3강-위상-정렬) | [STEP 3](../peer-review.md#step-3-부모가-먼저-나오는-로그), Q2·Q3 |
| G-03 | 두 커밋 간 최단 경로·모든 조상 탐색 방법 | R-CMD-08~11, DESIGN §3.2~3.3 | [5강](../learning-guide.md#5강-너비-우선-탐색) | [STEP 5](../peer-review.md#step-5-경로와-조상), Q4·Q5 |
| G-04 | 직접 구현 정렬의 평균/최악 시간복잡도·안정성 | R-SORT-*, DESIGN §3.5 | [4강](../learning-guide.md#4강-병합-정렬) | [STEP 4](../peer-review.md#step-4-날짜순과-작성자순-정렬), Q6·Q7 |
| G-05 | 역색인 원리와 순회 검색보다 빠른 이유(시간복잡도) | R-IDX-*, DESIGN §3.4 | [6강](../learning-guide.md#6강-역색인) | [STEP 6](../peer-review.md#step-6-역색인-검색), Q8 |

자료의 위치만 연결한 표이다. 학습자 본인의 설명은 [학습 목표 점검표](../learning-guide.md#학습-목표-점검)에 기록하며 아직 작성되지 않았다.

학습 목표는 AI가 학습자의 설명을 대신 작성하지 않는다. M2에서 학습자 본인의 설명을 기록하고 정확성만 검증한다.

## 2. 보너스 과제 (필수와 분리 — M0/M1 범위 외)

| ID | 과제 요약 | 필수 설계와의 관계 |
| --- | --- | --- |
| B-01 | `diff <file1> <file2>`: 두 텍스트 파일 줄 단위 비교, 추가/삭제/공통 구분 | 독립 모듈 추가(`algorithms/diff.py` 예정). 필수 기능 영향 없음 |
| B-02 | `merge <branch_name>`: 현재 HEAD와 대상 브랜치 HEAD를 부모로 하는 2-부모 커밋 생성 | 데이터 모델은 이미 다중 부모 지원(R-DAG-02). LOG·PATH·ANCESTORS 알고리즘은 재설계 없이 동작하도록 설계 |
| B-03 | 정렬 알고리즘 2종 이상 구현·입력 크기별 실행 시간 비교 | `algorithms/sorting.py`에 알고리즘 추가 + 별도 벤치마크 스크립트 |

보너스 착수는 필수 요구사항 FEATURE_GATE 이후 Owner 별도 승인으로 결정한다.

## 3. 요구사항별 구현·시험 위치

필수 36개를 코드에서 바로 확인하기 위한 표이다. 대표 위치만 적었으며, 시험 전체는 [TEST_PLAN.md](../design/TEST_PLAN.md), 판정 상태는 [RESUME.md](RESUME.md#필수-요구사항-36개-최종-대응표-m14), 실제 실행 결과는 [실행 증거 색인](evidence.md)에 있다.

| ID | 구현 | 시험 |
| --- | --- | --- |
| R-CLI-01 | [`_parse`](../../minigit/cli.py#L44) | [`test_command_case_insensitive`](../../tests/test_cli.py#L34) |
| R-CLI-02 | [`_parse`](../../minigit/cli.py#L44) | [`test_quoted_arguments`](../../tests/test_cli.py#L48), [`test_d10_invalid_arguments_and_quotes`](../../tests/test_cli.py#L63) |
| R-CLI-03 | [`_option_value`](../../minigit/cli.py#L21), [`_parse_search`](../../minigit/cli.py#L29) | [`test_options`](../../tests/test_cli.py#L77) |
| R-CLI-04 | [`MiniGitError`](../../minigit/errors.py#L10), [`run_repl`](../../minigit/cli.py#L132) | [`test_standard_errors_and_continuation`](../../tests/test_cli.py#L174) |
| R-CLI-05 | [`run_repl`](../../minigit/cli.py#L132) | [`test_d17_prompts_blank_lines_and_exit`](../../tests/test_cli.py#L220), [`test_interactive_mission`](../../tests/test_e2e.py#L139) |
| R-DAG-01 | [`Commit`](../../minigit/models.py#L8) | [`test_fields_and_frozen`](../../tests/test_models.py#L11) |
| R-DAG-02 | [`Commit`](../../minigit/models.py#L8) | [`test_parent_counts_and_order`](../../tests/test_models.py#L26) |
| R-DAG-03 | [`add_commit`](../../minigit/repository.py#L140), [`topological_order`](../../minigit/algorithms/dag.py#L7) | [`test_invalid_parents_and_duplicate_hash`](../../tests/test_repository.py#L269), [`test_invalid_graphs`](../../tests/test_dag.py#L66) |
| R-DAG-04 | [`get_commit`](../../minigit/repository.py#L160) | [`test_commit_lookup`](../../tests/test_repository.py#L256) |
| R-DAG-05 | [`issue`](../../minigit/hashing.py#L36) | [`test_unique_fixed_width_hashes`](../../tests/test_hashing.py#L14), [`test_d01_collision_probing`](../../tests/test_hashing.py#L39), [`test_hash_uniqueness_with_fixed_clock`](../../tests/test_repository.py#L250) |
| R-IDX-01 | [`InvertedIndex`](../../minigit/index.py#L24), [`search_keyword`](../../minigit/repository.py#L198) | [`test_index_search_without_commit_iteration`](../../tests/test_repository.py#L287) |
| R-IDX-02 | [`tokenize`](../../minigit/index.py#L4) | [`test_tokenize`](../../tests/test_index.py#L9) |
| R-IDX-03 | [`InvertedIndex`](../../minigit/index.py#L24), [`add_commit`](../../minigit/repository.py#L140) | [`test_keyword_posting_order_and_case`](../../tests/test_index.py#L23) |
| R-IDX-04 | [`normalize_author`](../../minigit/index.py#L19), [`add_commit`](../../minigit/repository.py#L140) | [`test_d13_author_exact_match`](../../tests/test_index.py#L52) |
| R-SORT-01 | [`merge_sort`](../../minigit/algorithms/sorting.py#L9) | [`test_no_sorting_api`](../../tests/test_constraints.py#L64) |
| R-SORT-02 | [`merge_sort`](../../minigit/algorithms/sorting.py#L9) | [`test_basic_cases`](../../tests/test_sorting.py#L14), [`test_stability_in_both_directions`](../../tests/test_sorting.py#L28) |
| R-CMD-01 | [`init`](../../minigit/repository.py#L33), [`Repository`](../../minigit/repository.py#L54) | [`test_init`](../../tests/test_repository.py#L97) |
| R-CMD-02 | [`create_branch`](../../minigit/repository.py#L95) | [`test_create_branch`](../../tests/test_repository.py#L161) |
| R-CMD-03 | [`switch_branch`](../../minigit/repository.py#L109) | [`test_alternating_branch_commits`](../../tests/test_repository.py#L199) |
| R-CMD-04 | [`commit`](../../minigit/repository.py#L121), [`add_commit`](../../minigit/repository.py#L140) | [`test_d04_commit_parents_and_original_fields`](../../tests/test_repository.py#L224), [`test_commit_updates_both_indexes`](../../tests/test_repository.py#L236) |
| R-CMD-05 | [`topological_order`](../../minigit/algorithms/dag.py#L7), [`_format_log`](../../minigit/cli.py#L72) | [`test_parent_before_child`](../../tests/test_dag.py#L20), [`test_shuffled_input`](../../tests/test_dag.py#L37), [`test_interactive_mission`](../../tests/test_e2e.py#L139) |
| R-CMD-06 | [`log`](../../minigit/repository.py#L171) | [`test_d08_date_key`](../../tests/test_sorting.py#L41), [`test_d08_all_log_orders`](../../tests/test_repository.py#L305) |
| R-CMD-07 | [`log`](../../minigit/repository.py#L171) | [`test_d08_author_key`](../../tests/test_sorting.py#L54), [`test_d08_all_log_orders`](../../tests/test_repository.py#L305) |
| R-CMD-08 | [`shortest_path`](../../minigit/algorithms/path.py#L7) | [`test_linear_history`](../../tests/test_path.py#L49), [`test_undirected_edges`](../../tests/test_path.py#L55) |
| R-CMD-09 | [`shortest_path`](../../minigit/algorithms/path.py#L7), [`_execute`](../../minigit/cli.py#L97) | [`test_disconnected`](../../tests/test_path.py#L69), [`test_no_path`](../../tests/test_cli.py#L260) |
| R-CMD-10 | [`shortest_path`](../../minigit/algorithms/path.py#L7) | [`test_diamond_tie`](../../tests/test_path.py#L74), [`test_deep_tie_and_longer_detour`](../../tests/test_path.py#L80), [`test_random_against_exhaustive_search`](../../tests/test_path.py#L85) |
| R-CMD-11 | [`ancestors`](../../minigit/algorithms/ancestors.py#L7) | [`test_diamond_and_duplicate_parents`](../../tests/test_ancestors.py#L30), [`test_random_against_dfs`](../../tests/test_ancestors.py#L43) |
| R-CMD-12 | [`search_keywords`](../../minigit/index.py#L42), [`search_keyword`](../../minigit/repository.py#L198) | [`test_d12_keyword_and_search`](../../tests/test_index.py#L72), [`test_interactive_mission`](../../tests/test_e2e.py#L139) |
| R-CMD-13 | [`search_author`](../../minigit/repository.py#L207) | [`test_d13_author_exact_match`](../../tests/test_index.py#L52), [`test_interactive_mission`](../../tests/test_e2e.py#L139) |
| R-CON-01 | [`main`](../../main.py#L6) | [`test_python310_static_compatibility`](../../tests/test_constraints.py#L96) — 정적 검사이다. **Python 3.10 실제 실행은 미검증** |
| R-CON-02 | `minigit/` 전체의 import | [`test_import_allowlist`](../../tests/test_constraints.py#L75) |
| R-CON-03 | 저장소의 모든 Python 파일 | [`test_no_sorting_api`](../../tests/test_constraints.py#L64) |
| R-CON-04 | [`algorithms/`](../../minigit/algorithms), [`index.py`](../../minigit/index.py) | [`test_independent_algorithms`](../../tests/test_constraints.py#L85) |
| R-CON-05 | `minigit/` 전체 | [`test_public_docstrings`](../../tests/test_constraints.py#L128) |
| R-CON-06 | `main.py`, `minigit/` 전체 | 자동 시험 없음. 소스 검토로 확인(파일·네트워크 API 사용 없음) |
| R-SUB-01 | [`main`](../../main.py#L6) | [`test_interactive_mission`](../../tests/test_e2e.py#L139) |
