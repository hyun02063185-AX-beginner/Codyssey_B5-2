"""비교 기준을 바꿀 수 있는 O(n log n) 시간의 안정 병합 정렬."""

from typing import Any, Callable, Sequence, TypeVar


T = TypeVar("T")


def merge_sort(
    items: Sequence[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False,
) -> list[T]:
    """원본을 변경하지 않고 새 목록을 안정 정렬하여 반환한다.

    key가 None이면 항목 자체를 비교한다. 역순에서도 같은 키의 입력 순서를
    보존한다. 시간복잡도는 O(n log n), 추가 공간복잡도는 O(n)이다.
    """
    pairs = [(item if key is None else key(item), item) for item in items]
    return [item for _, item in _sort_pairs(pairs, reverse)]


def _sort_pairs(pairs: list[tuple[Any, T]], reverse: bool) -> list[tuple[Any, T]]:
    """키와 항목의 쌍을 분할하고 안정적으로 병합한다."""
    if len(pairs) <= 1:
        return pairs

    middle = len(pairs) // 2
    left = _sort_pairs(pairs[:middle], reverse)
    right = _sort_pairs(pairs[middle:], reverse)

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        left_key = left[i][0]
        right_key = right[j][0]
        # 오른쪽 키가 엄격하게 앞설 때만 오른쪽을 택해 동률 순서를 보존한다.
        right_first = left_key < right_key if reverse else right_key < left_key
        if right_first:
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
