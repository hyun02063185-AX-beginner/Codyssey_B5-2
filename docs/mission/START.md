# B5-2 실행 시작 정보

- 미션 ID: B5-2 — 파일이 언제 어떻게 바뀌었는지 기록하는 작은 프로그램 만들기
- Notion 미션 카드: https://app.notion.com/p/3d462d4e0380816eb1cec9a4338c6e49
- 운영 표준: https://app.notion.com/p/42962d4e03808166a75fd2f5383b0d9e
- 표준 버전: v1.4 (2026-12-12) — 2026-12-22 Notion에서 확인
- 공식 원문: https://app.notion.com/p/43e62d4e0380811c991eee86f9f2806d (비공개 보관)
  - 출처: 2026-12-22 Owner가 채팅으로 제공한 코디세이 미션 안내문. **공식 플랫폼과 직접 대조하지 않았다.**
  - 전문은 이 공개 저장소에 복제하지 않는다. 요구사항은 [REQUIREMENTS.md](REQUIREMENTS.md)의 요약과 ID로 참조한다.
- GitHub: https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2 (branch `main`)

## 완료 조건

| 구분 | 내용 |
| --- | --- |
| 필수 | CLI Mini Git 1개: 저장소·브랜치 관리, LOG·PATH·ANCESTORS, 역색인 SEARCH, 직접 구현 정렬 LOG 옵션, REPL. 제출물은 엔트리 포인트(`main.py`) 1개 + `README.md` 1개 |
| 보너스 | `diff`, `merge`, 정렬 알고리즘 2종 이상 성능 비교 — 필수 완료 후 별도 승인 |
| 학습 | DAG·부모 우선 출력·최단 경로·조상 탐색·정렬 복잡도·역색인 복잡도를 스스로 설명 (M2) |
| 검증 | [TEST_PLAN.md](../design/TEST_PLAN.md)의 요구사항별 테스트 PASS, 미검증 항목 분리 기록 |

기능 완료 ≠ 학습 완료 ≠ 제출/평가 완료로 구분한다.

## 개발 환경·복구

- 확인 환경(2026-12-22): 교육장 Mac, Darwin 24.6.0, Git 2.53.0
- 기본 `python3`는 3.9.6(최소 버전 미달), `python` 명령 없음. `/usr/local/bin/python3.12` = 3.12.13 사용
- 외부 패키지 없음(`pytest` 미설치 확인 → 테스트는 표준 `unittest` 사용)
- 새 PC에서 재개:
  ```bash
  git clone https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2.git
  cd Codyssey_B5-2
  python3.12 --version        # 3.10 이상 확인
  python3.12 -m unittest discover -s tests   # M1 이후
  ```

## 보호·안전 제약

- 공식 원문 전문을 공개 Git에 복제하지 않는다.
- B5-1 작업 영역 및 세션을 변경하지 않는다.
- 비밀값·개인 계정 정보를 커밋하지 않는다.
- 원격 push는 Owner 승인 후에만 수행한다.
- 네트워크 통신·파일 영속성·파일 내용 추적은 구현하지 않는다(원문 범위 제외).

## 현재 단계·Owner 결정

- 단계: **M1 필수 기능·M2 학습자료·M3 시연자료·평가 사전점검 main 병합 완료(PR #1~#4, `0de4df3`), 1차 AI 사전평가 17/18 반영(R1)** (`docs/b52-ai-review-r1`, 2026-12-25). 2차 AI 평가·학습자 실습·동료평가는 미진행이다. 최신 상태는 [RESUME.md](RESUME.md)를 따른다
- M0 범위: 초기 문서, 요구사항 대응표, 모듈 설계, 테스트 계획, START_GATE 판정, 최초 로컬 커밋
- M0 범위 제외: 기능 구현, 보너스 과제, 미션 스토리 제작, 원격 push
- M0 → M1 전환: GPT 검토 사항 반영 + Owner 승인(2026-12-22 M1.1 작업 지시)
- Owner 결정: 2026-12-22 D-02·D-08·D-12·D-13·D-18 권고안 승인 — [DESIGN.md §6](../design/DESIGN.md#6-owner-결정-항목)

## 이어서 읽을 문서

[RESUME.md](RESUME.md) → [REQUIREMENTS.md](REQUIREMENTS.md) → [DESIGN.md](../design/DESIGN.md) → [TEST_PLAN.md](../design/TEST_PLAN.md)

## START_GATE: PASS (2026-12-22)

M0 시점 판정은 PARTIAL이었다. 아래 PASS 전환 조건(GPT 검토 반영 + Owner 설계 결정 승인)이 M1.1 작업 지시로 충족되어 PASS로 갱신한다. 공식 플랫폼 원문 대조는 계속 미확인이다.

| 확인 항목 | 상태 | 근거 |
| --- | --- | --- |
| 미션 ID | 확인 | B5-2 |
| 공식 원문 | 부분 확인 | Owner 제공 전문을 Notion에 보관·읽기 확인. 공식 플랫폼 직접 대조 미실시 |
| Notion 미션 페이지 | 확인 | 미션 카드 URL 위와 같음 |
| GitHub 저장소 | 확인 | origin 연결, `origin/main` = `fdc1e87`(M0, 2026-12-22 확인) |
| 현행 정책 | 확인 | 운영 표준 v1.4 |
| 로컬 실행 환경 | 확인 | Python 3.12.13, Git 2.53.0 |
| Herdr worker 환경 | 확인(M1.1) | Herdr 0.9.5, Codex CLI 0.179.0 (gpt-6.2-sol · high · workspace-write · on-request). 상세는 RESUME |
| M0 문서·설계·테스트 계획 | 작성 완료 | `fdc1e87` |
| Owner 목적·범위 승인 | 승인 | 2026-12-22 D-02·D-08·D-12·D-13·D-18 권고안 승인, M1.1 착수 지시 |

PASS 전환 조건: GPT 검토 반영 + Owner의 M0 설계 결정(특히 DESIGN.md §6) 승인. 공식 플랫폼 대조는 가능해질 때 수행하고, 그 전까지 미확인으로 유지한다.
