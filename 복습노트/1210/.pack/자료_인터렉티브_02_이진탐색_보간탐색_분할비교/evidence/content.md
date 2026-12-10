# 내용 검토 · 이진 탐색과 보간 탐색의 분할 위치

- 강의록 `Software_12_Search.pdf` p5–6(이진 탐색)과 p9–10(보간 탐색), 1210 정리노트 3절·5절을 대조했다.
- 이진 탐색(`binary_search`)은 `pos = (low + high) / 2`로 중앙 위치를 계산하고, `list[pos] < key`이면 `low = pos + 1`, `list[pos] > key`이면 `high = pos - 1`로 축소한다.
- 보간 탐색(`interp_search`)은 `pos = low + (key - list[low]) * (high - low) / (list[high] - list[low])`의 정수 나눗셈 버림으로 예측 위치를 계산하며, `list[low] <= key <= list[high]`와 `list[high] == list[low]` 경계 조건을 지킨다.
- 강의록 p10 균등 분포 `[3, 9, 15, 22, 31, 55, 67, 88, 89, 91]`에서 `key = 55`는 보간 탐색 1회(`pos = 5`), 이진 탐색 3회(`4 → 7 → 5`)로 일치하고, `key = 40` 실패와 편향 배열 `[1..9, 1000]` `key = 8`의 8회 비교 저하도 정확히 재현한다.
