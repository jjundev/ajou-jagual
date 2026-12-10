# 힙 정렬의 최대 힙 삽입과 뒤채움

- 질문: 최대 힙으로 정렬할 때 왜 두 번째 루프에서 배열을 `a[n-1]`부터 거꾸로 채울까?
- 근거: 1112 정리노트 `s0-heapsort-code`, STT Part 01, `Software_8_Heap.pdf` p10, p13–15. 기본 입력 `[1, 23, 7, 8, 20]`은 정리노트 추적 예제다.
- 보충: `heap_sort`와 `init`은 S8 p15 C 원문이며, `insert_max_heap`(p10)과 `delete_max_heap`(p13)은 슬라이드 의사코드를 C로 구현해 포함했다. p13 의사코드의 단일 왼쪽 자식 경계(`child < h->heap_size`)는 C 범위 밖 읽기를 막도록 보정했다. 오름차순·내림차순·중복 키 입력은 보충 사례다.
- 범위: `heap_sort` 진입 후 `init(&h)`, 첫 번째 `for` 루프의 `insert_max_heap` 5회, 두 번째 `for` 루프의 `delete_max_heap` 및 `a[i]` 대입 5회까지 실행한다.
- 모델: `a[0..4]`와 1번 인덱스부터 사용하는 `h.heap[1..5]`(`h.heap[0]` 미사용)의 읽기·쓰기와 upheap/downheap 교환을 추적한다. `delete_max_heap`에서 `heap_size`가 줄어들어도 C 배열의 `heap_size` 바깥 칸 값은 덮어쓰지 않는다.
