# 실행 증거 색인 — B5-2

실제로 실행한 결과만 기록한다. 계획·추정은 쓰지 않는다. M1까지의 상세 기록은 [RESUME.md](RESUME.md)의 단계별 결과 표에 있다.

실행 환경(M2·M3·사전점검·R1): Windows 11 Pro · Python 3.14.6 · 소스·시험은 `main@bddc64b` 이후 변경 없음. 실행자는 AI 에이전트(Claude)이다.

| 날짜 | 구분 | 내용 | 근거 | 결과 |
| --- | --- | --- | --- | --- |
| 2026-12-23 | 회귀 시험 | `python -m unittest discover -s tests` — 문서 작성 전과 후 각각 실행 | 작성 전·후 모두 Ran 90 | 90/90 PASS |
| 2026-12-23 | 실습 시나리오 | [hands-on-guide.md](../hands-on-guide.md) 2~9절의 입력 49개를 문서에서 순서대로 읽어 실제 `python main.py`에 전달하고 출력 전체를 예상 출력과 비교. 세션 2개, 종료 코드 0 | [m2-windows-learning-cli.txt](../evidence/m2-windows-learning-cli.txt) | 불일치 0 |
| 2026-12-23 | 재시작 확인 | 종료 후 재실행에서 `Not initialized` → `No commits yet`, 같은 메시지의 hash가 이전 실행과 다름 | 같은 기록의 C1·D1 | 일치 |
| 2026-12-23 | 내부 시험 안내 | 실습 가이드 10절의 `-k` 명령으로 다중 부모·동률·비연결·`No path` 시험 5개 실행 | `tests/test_{path,ancestors,cli}.py` | 5/5 PASS |
| 2026-12-23 | 문서 속 예시 | 두 가이드의 `>>>` 예시 26개를 doctest로 실행. 학습 가이드의 소스 인용 16개가 실제 소스와 같은지 대조 | [learning-guide.md](../learning-guide.md) | 모두 일치 |
| 2026-12-23 | 변화 과정 표 | Kahn 큐의 단계별 상태, 작성자순 결과, 경로·조상, 색인 목록을 실제 함수 등으로 계산해 학습 가이드의 표와 대조 | 같은 문서 3~6강 | 일치 |
| 2026-12-23 | 버전 안내 | 버전 값을 3.9.6으로 바꾼 모의 실행에서 `Python 3.10 or later is required.`, 종료 코드 1 | `main.py` | 일치 (실제 3.9 실행 아님) |
| 2026-12-23 | M3 회귀 시험 | `python -m unittest discover -s tests` — 문서 작성 전과 후 각각 실행 | 기준 `main@1455f97`, 소스·시험 변경 없음 | 90/90 PASS |
| 2026-12-23 | M3 시연 절차 | [peer-review.md](../peer-review.md)의 Mini Git 입력(STEP 1~7, 추가 입력, STEP 9)을 종료·재실행하며 3회 반복. 명령 105개의 출력 전체를 예상 결과와 비교 | [m3-windows-peer-review-cli.txt](../evidence/m3-windows-peer-review-cli.txt) | 불일치 0 |
| 2026-12-23 | M3 내부 테스트 시연 | STEP 8의 두 명령 실행. 다중 부모·동률·`No path` 5개, 제약·색인·DAG·hash 8개 | `tests/` | 5/5, 8/8 PASS |
| 2026-12-23 | M3 이전 hash | 재실행한 뒤 이전 회차의 hash를 입력 → `Unknown commit` | 실제 CLI | 일치 |
| 2026-12-23 | M3 문서 대조 | 코드 위치 링크 20개의 줄 번호, 필수 요구사항 36개 연결, 문서 링크 확인 | [peer-review.md](../peer-review.md) | 모두 일치 |
| 2026-12-25 | 사전점검 회귀 시험 | `python -m unittest discover -s tests` — 문서 수정 전과 후 각각 실행 | 기준 `main@399e6b8`, 소스·시험 변경 없음 | 90/90 PASS |
| 2026-12-25 | 사전점검 CLI 재생 | 시연 가이드 35개, 실습 가이드 49개, README 7개 명령을 실제 `python main.py`에 전달하고 문서의 예상 출력과 비교. 출력 전문은 따로 저장하지 않음 | 각 문서의 예시 | 불일치 0 |
| 2026-12-25 | 사전점검 문서 대조 | 문서 링크, 코드 위치의 줄 번호, 요구사항 36개 ID, `>>>` 예시 26개, STEP 8 명령 2개(5개, 8개) | [REQUIREMENTS.md §3](REQUIREMENTS.md#3-요구사항별-구현시험-위치) | 이상 0 |
| 2026-12-25 | R1 성능 측정 | 1천·1만·10만 커밋에서 명령별 처리 시간과 메모리를 한 번 측정(시간은 5회 중앙값) | [r1-windows-performance.txt](../evidence/r1-windows-performance.txt) | 기록 |
| 2026-12-25 | R1 개선안 대조 | 저장소 밖 시제품(조기 종료, 부분 탐색, 깊이 이용, 작성자별 묶음)의 결과를 현재 구현과 비교. 개선안은 저장소에 구현하지 않음 | 같은 기록 | 불일치 0 |
| 2026-12-25 | R1 회귀 시험 | `python -m unittest discover -s tests`, STEP 8 명령 2개 | 기준 `main@0de4df3`, 소스·시험 변경 없음 | 90/90, 5/5, 8/8 PASS |
| 2026-12-25 | R1 문서 대조 | 시연 35개·실습 49개·README 7개 명령 재생, 문서 링크, 코드 위치, `>>>` 예시 26개 | 각 문서 | 불일치 0 |

M2·M3·사전점검·R1의 입력은 UTF-8 파이프로 전달했다. 터미널에 직접 타이핑하는 방식은 실행하지 않았다.

## 미실시

- 2차 AI 사전평가(1차 17/18, 남은 기회 2회 — [기록](ai-review-r1.md))
- 학습자 본인의 직접 실습과 학습 목표 설명(G-01~G-05)
- 실제 동료평가와 공식 평가항목 확인
- 교육장 Mac에서의 시험 90개와 실습·시연 시나리오 실행
- Python 3.10 실제 실행(T-CON-06)
- 공식 플랫폼 원문 직접 대조
