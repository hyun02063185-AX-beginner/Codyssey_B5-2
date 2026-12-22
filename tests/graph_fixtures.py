"""고정 그래프와 재현 가능한 소형 무작위 DAG 시험 자료."""

import random


C1 = "0000001"
C2 = "0000002"
C3 = "0000003"
ROOT = "000000a"
F1 = "000000b"
M1 = "000000c"
A = "000001a"
B = "000001b"
MERGE = "000001c"
A1 = "000002a"
A2 = "000002b"
B1 = "000002c"
B2 = "000002d"
R1 = "000003a"
X1 = "000003b"
R2 = "000003c"
X2 = "000003d"

G_LINE = {C1: (), C2: (C1,), C3: (C2,)}
G_FORK = {ROOT: (), F1: (ROOT,), M1: (ROOT,)}
G_TREE = {
    ROOT: (), A: (ROOT,), B: (ROOT,),
    A1: (A,), A2: (A,), B1: (B,), B2: (B,),
}
# 사전순과 매핑 순회 순서가 달라지도록 B를 먼저 넣는다.
G_DIAMOND = {ROOT: (), B: (ROOT,), A: (ROOT,), MERGE: (A, B)}
G_DISJOINT = {R1: (), X1: (R1,), R2: (), X2: (R2,)}
G_SHUFFLED = {MERGE: (B, A), A: (ROOT,), B: (ROOT,), ROOT: ()}

TIE_START = "0000040"
TIE_COMMON = "0000042"
TIE_SMALL = "0000043"
TIE_LARGE = "0000044"
TIE_GOAL = "0000045"
DETOUR_FIRST = "0000041"
DETOUR_SECOND = "0000046"
DETOUR_THIRD = "0000047"

# 두 최단 경로는 COMMON까지 동일하다. 더 작은 DETOUR_FIRST는 우회로이다.
G_TIE_DEEP = {
    TIE_START: (),
    DETOUR_FIRST: (TIE_START,),
    DETOUR_SECOND: (DETOUR_FIRST,),
    DETOUR_THIRD: (DETOUR_SECOND,),
    TIE_COMMON: (TIE_START,),
    TIE_LARGE: (TIE_COMMON,),
    TIE_SMALL: (TIE_COMMON,),
    TIE_GOAL: (TIE_LARGE, TIE_SMALL, DETOUR_THIRD),
}

FIXED_GRAPHS = {
    "G-LINE": G_LINE,
    "G-FORK": G_FORK,
    "G-TREE": G_TREE,
    "G-DIAMOND": G_DIAMOND,
    "G-TIE-DEEP": G_TIE_DEEP,
    "G-DISJOINT": G_DISJOINT,
    "G-SHUFFLED": G_SHUFFLED,
}


def random_graphs():
    """고정 seed로 최대 9개 노드의 DAG를 30개 생성한다."""
    rng = random.Random(20261222)
    for _ in range(30):
        size = rng.randint(1, 9)
        nodes = [f"{value:07x}" for value in rng.sample(range(16**7), size)]
        entries = []
        for i, node in enumerate(nodes):
            # 생성 순서에서 앞선 노드만 부모로 선택하므로 순환이 없다.
            chosen = [parent for parent in nodes[:i] if rng.random() < 0.35]
            rng.shuffle(chosen)
            entries.append((node, tuple(chosen)))
        rng.shuffle(entries)
        yield dict(entries)
