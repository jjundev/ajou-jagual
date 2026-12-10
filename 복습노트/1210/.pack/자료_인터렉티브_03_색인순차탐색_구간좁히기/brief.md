# 색인 순차 탐색의 구간 결정 (`1210-indexed-search`)

## 핵심 질문
정렬된 주 자료 테이블에서 일정 간격으로 뽑은 인덱스 테이블을 먼저 훑어 구간 `[low, high]`를 정한 뒤, 주 자료 테이블의 그 구간만 순차 탐색하면 어떻게 동작할까?

## 입력과 사례
- 인덱스 테이블 (S12 p7): `[(index:0, key:3), (index:3, key:22), (index:6, key:67)]` (`INDEX_SIZE = 3`)
- 주 자료 테이블 (S12 p7, 수업 정정 반영): `[3, 9, 15, 22, 31, 55, 67, 88, 89, 91]` (`n = 10`)
- 사례 4종:
  1. `mid_block` (기본): `key = 55` → `i = 1`에서 구간 `[3, 5]` 확정 → `list[5] = 55` 성공 (`5` 반환)
  2. `last_block`: `key = 88` → `i = 2 == INDEX_SIZE - 1`에서 마지막 구간 `[6, 9]` 확정 → `list[7] = 88` 성공 (`7` 반환)
  3. `out_of_range`: `key = 1` → `key < list[0]`으로 인덱스 테이블 탐색 전 즉시 `-1` 반환
  4. `in_block_miss`: `key = 40` → 구간 `[3, 5]` 확정 → `22, 31, 55` 비교 후 실패 (`-1` 반환)

## 출처와 보충
- 강의록: `자료구조_강의록_2026/Software_12_Search.pdf` p7–8 (`search_index`), p3 (`seq_search`)
- 정리노트: `복습노트/1210/.pack/정리노트_1210_Search.md` 4절 (`#s1-indexed-search`)
- 보충: S12 p8 슬라이드 코드의 `i < INDEX_SIZE`는 마지막 구간에서 `index_list[INDEX_SIZE]` 범위 밖 접근을 일으키므로, 정리노트 4절 보충 안내에 따라 `i < INDEX_SIZE - 1`과 `i == INDEX_SIZE - 1`로 안전하게 보정하고 `seq_search` 루프를 같은 함수에 이어 표시한다.
