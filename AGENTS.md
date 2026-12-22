# Agent Entry — B5-2 Mini Git

1. 먼저 Notion 운영 표준(v1.4)과 `docs/mission/START.md`, `docs/mission/RESUME.md`를 읽는다.
   - 운영 표준: https://app.notion.com/p/42962d4e03808166a75fd2f5383b0d9e
   - 미션 카드: https://app.notion.com/p/3d462d4e0380816eb1cec9a4338c6e49
2. Git branch / HEAD / working tree, 마지막 Owner 승인 커밋과 미검증 항목을 확인한다. 정보가 충돌하면 STOP / 확인 필요로 표기한다.
3. 공식 원문에 없는 요구를 만들어내지 않는다. 원문이 규정하지 않은 동작은 `docs/design/DESIGN.md`의 설계 결정(D-xx)으로만 정의하고, 공식 요구처럼 쓰지 않는다.
4. 공식 원문 전문을 이 공개 저장소에 복제하지 않는다. 요구사항은 `docs/mission/REQUIREMENTS.md`의 요약·ID로 참조한다.
5. 작업 전에 영향 범위를 정하고 기존 소스·증거·비밀값을 보호한다.
6. 완료 시 실제 검증 명령·결과·commit SHA·다음 작업을 `docs/mission/RESUME.md`에 남긴다.
7. 구현 / 검증 / 학습 / 스토리 / 공개 단계를 구분한다. 단계 전환·병합·push는 Owner Gate를 따른다.

## 이 저장소의 고정 제약

- Python 3.10 이상 호환(개발 실행은 `python3.12`). 3.11+ 전용 문법·모듈을 쓰지 않는다.
- 금지: `sorted()`, `list.sort()`, `heapq`, `bisect` 등 정렬 관련 표준 API, `graphlib`·`networkx` 등 그래프 전용 라이브러리.
- 허용: `list`, `dict`, `set` 등 기본 자료형, 문자열·파일 입출력·시간 처리, `hashlib`, `shlex`, `unittest`.
- 알고리즘(탐색·정렬·인덱싱)은 `minigit/algorithms/`, `minigit/index.py`의 독립 함수·클래스로 분리하고 docstring을 작성한다.
- 외부 패키지 설치 없이 실행·테스트가 가능해야 한다.

## 권한

- Claude: 로컬 작업·로컬 커밋까지. 원격 push는 Owner가 수행하거나 명시 승인한다.
- B5-1 등 다른 미션의 작업 폴더·세션은 변경하지 않는다.
