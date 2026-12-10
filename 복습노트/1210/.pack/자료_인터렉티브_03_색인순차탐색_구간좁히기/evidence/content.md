# 내용 검토 · 색인 순차 탐색의 구간 결정

- 강의록 `Software_12_Search.pdf` p7–8의 색인 순차 탐색(`search_index`)과 p3의 `seq_search`, 1210 정리노트 4절(`#s1-indexed-search`)을 대조했다.
- 주 자료 테이블은 수업 중 정정한 `[3, 9, 15, 22, 31, 55, 67, 88, 89, 91]`, 인덱스 테이블은 `[(0, 3), (3, 22), (6, 67)]`이다.
- S12 p8 슬라이드 원문의 `i < INDEX_SIZE`는 마지막 구간에서 `index_list[INDEX_SIZE]` 범위 밖 접근이 발생하므로, 정리노트 4절 보충 안내에 따라 `i < INDEX_SIZE - 1`과 `if (i == INDEX_SIZE - 1)`로 안전하게 보정했음을 `provenance.adjustments`와 `brief.md`에 명시했다.
- 네 사례(`key = 55, 88, 1, 40`)의 범위 판정, `low`/`high` 계산, 구간 내 순차 비교 순서와 반환값이 C 의미와 정확히 일치한다.
