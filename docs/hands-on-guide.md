# Mini Git 직접 실습 가이드

[학습 가이드](learning-guide.md)에서 설명한 커밋 그래프를 직접 만들고, 로그·경로·조상·정렬·검색 결과를 눈으로 확인하는 실습이다. 1~7절은 **한 번 실행한 프로그램 안에서 이어서** 진행한다.

이 문서의 입력과 예상 출력은 2026-12-23 Windows 11 · Python 3.14.6에서 실제 프로그램을 실행해 확인했다. 관찰 기록은 [m2-windows-learning-cli.txt](evidence/m2-windows-learning-cli.txt)에 있다. 이는 문서를 만든 AI 에이전트의 실행 결과이며, **학습자 본인의 실습은 아직 진행하지 않았다**([11절](#11-학습자-기록)).

## 1. 실행 준비

### 1.1 저장소로 이동

`main.py`가 있는 저장소 루트에서 시작한다. 처음 받는 PC라면 원하는 폴더에서 다음을 실행한다. 이미 받은 폴더가 있으면 `cd`로 이동하기만 한다.

```bash
git clone https://github.com/hyun02063185-AX-beginner/Codyssey_B5-2.git
cd Codyssey_B5-2
```

### 1.2 Windows (PowerShell)

```powershell
python --version
python -m unittest discover -s tests
python main.py
```

### 1.3 교육장 Mac (터미널)

교육장 Mac의 기본 `python3`는 3.9.6이라 이 프로그램을 실행할 수 없다. 함께 설치된 3.12를 지정한다.

```bash
python3.12 --version
python3.12 -m unittest discover -s tests
python3.12 main.py
```

`python3 main.py`로 실행했다면 `Python 3.10 or later is required.`가 나오고 종료된다. 이때는 `python3.12`로 다시 실행한다.

### 1.4 확인할 것

- 버전이 3.10 이상이다.
- 테스트 마지막에 `Ran 90 tests`와 `OK`가 나온다.
- `python main.py`를 실행하면 `mini-git> ` 프롬프트가 나타난다.

이후의 실습 명령은 두 환경에서 같다. 이 문서의 `python`은 교육장 Mac에서 `python3.12`로 바꾸어 읽는다.

> 검증 범위: 전체 실습은 Windows에서 확인했다. 교육장 Mac에서는 개발 초기(알고리즘 단계)에 테스트 30개가 Python 3.12.13으로 통과한 기록만 있고, 현재의 테스트 90개와 이 실습은 아직 실행하지 않았다. Python 3.10에서의 실제 실행도 미검증이다.

### 1.5 이 문서를 읽는 방법

`mini-git> ` 뒤의 내용만 입력한다. 그 아래 줄이 예상 출력이다.

**시각은 실행할 때마다 달라지고, hash도 보통 달라진다.** hash를 계산할 때 현재 시각이 들어가기 때문이다. 프로그램은 **한 번 실행하는 동안**(한 세션) 만든 hash끼리만 겹치지 않도록 보장한다. 그래서 이 문서는 만든 순서대로 `<C1>`, `<C2>`처럼 표시한다. 커밋을 만들면 대괄호 안에 7자리 hash가 나온다.

```text
[main b16906a] Add login page
      ^^^^^^^  이 7자리가 <C1>이다
```

아래 표를 종이나 메모장에 옮겨 적고 자신의 hash를 채운다.

| 별명 | 메시지 | 브랜치 | 작성자 | 나의 hash |
| --- | --- | --- | --- | --- |
| `<C1>` | Add login page | main | Alice | |
| `<C2>` | Fix login error | main | Alice | |
| `<C3>` | Update login text | main | Alice | |
| `<C4>` | Add search page | feature | Bob | |
| `<C5>` | Test search result | feature | Alice | |

뒤에서 `path <C3> <C5>`를 입력하라고 하면 `<C3>`과 `<C5>`를 자신의 hash로 바꾸어 `path b83e10e ec3b7bc`처럼 입력한다. `<`와 `>`는 입력하지 않으며, hash는 7자리를 모두 입력한다. 표를 놓쳤다면 `log`로 다시 확인할 수 있다. `<시각>`은 `2026-12-23 09:30:15` 같은 현재 시각이다.

## 2. 초기화와 첫 커밋

<!-- session: main -->

```text
mini-git> log
Not initialized
mini-git> init Alice
Initialized repository.
Current branch: main
Current user: Alice
mini-git> branch feature
No commits yet
mini-git> commit "Add login page"
[main <C1>] Add login page
```

**관찰할 내용**

- 초기화하기 전에는 `log`를 사용할 수 없다.
- 커밋이 없으면 브랜치를 만들 수 없다. 브랜치는 커밋을 가리키는 포인터인데 가리킬 대상이 없기 때문이다.
- 메시지에 공백이 있으면 따옴표로 감싼다.

```text
<C1>
^
main                 HEAD = main
```

## 3. 브랜치 분기와 커밋

### 3.1 main을 앞으로 보내기

```text
mini-git> branch feature
Created branch: feature
mini-git> commit "Fix login error"
[main <C2>] Fix login error
mini-git> commit "Update login text"
[main <C3>] Update login text
```

**관찰할 내용**: `feature`를 만들었지만 커밋에는 여전히 `[main ...]`이 붙는다. `branch`는 포인터를 만들기만 하고 HEAD를 옮기지 않는다.

```text
<C1> <── <C2> <── <C3>
^                 ^
feature           main        HEAD = main
```

### 3.2 feature에서 다른 작성자로 커밋하기

```text
mini-git> switch feature
Switched to branch: feature
mini-git> init Bob
Reinitialized existing repository.
Current branch: feature
Current user: Bob
mini-git> commit "Add search page"
[feature <C4>] Add search page
mini-git> init Alice
Reinitialized existing repository.
Current branch: feature
Current user: Alice
mini-git> commit "Test search result"
[feature <C5>] Test search result
```

**관찰할 내용**

- 두 번째 `init`은 `Reinitialized`라고 출력하고 현재 브랜치도 `feature`로 유지한다. 이력은 지워지지 않고 사용자만 바뀐다. 이것은 Mini Git의 설계 선택이다. 실제 Git에서는 `git config user.name`으로 사용자를 바꾼다.
- `<C4>`의 부모는 `<C3>`이 아니라 `feature`가 가리키던 `<C1>`이다.

완성된 그래프는 다음과 같다. 이후 실습은 모두 이 그래프를 사용한다.

```text
<C1> <── <C2> <── <C3>
^                 ^
|                 main
└── <C4> <── <C5>
             ^
             feature          HEAD = feature
```

## 4. 로그와 정렬

### 4.1 부모가 먼저 나오는 LOG

출력을 보기 전에 순서를 예상해 적어 본다.

```text
mini-git> log
commit <C1> (Alice, <시각>) [main]
Add login page
commit <C2> (Alice, <시각>) [main]
Fix login error
commit <C4> (Bob, <시각>) [feature]
Add search page
commit <C3> (Alice, <시각>) [main]
Update login text
commit <C5> (Alice, <시각>) [feature]
Test search result
```

**관찰할 내용**

- `<C4>`는 `<C3>`보다 나중에 만들었는데 먼저 나왔다. `LOG`는 시간순이 아니라 부모 우선 순서이다.
- 각 커밋의 부모가 항상 위에 있는지 그래프와 비교해 확인한다.
- HEAD가 `feature`인데도 `main`의 커밋이 모두 나온다. 실제 Git의 `git log`는 기본적으로 HEAD에서 도달할 수 있는 커밋만 보여 주고, 대체로 최신 커밋이 먼저 나온다.

### 4.2 날짜순

```text
mini-git> log --sort-by=date
commit <C1> (Alice, <시각>)
Add login page
commit <C2> (Alice, <시각>)
Fix login error
commit <C3> (Alice, <시각>)
Update login text
commit <C4> (Bob, <시각>)
Add search page
commit <C5> (Alice, <시각>)
Test search result
```

**관찰할 내용**: 이번에는 만든 순서대로 나온다. 4.1과 비교하면 `<C3>`과 `<C4>`의 위치가 바뀌었다.

### 4.3 작성자순

```text
mini-git> log --sort-by=author
commit <C1> (Alice, <시각>)
Add login page
commit <C2> (Alice, <시각>)
Fix login error
commit <C3> (Alice, <시각>)
Update login text
commit <C5> (Alice, <시각>)
Test search result
commit <C4> (Bob, <시각>)
Add search page
```

**관찰할 내용**

- Alice의 커밋이 모두 나온 뒤 Bob의 커밋이 나온다.
- Alice의 커밋끼리는 4.1의 `log`에 나온 순서를 유지한다. 안정 정렬의 효과이다.
- `<C5>`가 부모 `<C4>`보다 먼저 나왔다. 작성자순은 부모 우선을 보장하지 않는다.

| 보기 | 순서 |
| --- | --- |
| `log` | C1 C2 C4 C3 C5 |
| `log --sort-by=date` | C1 C2 C3 C4 C5 |
| `log --sort-by=author` | C1 C2 C3 C5 C4 |

## 5. 두 커밋을 잇는 경로

`<C3>`과 `<C5>`를 손가락으로 이어 본 뒤 입력한다.

```text
mini-git> path <C3> <C5>
Path: <C3> -> <C2> -> <C1> -> <C4> -> <C5>
mini-git> path <C5> <C3>
Path: <C5> -> <C4> -> <C1> -> <C2> -> <C3>
mini-git> path <C1> <C1>
Path: <C1>
```

**관찰할 내용**

- `<C3>`에서 부모 방향으로 `<C1>`까지 갔다가 자식 방향으로 `<C5>`까지 갔다. `PATH`는 연결을 양방향으로 본다.
- 이 그래프에서는 두 커밋 사이의 길이 하나뿐이므로 출발과 목표를 바꾸면 같은 길이 거꾸로 나온다.
- 같은 커밋을 두 번 입력하면 길이가 0인 경로가 나온다.

## 6. 조상 찾기

```text
mini-git> ancestors <C5>
Ancestors of <C5> (2):
- <C4>: Add search page
- <C1>: Add login page
mini-git> ancestors <C3>
Ancestors of <C3> (2):
- <C2>: Fix login error
- <C1>: Add login page
mini-git> ancestors <C1>
No ancestors
```

**관찰할 내용**

- `<C5>`의 조상에는 `<C2>`와 `<C3>`이 없다. `ANCESTORS`는 부모 방향으로만 이동하기 때문이다. 5절의 `PATH`와 비교한다.
- 가까운 조상부터 나오며 자기 자신은 포함하지 않는다.
- 첫 커밋에는 조상이 없다.

## 7. 검색

### 7.1 단어로 찾기

```text
mini-git> search login
Found 3 commits:
- <C1>: Add login page
- <C2>: Fix login error
- <C3>: Update login text
mini-git> SEARCH LOGIN
Found 3 commits:
- <C1>: Add login page
- <C2>: Fix login error
- <C3>: Update login text
mini-git> search "page add"
Found 2 commits:
- <C1>: Add login page
- <C4>: Add search page
mini-git> search "login page"
Found 1 commit:
- <C1>: Add login page
mini-git> search log
No commits found.
```

**관찰할 내용**

- 명령과 검색어 모두 대소문자를 구분하지 않는다.
- 여러 단어는 모두 들어 있는 커밋만 찾으며 순서는 상관없다.
- `log`로는 `login`을 찾지 못한다. 역색인은 단어 전체를 키로 사용하기 때문이다.

### 7.2 작성자로 찾기

```text
mini-git> search --author=bob
Found 1 commit:
- <C4>: Add search page
mini-git> search --author=Alice
Found 4 commits:
- <C1>: Add login page
- <C2>: Fix login error
- <C3>: Update login text
- <C5>: Test search result
mini-git> search --author=Ali
No commits found.
```

**관찰할 내용**: 작성자는 대소문자를 무시하지만 이름 전체가 같아야 한다. 결과는 만든 순서대로 나온다.

## 8. 종료하고 다시 시작하기

같은 프로그램에서 `quit`을 입력해 종료한다.

```text
mini-git> quit
```

다시 `python main.py`(교육장 Mac은 `python3.12 main.py`)를 실행하고 입력한다.

<!-- session: restart -->

```text
mini-git> log
Not initialized
mini-git> init Alice
Initialized repository.
Current branch: main
Current user: Alice
mini-git> log
No commits yet
mini-git> commit "Add login page"
[main <D1>] Add login page
mini-git> search login
Found 1 commit:
- <D1>: Add login page
```

**관찰할 내용**

- 앞에서 만든 커밋 5개가 모두 사라졌다. Mini Git은 메모리에만 저장하므로 **프로그램을 종료하는 것이 저장소를 비우는 방법**이다. `init`을 다시 입력하는 것으로는 비워지지 않는다(3.2절).
- 메시지와 작성자가 같은데도 `<D1>`은 보통 앞에서 적은 `<C1>`과 다르다. 만든 시각이 다르기 때문이다. 다만 새 실행은 이전에 발급한 hash를 기억하지 않으므로, 두 실행 사이에서 항상 다르다고 **보장하지는 않는다**.
- 이전 실행의 커밋은 사라졌으므로 그때 적은 hash로 커밋을 찾을 수 없다. hash 표를 새로 작성한다.

실습을 처음부터 반복하려면 `quit` → 다시 실행 → 2절부터 진행하고, hash 표도 새로 작성한다. 종료는 `exit`나 Ctrl-C로도 할 수 있다.

## 9. 잘못된 입력과 문자열

8절에 이어서 입력한다. 오류가 나온 뒤에도 프롬프트가 다시 나타나는지 확인한다.

```text
mini-git> commit Add login
Invalid args
mini-git> commit "Add login
Invalid args
mini-git> switch unknown
Unknown branch: unknown
mini-git> ancestors 1234
Unknown commit: 1234
mini-git> log --sort-by=name
Invalid args
mini-git> branch main
Branch already exists: main
mini-git> merge feature
Unknown command: merge
mini-git> diff a.txt b.txt
Unknown command: diff
mini-git> commit "로그인 오류 -fix --force"
[main <D2>] 로그인 오류 -fix --force
mini-git> search 로그인
Found 1 commit:
- <D2>: 로그인 오류 -fix --force
mini-git> search -fix
Found 1 commit:
- <D2>: 로그인 오류 -fix --force
mini-git> search --force
Invalid args
mini-git> search -- --force
Found 1 commit:
- <D2>: 로그인 오류 -fix --force
mini-git> quit
```

**관찰할 내용**

- 공백이 있는 메시지를 따옴표로 감싸지 않거나 따옴표를 닫지 않으면 `Invalid args`가 나온다.
- 존재하지 않는 브랜치와 커밋은 어떤 이름이 잘못됐는지 알려 준다. hash의 앞부분만 입력하는 방법도 지원하지 않는다.
- `merge`와 `diff`는 구현하지 않은 보너스 과제이므로 알 수 없는 명령으로 처리된다.
- `--`로 시작하는 단어는 옵션으로 해석한다. 이런 단어를 검색하려면 `search -- --force`처럼 `--`를 먼저 쓴다.

## 10. 명령으로 볼 수 없는 경우를 테스트로 확인하기

지금까지 만든 그래프에서 부모가 둘인 커밋이나 `No path`는 나타나지 않았다. 이는 실수가 아니다. `merge`가 없으므로 커밋의 부모는 최대 1개이고, 모든 커밋이 첫 커밋과 이어져 있다. 따라서 두 커밋 사이에는 언제나 길이 정확히 하나 있다. 부모가 둘인 그래프, 길이가 같은 경로, 끊어진 그래프는 **내부 테스트가 그래프를 직접 만들어** 검증한다.

Mini Git을 종료하고 PowerShell 또는 터미널에서 실행한다.

```bash
python -m unittest discover -s tests -v -k test_no_path -k test_disconnected -k diamond -k deep_tie
```

테스트 5개가 `ok`로 끝나고 마지막에 `Ran 5 tests`와 `OK`가 나온다.

| 테스트 | 확인하는 것 |
| --- | --- |
| `test_no_path` | 이어지지 않은 저장소에서 화면에 정확히 `No path`가 나온다 |
| `test_disconnected` | 이어지지 않은 그래프에서 경로 함수가 `None`을 돌려준다 |
| `test_diamond_tie` | 길이가 같은 두 경로 중 사전순으로 앞선 것을 고른다 |
| `test_deep_tie_and_longer_detour` | 여러 단계 뒤에 갈라지는 동률과 더 긴 우회로를 처리한다 |
| `test_diamond_and_duplicate_parents` | 부모가 둘이어도 공통 조상을 한 번만 출력한다 |

함수를 직접 불러 볼 수도 있다. 저장소 루트에서 `python`을 실행한 뒤 입력한다. `4`는 부모가 `2`와 `3`인 커밋이고, `9`는 아무 커밋과도 이어지지 않았다. 여기서는 짧게 한 자리 hash를 쓴다. 경로 함수는 한 그래프 안의 hash 길이가 모두 같으면 된다.

```python
>>> from minigit.algorithms.path import shortest_path
>>> from minigit.algorithms.ancestors import ancestors
>>> graph = {"1": (), "2": ("1",), "3": ("1",), "4": ("2", "3"), "9": ()}
>>> shortest_path(graph, "1", "4")
['1', '2', '4']
>>> ancestors(graph, "4")
['2', '3', '1']
>>> print(shortest_path(graph, "1", "9"))
None
```

끝나면 `exit()`를 입력한다. 이것은 내부 함수를 시험하는 방법이며 Mini Git의 명령이 아니다.

## 11. 학습자 기록

직접 실습한 뒤 결과를 기록한다. AI 에이전트가 실행한 기록은 학습자의 실습을 대신하지 않는다.

| 확인 항목 | 관련 절 | 학습자 결과 |
| --- | --- | --- |
| 환경 확인과 테스트 90개 실행 | 1 | 미진행 |
| 분기된 커밋 그래프 만들기 | 2~3 | 미진행 |
| 세 가지 로그 순서를 비교하고 이유 설명하기 | 4 | 미진행 |
| PATH와 ANCESTORS의 차이 설명하기 | 5~6 | 미진행 |
| 역색인 검색 결과 예측하기 | 7 | 미진행 |
| 재시작 후 초기화와 hash 변화 확인하기 | 8 | 미진행 |
| 오류 입력 뒤 계속 동작하는지 확인하기 | 9 | 미진행 |
| 내부 테스트로 다중 부모·No path 확인하기 | 10 | 미진행 |

### 스스로 해 보기

1. 새로 실행해 `main`에서 커밋 1개, `dev`에서 커밋 2개를 만든다. `log`의 순서를 먼저 예상하고 결과와 비교한다.
2. 1번 그래프에서 `search`로 정확히 커밋 1개만 나오는 검색어를 세 가지 찾는다.
3. 서로 다른 작성자의 커밋을 번갈아 만들고, `log --sort-by=author`에서 부모보다 먼저 나오는 커밋이 있는지 찾는다.
