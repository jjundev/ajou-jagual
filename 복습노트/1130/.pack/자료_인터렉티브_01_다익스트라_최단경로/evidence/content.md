# 내용 검토 · 1130 Dijkstra 최단 경로와 거리 갱신

1. **강의 원문 대조 (`Software_10_Graph.pdf` p29–34, `정리노트_1130_Sorting.md` `s0-sp-vs-mst`·`s0-dijkstra-rule`·`s0-dijkstra-trace`)**:
   - p29 7정점 12간선 가중치 인접 행렬(`0..6`)을 그대로 반영했다(`weight[0][1]=7, weight[0][4]=3, weight[0][5]=10, weight[1][2]=4, weight[1][3]=10, weight[1][4]=2, weight[1][5]=6, weight[2][3]=2, weight[3][4]=11, weight[3][5]=9, weight[3][6]=4, weight[4][6]=5`).
   - p32 의사코드의 "S에 있는 각 정점 z" 오타는 정리노트 정정(`s0-dijkstra-rule`)과 동일하게 미확정 정점(`!found[z]`)으로 바로잡았고 보충 사실을 `source.json`과 `provenance`에 명시했다.
2. **단계별 동작·읽기·쓰기 대조**:
   - 기본 사례(`시작 정점 0`): 초기화 `S={0}, distance=[0, 7, ∞, ∞, 3, 10, ∞]` 후 확정 순서는 `0 → 4(3) → 1(5) → 6(8) → 2(9) → 5(10) → 3(11)`이며 최종 `distance = [0, 5, 9, 11, 3, 10, 8]`로 p33–34 추적과 일치한다.
   - 1단계(`u=4`): `distance[1]`은 `min(7, 3+2)=5`, `distance[3]`은 `min(∞, 3+11)=14`, `distance[6]`은 `min(∞, 3+5)=8`로 갱신된다.
   - 2단계(`u=1`): `distance[2]`는 `min(∞, 5+4)=9`로 갱신되고, `distance[3]`(`5+10=15 >= 14`)과 `distance[5]`(`5+6=11 >= 10`)는 유지된다(수업 말실수 정정과 일치).
   - 3단계(`u=6`): `distance[3]`이 `14 → 12`, 4단계(`u=2`): `distance[3]`이 `12 → 11`로 순차 갱신된다.
   - `start4`, `start2` 사례에서도 모든 `distance[u]` 읽기, `cand` 계산, `distance[z]` 비교 및 갱신·유지 이벤트가 C11 실행과 정확히 일치함을 확인했다.
