# 복습문제 11선 — 1130 수업 범위

이정원 교수님 기출 **2문항**, 다른 기출 **5문항**, 교과서 연습문제 **4문항**으로 1130 수업의 Dijkstra 최단 경로와 정렬(합병·퀵 정렬) 핵심을 묶었어요. 먼저 직접 풀어 보고, 막히면 힌트와 풀이를 차례로 열어 보세요.

> `복습문제_1130_Sorting.html`를 마크다운으로 옮겼어요. 원문, 힌트, 풀이는 접혀 있어요. 먼저 풀어 보고 펼쳐 보세요.

**목차**

- [A. 이정원 교수님 기출](#partA)
  - [P1. 세계 도시 간 최단 거리 구하기 (Dijkstra)](#p1)
  - [P2. 마을 지도에서 최단 경로와 거리 배열 구하기](#p2)
- [B. 다른 기출](#partB)
  - [P3. 5번째 정점 확정 직후의 distance 배열 구하기](#p3)
  - [P4. 방향 가중치 그래프의 Dijkstra 단계별 추적](#p4)
  - [P5. 인접 행렬로 그래프 그리기, Prim MST와 Dijkstra 비교](#p5)
  - [P6. 난수 배열 정렬 후 작은 소수부터 합이 50 미만 되게 더하기](#p6)
  - [P7. 난수 배열에서 5번째로 큰 소수 출력하기](#p7)
- [D. 교과서 연습문제](#partD)
  - [P8. 방향 그래프의 Dijkstra 단계별 found·distance 표 채우기](#p8)
  - [P9. 퀵 정렬 1차 partition 추적, 비교 횟수와 다음 재귀 호출](#p9)
  - [P10. quick_sort() 재귀 호출 추적 출력 추가하기](#p10)
  - [P11. merge_sort() 재귀 호출 추적 출력 추가하기](#p11)

<a id="partA"></a>

## A. 이정원 교수님 기출

<a id="p1"></a>

### P1. 세계 도시 간 최단 거리 구하기 (Dijkstra)

주어진 무방향 가중치 그래프에서 `Prague`에서 시작해 나머지 6개 도시에 도달하는 최단 거리를 Dijkstra 알고리즘으로 구해 보세요. (만약 `distance`가 같은 도시가 나오면 이름의 알파벳 순서대로 선택해요.)

![7개 도시 무방향 가중치 그래프: Prague, London, Helsinki, New York, Beijing, Tokyo, Jakarta와 11개 간선 거리](figures_1130/fig-p1-graph.svg)

*Prague에서 출발하는 7개 도시 무방향 가중치 그래프 (단위: km · 넓은 그림은 옆으로 스크롤해 보세요)*

1. (A) `Prague`로부터 집합 $S$에 포함된 장소들을 순서대로 열거해 보세요. (`{Prague, …}`)
2. (B) `Prague`로부터 구한 최종 `distance` 배열을 아래 표에 채워 보세요.

| Beijing | Helsinki | Tokyo | Helsinki | Jakarta | Newyork | London |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |

<details><summary>기출 원문 보기</summary>

2016 기말 8번 · 10점 · 이정원 교수님

"8. 다음 그래프에서 Prague에서 시작하여 6개의 모든 장소에 도달하는 최단거리를 Dijkstra's shortest paths algorithm을 이용하여 구하라 (만약 distance가 같은 장소가 나오면 이름 알파벳순서대로 선택한다.) (10 점)<br> 1) Prague로부터 포함된 장소들을 순서대로 열거하라.<br> {Prague,<br> 3) Prague로부터 구한 최종 distance array를 나타내어라.<br> (표 머리글: Beijing | Helsinki | Tokyo | Helsinki | Jakarta | Newyork | London — 시험지 인쇄에 Helsinki 칸이 두 번 들어감)<br> \[그림: 무방향 가중 그래프. Prague–Helsinki 1845km, Prague–London 1264km, Beijing–Tokyo 1303km, Helsinki–Tokyo 7815km, Beijing–New York 11550km, Beijing–Jakarta 4616km, Beijing–London 8132km, Tokyo–Jakarta 5782km, Tokyo–London 9566km, Tokyo–New York 10838km, London–New York 5567km\]"

</details>

<details><summary>힌트 보기</summary>

`Prague`에서 직접 연결된 `London`(1264)과 `Helsinki`(1845)부터 출발해요. 매 단계마다 아직 집합 $S$에 없는 도시 중 `distance`가 가장 작은 도시를 고르고, 그 도시를 거쳐 가는 누적 거리와 기존 값을 비교해 더 작을 때만 갱신해요.

</details>

<details><summary>풀이 보기</summary>

1. 시작 정점 `Prague`를 집합 $S$에 넣고, 직접 연결된 `London`(1264)과 `Helsinki`(1845)의 거리를 기록해요. 나머지 도시는 $\infty$로 시작해요.
2. 매 단계에서 $S$ 밖의 최소 `distance` 도시를 골라 인접 도시의 누적 거리를 갱신해요.

   | 단계 | 선택 도시 | Beijing | Helsinki | Tokyo | Jakarta | New York | London |
   |---|---|---|---|---|---|---|---|
   | 초기 | Prague (0) | $\infty$ | 1845 | $\infty$ | $\infty$ | $\infty$ | 1264 |
   | 1 | London (1264) | 9396 | 1845 | 10830 | $\infty$ | 6831 | 1264 |
   | 2 | Helsinki (1845) | 9396 | 1845 | 9660 | $\infty$ | 6831 | 1264 |
   | 3 | New York (6831) | 9396 | 1845 | 9660 | $\infty$ | 6831 | 1264 |
   | 4 | Beijing (9396) | 9396 | 1845 | 9660 | 14012 | 6831 | 1264 |
   | 5 | Tokyo (9660) | 9396 | 1845 | 9660 | 14012 | 6831 | 1264 |
   | 6 | Jakarta (14012) | 9396 | 1845 | 9660 | 14012 | 6831 | 1264 |
3. 핵심 갱신만 확인하면, 1단계 `London`을 거치며 `New York` $= 1264 + 5567 = 6831$, `Beijing` $= 1264 + 8132 = 9396$, `Tokyo` $= 1264 + 9566 = 10830$이 돼요.
4. 2단계 `Helsinki`에서 `Tokyo`가 $\min(10830,\ 1845 + 7815) = 9660$으로 줄어들어요. 4단계 `Beijing`에서 `Jakarta`가 $9396 + 4616 = 14012$로 갱신되고, 5단계 `Tokyo` 경유($9660 + 5782 = 15442$)는 더 크므로 유지돼요.
5. 표의 두 번째 `Helsinki` 칸은 시험지 인쇄 중복이므로 같은 값 1845가 들어가요.
6. 수업과의 연결: 1130 수업에서 다룬 Dijkstra 단계별 추적(S10 p31–34)처럼, 매 단계 최소 `distance` 정점을 집합 $S$에 확정하고 $\text{distance}[w] = \min(\text{distance}[w],\ \text{distance}[u] + \text{weight}[u][w])$로 누적 거리를 갱신하는 과정 그대로예요.

**정답:** (A) {Prague, London, Helsinki, New York, Beijing, Tokyo, Jakarta} / (B) Beijing 9396, Helsinki 1845, Tokyo 9660, Jakarta 14012, Newyork 6831, London 1264

</details>

---

<a id="p2"></a>

### P2. 마을 지도에서 최단 경로와 거리 배열 구하기

주어진 무방향 가중치 그래프에서 `Library`에서 시작해 나머지 8개 장소에 도달하는 최단 거리를 Dijkstra 알고리즘으로 구해 보세요. 최단 경로를 이루는 그래프 간선을 표시하고, `Library`로부터 구한 최종 `distance` 배열을 완성해 보세요.

![9개 장소 마을 무방향 가중치 그래프: Library, Inn, City Hall, Dry Cleaner, Brewery, Mayor's House, Bakery, McFane's Farm, Thomas Farm과 10개 간선](figures_1130/fig-p2-graph.svg)

*Library에서 출발하는 9개 장소 마을 지도 그래프 (단위: m · 넓은 그림은 옆으로 스크롤해 보세요)*

| City Hall | Inn | Dry Cleaner | Brewery | Mayor's House | McFane's Farm | Bakery | Thomas Farm |
|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |

<details><summary>기출 원문 보기</summary>

2015 7번 · 15점 · 이정원 교수님

"7. 다음 그래프에서 Library에서 시작하여 8개의 모든 장소에 도달하는 최단거리를 Dijkstra's shortest paths algorithm을 이용하여 구하라. (\*단, 최단경로를 그래프 edge에 색볼펜으로 표시하고, Library로부터 구한 최종 distance array를 나타내어라.) (15 점)<br> \[그림: 무방향 가중 그래프(장소 9개). 간선: Mayor's House-Brewery 10m, Mayor's House-Bakery 10m, Brewery-Inn 7m, Brewery-McFane's Farm 20m, Inn-Library 5m, Inn-Dry Cleaner 15m, Library-City Hall 18m, Dry Cleaner-City Hall 5m, Bakery-McFane's Farm 12m, McFane's Farm-Thomas' Farm 15m\]"

</details>

<details><summary>힌트 보기</summary>

`Library`에서 바로 갈 수 있는 `Inn`(5)과 `City Hall`(18)로 시작해요. `Dry Cleaner`는 `Inn`을 거친 20과 `City Hall`을 거친 23 중 더 짧은 쪽을 고르고, `McFane's Farm`과 `Bakery`는 둘 다 32가 돼요.

</details>

<details><summary>풀이 보기</summary>

1. `Library`를 집합 $S$에 넣고 매 단계 가장 가까운 정점을 확정하면서 최단 경로 간선을 함께 기록해요.

   | 단계 | 확정 정점 | 선택 간선 | City Hall | Inn | Dry Cleaner | Brewery | Mayor's House | McFane's Farm | Bakery | Thomas Farm |
   |---|---|---|---|---|---|---|---|---|---|---|
   | 초기 | Library (0) | - | 18 | 5 | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ |
   | 1 | Inn (5) | Library–Inn | 18 | 5 | 20 | 12 | $\infty$ | $\infty$ | $\infty$ | $\infty$ |
   | 2 | Brewery (12) | Inn–Brewery | 18 | 5 | 20 | 12 | 22 | 32 | $\infty$ | $\infty$ |
   | 3 | City Hall (18) | Library–City Hall | 18 | 5 | 20 | 12 | 22 | 32 | $\infty$ | $\infty$ |
   | 4 | Dry Cleaner (20) | Inn–Dry Cleaner | 18 | 5 | 20 | 12 | 22 | 32 | $\infty$ | $\infty$ |
   | 5 | Mayor's House (22) | Brewery–Mayor's House | 18 | 5 | 20 | 12 | 22 | 32 | 32 | $\infty$ |
   | 6 | Bakery (32) | Mayor's House–Bakery | 18 | 5 | 20 | 12 | 22 | 32 | 32 | $\infty$ |
   | 7 | McFane's Farm (32) | Brewery–McFane's Farm | 18 | 5 | 20 | 12 | 22 | 32 | 32 | 47 |
   | 8 | Thomas Farm (47) | McFane's Farm–Thomas Farm | 18 | 5 | 20 | 12 | 22 | 32 | 32 | 47 |
2. 3단계 `City Hall`(18)에서 `Dry Cleaner`로 가는 길은 $18 + 5 = 23$으로 기존 값 20(`Library–Inn–Dry Cleaner`)보다 크므로 바꾸지 않아요.
3. 6–7단계에서 `Bakery`(32)와 `McFane's Farm`(32)은 거리가 같아 어느 쪽을 먼저 확정해도 결과는 같아요. `Bakery`를 거쳐 `McFane's Farm`으로 가는 거리는 $32 + 12 = 44 \gt 32$이므로 기존 값 32를 유지해요.
4. 그래프 간선에 표시할 최단 경로 간선 8개는 `Library–Inn`, `Inn–Brewery`, `Library–City Hall`, `Inn–Dry Cleaner`, `Brewery–Mayor's House`, `Brewery–McFane's Farm`, `Mayor's House–Bakery`, `McFane's Farm–Thomas Farm`이에요.
5. 수업과의 연결: 1130 수업에서 `distance` 배열에는 거리만 남으므로 실제 경로를 복원하려면 어떤 간선을 타고 갱신됐는지 따로 기록해야 한다고 강조한 내용(S10 p33–34)과 이어져요.

**정답:** distance: City Hall 18, Inn 5, Dry Cleaner 20, Brewery 12, Mayor's House 22, McFane's Farm 32, Bakery 32, Thomas Farm 47 / 확정 순서: Library, Inn, Brewery, City Hall, Dry Cleaner, Mayor's House, Bakery·McFane's Farm(32 동률), Thomas Farm

</details>

---

<a id="partB"></a>

## B. 다른 기출

<a id="p3"></a>

### P3. 5번째 정점 확정 직후의 distance 배열 구하기

주어진 무방향 가중치 그래프에서 Dijkstra 알고리즘으로 정점 `A`에서 다른 모든 정점까지의 최단 경로 길이를 구해요. 최단 경로가 발견된 정점을 집합 $S$에 차례로 넣을 때, 1번째 정점부터 5번째 정점까지만 $S$에 추가한 직후(6번째 정점이 $S$에 들어가기 전)의 `distance` 배열을 구해 보세요.

![정점 A부터 G까지 7개 정점과 12개 가중치 간선을 가진 무방향 그래프](figures_1130/fig-p3-graph.svg)

*정점 A에서 출발하는 7개 정점 무방향 가중치 그래프*

| A | B | C | D | E | F |
|---|---|---|---|---|---|
| 0 |  |  |  |  |  |

<details><summary>기출 원문 보기</summary>

2019 기말 7번 · 5점 · 출제자 미상

"7. 다음은 가중치 그래프와 최단 경로 알고리즘 (Dijkstra's algorithm)을 가지고 정점 A에서 시작하여 다른 모든 정점들로 가는 최단경로 길이를 구하는 과정이다. 최단경로가 발견된 정점들을 집합 S에 추가할 때 1번째 정점부터 5번째로 최단 경로가 발견된 정점까지만 집합 S에 추가하고 그 때까지 계산된 distance 배열의 내용을 적으시오.<br> (다시 말하면 최단 경로가 발견된 6번째 정점이 집합 S에 추가되기 전의 distance 배열의 내용 작성) (5점)<br> \[그림: 무방향 가중치 그래프, 정점 A~G 7개. 간선(가중치): A-B 4, A-F 9, B-F 9, B-G 3, B-C 5, F-G 8, F-D 6, F-E 8, C-G 1, C-D 8, G-D 5, D-E 3\]"

</details>

<details><summary>힌트 보기</summary>

1번째 정점은 시작 정점 `A`예요. `G`는 표 칸에는 없지만 그래프의 정점이므로 집합 $S$에 들어가는 순서에 꼭 포함해야 해요. 5번째로 들어가는 정점 `F`의 인접 정점을 갱신한 직후에 멈춰 보세요.

</details>

<details><summary>풀이 보기</summary>

1. 1번째 확정: `A`(0) → $S = \{A\}$. `distance`: A=0, B=4, C=$\infty$, D=$\infty$, E=$\infty$, F=9, G=$\infty$.
2. 2번째 확정: `B`(4) → $S = \{A, B\}$. C는 $4 + 5 = 9$, G는 $4 + 3 = 7$, F는 $\min(9,\ 4 + 9) = 9$로 유지돼요.
3. 3번째 확정: `G`(7) → $S = \{A, B, G\}$. C는 $\min(9,\ 7 + 1) = 8$, D는 $7 + 5 = 12$, F는 $\min(9,\ 7 + 8) = 9$로 유지돼요.
4. 4번째 확정: `C`(8) → $S = \{A, B, G, C\}$. D는 $\min(12,\ 8 + 8) = 12$로 유지돼요.
5. 5번째 확정: `F`(9) → $S = \{A, B, G, C, F\}$. D는 $\min(12,\ 9 + 6) = 12$로 유지되고, E는 $9 + 8 = 17$로 갱신돼요. 여기서 6번째 정점 `D`(12)를 넣기 전에 멈춰요(`D`를 넣으면 E가 15로 줄어들지만, 아직 넣기 전이므로 17이에요).
6. 수업과의 연결: 1130 수업에서 배운 Dijkstra 갱신 공식(S10 p31–32)은 아직 $S$에 들어가지 않은 인접 정점의 누적 거리만 매 단계 갱신하므로, 어느 시점에 멈추느냐에 따라 미확정 정점의 `distance`가 달라져요.

**정답:** S = {A, B, G, C, F} / distance: A=0, B=4, C=8, D=12, E=17, F=9 (G=7)

</details>

---

<a id="p4"></a>

### P4. 방향 가중치 그래프의 Dijkstra 단계별 추적

주어진 방향 가중치 그래프에서 시작 정점 `0`(원문 표기 A)으로부터 다른 모든 정점으로 가는 최단 경로 길이를 Dijkstra 알고리즘으로 구해 보세요. 단계마다 최단 경로가 확정된 정점 집합 $S$(추가 순서 중요)와 `distance[]` 배열을 아래 표에 채워 보세요.

![정점 0부터 5까지의 방향 가중치 그래프와 11개 방향 간선](figures_1130/fig-p4-graph.svg)

*정점 0에서 출발하는 방향 가중치 그래프*

| 단계 | 집합 S | distance 배열 (0, 1, 2, 3, 4, 5) |
|---|---|---|
| 1 | {0, |  |
| 2 | {0, |  |
| 3 | {0, |  |
| 4 | {0, |  |
| 5 | {0, |  |
| 6 | {0, |  |

<details><summary>기출 원문 보기</summary>

2017 기말 5번 · 5점 · 출제자 미상

"5. 다음의 가중치 그래프를 가지고 최단 경로 알고리즘 (Dijkstra's algorithm)를 수행하여 정점 A에서 다른 모든 정점들로 가는 최단경로 길이를 구하시오. 즉, 시작 정점 A에서 최단경로가 발견된 정점들의 집합 S와 정점 A에서 다른 모든 정점들로의 최단경로길이를 저장하는 distance\[\]를 구하시오. 집합 S의 정점들이 구해지는 순서 중요. \[5 points\]<br> \[그림: 방향 가중치 그래프, 정점 0~5. 간선(시작→끝, 가중치): 0→1 50, 0→2 35, 0→3 10, 3→0 20, 1→2 10, 1→3 15, 3→4 15, 4→1 20, 4→2 35, 2→4 30, 4→5 3\]"

</details>

<details><summary>힌트 보기</summary>

방향 그래프이므로 화살표가 나가는 간선만 따라갈 수 있어요. 정점 `4`가 확정될 때 `4→1`(20)과 `4→5`(3) 간선을 통해 1번과 5번 정점의 거리가 갱신되는지 확인해 보세요.

</details>

<details><summary>풀이 보기</summary>

1. 정점 `0`에서 출발해 매 단계 $S$ 밖의 최소 `distance` 정점을 추가하고, 그 정점에서 나가는 방향 간선만 확인해요.

   | 단계 | S | distance 배열 (0, 1, 2, 3, 4, 5) | 갱신 내역 |
   |---|---|---|---|
   | 1 | {0} | 0, 50, 35, 10, $\infty$, $\infty$ | 초기화: 0→1(50), 0→2(35), 0→3(10) |
   | 2 | {0,3} | 0, 50, 35, 10, 25, $\infty$ | 3→4: $10 + 15 = 25$ |
   | 3 | {0,3,4} | 0, 45, 35, 10, 25, 28 | 4→1: $\min(50, 25+20)=45$, 4→5: $25+3=28$ |
   | 4 | {0,3,4,5} | 0, 45, 35, 10, 25, 28 | 5에서 나가는 간선 없음 |
   | 5 | {0,3,4,5,2} | 0, 45, 35, 10, 25, 28 | 2→4는 정점 4가 이미 확정 |
   | 6 | {0,3,4,5,2,1} | 0, 45, 35, 10, 25, 28 | 모든 정점 확정 완료 |
2. 3단계에서 `4→2`는 $25 + 35 = 60 \gt 35$이므로 `distance[2]`는 35로 유지돼요.
3. 최종 집합은 `{0,3,4,5,2,1}`이고, 최종 거리 배열은 `0, 45, 35, 10, 25, 28`이에요.
4. 수업과의 연결: 1130 수업 Dijkstra 의사코드(S10 p32–34)에서 한 번 $S$에 들어간 정점은 최단 거리가 확정되어 다시 바뀌지 않고, 미확정 인접 정점만 갱신한다는 원칙을 방향 그래프에 적용한 문제예요.

**정답:** 단계 1~6 S={0}→{0,3}→{0,3,4}→{0,3,4,5}→{0,3,4,5,2}→{0,3,4,5,2,1}, 최종 distance=\[0, 45, 35, 10, 25, 28\]

</details>

---

<a id="p5"></a>

### P5. 인접 행렬로 그래프 그리기, Prim MST와 Dijkstra 비교

아래는 6개의 정점(`A, B, C, D, E, F`)으로 구성된 가중치 그래프를 인접 행렬로 표현한 것이에요.

|   | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| A | 0 | 4 | $\infty$ | $\infty$ | $\infty$ | 9 |
| B | 4 | 0 | 8 | $\infty$ | $\infty$ | 11 |
| C | $\infty$ | 8 | 0 | 2 | $\infty$ | $\infty$ |
| D | $\infty$ | $\infty$ | 2 | 0 | 6 | 7 |
| E | $\infty$ | $\infty$ | $\infty$ | 6 | 0 | 1 |
| F | 9 | 11 | $\infty$ | 7 | 1 | 0 |

- (A) 위 인접 행렬이 나타내는 가중치 그래프를 그려 보세요.
- (B) (A)에서 구한 그래프에서 정점 `C`부터 시작하는 Prim 알고리즘으로 최소 비용 신장 트리(MST)를 구하고, 정점 `V`와 간선 `E`가 추가되는 순서대로 써 보세요.
- (C) (A)에서 구한 그래프에서 정점 `A`부터 시작하는 Dijkstra 알고리즘으로 집합 $S$(구해지는 순서 중요)와 `distance[]` 배열을 구해 보세요.

<details><summary>기출 원문 보기</summary>

2017 기말 4번 · 15점 · 김도희 교수님

"4. 아래는 6개의 정점들(A,B,C,D,E,F)로 구성된 가중치 그래프를 인접행렬로 표현한 것이다.<br> (a.) 위 인접행렬이 나타내는 가중치 그래프를 그리시오. \[5 points\]<br> (b.) 위의 (a)에서 구해진 가중치 그래프를 가지고 Prim's algorithm을 사용하여 Minimum spanning tree(MST)를 구하시오. 정점 C에서부터 시작하며, Prim's algorithm을 사용하여 Minimum spanning tree(MST)를 만들 때, 정점과 간선들이 추가되는 순서대로 쓰시오.\[5 points\]<br> V ={ } / E ={ }<br> (c.) 위의 (a)에서 구해진 가중치 그래프를 가지고 최단 경로 알고리즘 (Dijkstra's algorithm)를 수행하여 정점 A에서 다른 모든 정점들로 가는 최단경로 길이를 구하시오. 즉, 시작 정점 A에서 최단경로가 발견된 정점들의 집합 S와 정점 A에서 다른 모든 정점들로의 최단경로길이를 저장하는 distance\[\]를 구하시오. 집합 S의 정점들이 구해지는 순서 중요.\[5 points\]"

</details>

<details><summary>힌트 보기</summary>

인접 행렬이 대각선 기준 대칭이므로 무방향 그래프예요. (B) Prim은 현재 트리에서 바깥으로 나가는 단일 간선 가중치만 비교하고, (C) Dijkstra는 시작 정점 `A`로부터의 누적 거리를 비교해요.

</details>

<details><summary>풀이 보기</summary>

1. (A) 인접 행렬이 대칭이고 0과 $\infty$가 아닌 항목을 모으면 간선 8개짜리 무방향 가중치 그래프가 돼요: `A–B(4)`, `A–F(9)`, `B–C(8)`, `B–F(11)`, `C–D(2)`, `D–E(6)`, `D–F(7)`, `E–F(1)`.

   ![정점 A부터 F까지 6개 정점과 8개 가중치 간선을 가진 무방향 그래프](figures_1130/fig-p5-graph.svg)

   *인접 행렬에서 복원한 무방향 가중치 그래프 (간선 8개)*
2. (B) Prim(정점 `C` 시작): `C` → 간선 `(C,D)`(2)로 `D` → 간선 `(D,E)`(6)로 `E` → 간선 `(E,F)`(1)로 `F` → 간선 `(C,B)`(8)로 `B` → 간선 `(B,A)`(4)로 `A`. 따라서 `V = {C, D, E, F, B, A}`, `E = {(C,D), (D,E), (E,F), (C,B), (B,A)}`예요.
3. (C) Dijkstra(정점 `A` 시작): 초기 $S=\{A\}$, `A=0, B=4, F=9`.
4. `B`(4) 확정 → `C` $= 4+8=12$, `F`는 $\min(9, 4+11)=9$ 유지. 다음 `F`(9) 확정 → `E` $= 9+1=10$, `D` $= 9+7=16$.
5. `E`(10) 확정 → `D` $= \min(16, 10+6)=16$ 유지. 다음 `C`(12) 확정 → `D` $= \min(16, 12+2)=14$로 갱신! 마지막으로 `D`(14) 확정. 따라서 $S = \{A, B, F, E, C, D\}$, `A=0, B=4, C=12, D=14, E=10, F=9`예요.
6. 수업과의 연결: 1130 수업 도입부(S10 p29–30)에서 교수님이 "시험에 MST와 최단 경로를 반드시 함께 내는데 둘을 헷갈려 쓰면 안 된다"고 강조한 바로 그 비교를 한 문제에 담은 기출이에요.

**정답:** (A) 간선 8개 무방향 가중치 그래프 / (B) Prim(C 시작): V={C, D, E, F, B, A}, E={(C,D),(D,E),(E,F),(C,B),(B,A)} / (C) Dijkstra(A 시작): S={A, B, F, E, C, D}, distance: A=0, B=4, C=12, D=14, E=10, F=9

</details>

---

<a id="p6"></a>

### P6. 난수 배열 정렬 후 작은 소수부터 합이 50 미만 되게 더하기

다음 C 코드에서 배열 `list`에는 2에서 50 사이의 난수 50개가 저장돼요. 배열 `list`에서 가장 작은 소수(prime number)부터 차례로 더했을 때, 합이 50을 넘지 않는(`< 50`) 가장 큰 합을 구해 출력하도록 빈칸을 완성해 보세요.

```c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define MAX_SIZE 50
int main(){
    int i;
    int list[MAX_SIZE];
    /* 빈칸 */

    srand((unsigned)time(NULL));
    for (i = 0; i < MAX_SIZE i++)  list[i] = rand() % 49 + 2;
    /* 빈칸 */
}
```

<details><summary>기출 원문 보기</summary>

2017 기말 9번 · 8점 · 출제자 미상

"9. 다음의 코드에서 배열 list는 50개의 난수(2에서 50사이의 난수)들을 저장하고 있으며 배열 list에서 소수(prime number)들의 합을 구하는 문제. 구체적인 조건은 가장 작은 소수들부터 차례로 더하여 소수들의 합을 구하였을 경우에 그 합이 50(&lt;50)을 넘지 않는 가장 큰 합을 구하시오. \[8 points\]"

```c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define MAX_SIZE 50
int main(){
    int i;
    int list[MAX_SIZE];
    /* 빈칸 */

    srand((unsigned)time(NULL));
    for (i = 0; i < MAX_SIZE i++)  list[i] = rand() % 49 + 2;
    /* 빈칸 */
}
```

</details>

<details><summary>힌트 보기</summary>

먼저 배열을 오름차순으로 정렬(선택 정렬 등)해 두면 가장 작은 수부터 차례로 검사할 수 있어요. 각 원소가 소수인지 `prime_flag`로 판별한 뒤, `sum + list[i] < 50`일 때만 `sum`에 더해요.

</details>

<details><summary>풀이 보기</summary>

1. 첫 번째 빈칸에는 반복·교환·누적·소수 판별에 쓸 변수 `int j, smaller, temp, sum = 0, prime_flag;`를 선언해요.
2. 두 번째 빈칸 앞부분에서는 선택 정렬로 `list`를 오름차순 정렬해요. 각 위치 `i`마다 뒤쪽 최솟값 인덱스 `smaller`를 찾아 `list[i]`와 교환해요.
3. 정렬된 배열을 앞에서부터 순회하며 `2`부터 `list[i] - 1`까지 나누어떨어지는 수가 없으면 소수(`prime_flag == 1`)로 판별해요. (`rand() % 49 + 2`이므로 모든 원소는 2 이상이에요.)
4. 소수일 때 `sum + list[i] < 50` 조건을 만족하면 `sum = sum + list[i];`로 누적하고, 반복이 끝나면 `sum`을 출력해요.
5. 완성 코드는 다음과 같아요(원문 `for` 문에 빠진 세미콜론은 실제 컴파일 시 `i < MAX_SIZE;`로 고쳐야 해요).

   ```c
   int j, smaller, temp, sum = 0, prime_flag;

   /* 오름차순 선택 정렬 */
   for (i = 0; i < MAX_SIZE - 1; i++) {
       smaller = i;
       for (j = i + 1; j < MAX_SIZE; j++)
           if (list[j] < list[smaller]) smaller = j;
       temp = list[i];
       list[i] = list[smaller];
       list[smaller] = temp;
   }

   /* 작은 수부터 소수 판별 후 합이 50 미만일 때만 누적 */
   for (i = 0; i < MAX_SIZE; i++) {
       prime_flag = 1;
       for (j = 2; j < list[i]; j++)
           if (list[i] % j == 0) { prime_flag = 0; break; }
       if (prime_flag == 1)
           if (sum + list[i] < 50) sum = sum + list[i];
   }
   printf("sum:%d\n", sum);
   return 0;
   ```
6. 수업과의 연결: 1130 수업(S9 p1–5)에서 "입력 크기가 작을 때는 단순한 $O(n^2)$ 정렬이 구현이 간단하고 충분하며, 데이터를 미리 정렬해 두면 후속 처리가 쉬워진다"고 설명한 내용과 맞닿아 있어요.

**정답:** 오름차순 정렬(선택 정렬 등) 후 list\[i\]가 소수일 때마다 sum + list\[i\] &lt; 50이면 누적하고 sum을 출력한다.

</details>

---

<a id="p7"></a>

### P7. 난수 배열에서 5번째로 큰 소수 출력하기

다음 C 코드에서 배열 `list`에는 1에서 10000 사이의 난수 100개가 저장돼요. 배열 `list`에서 5번째로 큰 소수를 찾아 출력하는 프로그램을 완성해 보세요. (소수는 약수가 1과 자기 자신뿐인 2 이상의 자연수예요. 예: 2, 3, 5, 7, …)

```c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define MAX_SIZE 100
int main() {
    int i;
    int list[MAX_SIZE];

    srand( (unsigned)time(NULL) );
    for (i = 0; i<MAX_SIZE; i++)  list[i] = rand() % 10000+1;

    return 0;
}
```

<details><summary>기출 원문 보기</summary>

2017 기말 8번 · 8점 · 김도희 교수님

"8. 다음의 코드에서는 배열 list는 100개의 난수들을 저장하고 있으며 배열 list에서 5번째로 큰 소수를 출력하는 프로그램을 작성하시오. 소수는 약수가 1과 자기 자신인 수. (예: 2, 3, 5, 7,..) \[8 points\]"

```c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define MAX_SIZE 100
int main() {
int i;
int list[MAX_SIZE];

srand( (unsigned)time(NULL) );
for (i = 0; i<MAX_SIZE; i++)  list[i] = rand() % 10000+1;

return 0;
}
```

</details>

<details><summary>힌트 보기</summary>

배열을 내림차순으로 정렬하면 큰 수부터 차례로 소수인지 확인할 수 있어요. `rand() % 10000 + 1`은 `1`이 나올 수 있으므로 `list[i] >= 2` 조건으로 1을 제외하고, `prime_count == 5`가 되는 순간 출력하고 반복을 멈춰요.

</details>

<details><summary>풀이 보기</summary>

1. `int list[MAX_SIZE];` 아래에 `int j, most, temp, prime_flag, prime_count = 0;`를 선언해요.
2. 난수를 채운 뒤 선택 정렬로 `list`를 내림차순 정렬해요. 각 위치 `i`에서 최댓값 인덱스 `most`를 찾아 `list[i]`와 교환해요.
3. 인덱스 `0`부터 순회하며 `prime_flag = (list[i] >= 2);`로 초기화해 1을 걸러내고, `j * j <= list[i]` 범위에서 약수가 나오면 `prime_flag = 0; break;`로 소수가 아님을 표시해요.
4. 소수일 때마다 `prime_count++`를 하고, `prime_count == 5`이면 `list[i]`를 출력하고 `break;`로 종료해요.
5. 완성 본문 코드는 다음과 같아요(`for` 난수 생성 뒤, `return 0;` 앞에 삽입해요).

   ```c
   int j, most, temp, prime_flag, prime_count = 0;

   /* 내림차순 선택 정렬 */
   for (i = 0; i < MAX_SIZE - 1; i++) {
       most = i;
       for (j = i + 1; j < MAX_SIZE; j++)
           if (list[j] > list[most]) most = j;
       temp = list[i];
       list[i] = list[most];
       list[most] = temp;
   }

   /* 큰 수부터 소수를 세어 5번째에서 출력 */
   for (i = 0; i < MAX_SIZE; i++) {
       prime_flag = (list[i] >= 2);
       for (j = 2; j * j <= list[i]; j++)
           if (list[i] % j == 0) { prime_flag = 0; break; }
       if (prime_flag) prime_count++;
       if (prime_count == 5) {
           printf("5번째 큰 소수:%d\n", list[i]);
           break;
       }
   }
   ```
6. 수업과의 연결: 1130 수업(S9 p1–5)에서 다룬 것처럼, 100개 규모의 작은 배열에서는 단순한 $O(n^2)$ 정렬로 내림차순 정렬해 두면 상위 5번째 조건 원소를 한 번의 순회로 바로 찾을 수 있어요.

**정답:** 내림차순 정렬 후 2 이상인 소수만 세어 prime_count == 5일 때 list\[i\]를 출력하고 종료한다.

</details>

---

<a id="partD"></a>

## D. 교과서 연습문제

<a id="p8"></a>

### P8. 방향 그래프의 Dijkstra 단계별 found·distance 표 채우기

주어진 방향 그래프에서 정점 `0`부터 다른 모든 정점까지의 최단 경로 길이를 구해 보세요. 주어진 표에 각 단계에서의 `distance` 배열 값과 선택된 정점, `found` 배열을 차례로 나타내 보세요.

![단계별 선택 정점과 found·distance 배열](figures_1130/review-fig-1.svg)

*단계별 선택 정점과 found·distance 배열 · 넓은 그림은 옆으로 스크롤해 보세요.*

![원문의 그래프](figures_1130/review-fig-2.svg)

*원문의 그래프 · 넓은 그림은 옆으로 스크롤해 보세요.*

<details><summary>교과서 원문 보기</summary>

11장 그래프 II · 5번 · 438–439쪽

다음의 방향그래프에서 정점 0에서 다른 모든 정점까지의 최단경로의 길이를 구하여라. 본문에서와 같이 다음의 표에 각 단계에서의 distance 배열의 값과 선택된 정점들을 나타내어라.

![단계별 선택 정점과 found·distance 배열](figures_1130/review-fig-3.svg)

*단계별 선택 정점과 found·distance 배열 · 넓은 그림은 옆으로 스크롤해 보세요.*

![원문의 그래프](figures_1130/review-fig-4.svg)

*원문의 그래프 · 넓은 그림은 옆으로 스크롤해 보세요.*

</details>

<details><summary>힌트 보기</summary>

방향 그래프이므로 화살표 방향과 가중치를 꼼꼼히 봐야 해요. 특히 간선 `0→2`는 45이고, 정점 `5`는 `5→4` 방향으로만 연결되어 있어 정점 `0`에서 들어갈 수 없어요.

</details>

<details><summary>풀이 보기</summary>

1. 정점 `0`에서 출발해 매 단계 `found`가 거짓(F)인 정점 중 `distance`가 가장 작은 정점을 선택해요.

   | 단계 | 선택 정점 | found 배열 (0..5) | distance 배열 (0..5) |
   |---|---|---|---|
   | 1 | 0 | \[T, F, F, F, F, F\] | \[0, 50, 45, 10, $\infty$, $\infty$\] |
   | 2 | 3 | \[T, F, F, T, F, F\] | \[0, 50, 45, 10, 25, $\infty$\] |
   | 3 | 4 | \[T, F, F, T, T, F\] | \[0, 45, 45, 10, 25, $\infty$\] |
   | 4 | 1 | \[T, T, F, T, T, F\] | \[0, 45, 45, 10, 25, $\infty$\] |
   | 5 | 2 | \[T, T, T, T, T, F\] | \[0, 45, 45, 10, 25, $\infty$\] |
2. 2단계에서 `3`(10)이 선택되며 `3→4`로 `distance[4]` $= 10 + 15 = 25$가 돼요. 3단계에서 `4`(25)가 선택되며 `4→1`로 `distance[1]` $= \min(50,\ 25 + 20) = 45$로 갱신되고, `4→2`는 $25 + 35 = 60 \gt 45$라 유지돼요.
3. 4단계에서 정점 `1`과 `2`가 모두 45로 같아 번호가 작은 `1`을 먼저 선택하고, 다음 단계에 `2`를 선택해요. 도달 가능한 정점의 선택 순서는 `0, 3, 4, 1, 2`이고, 거리는 `0, 45, 45, 10, 25`예요.
4. 정점 `5`는 `5→4` 단방향 간선만 있고 `5`로 들어오는 간선이 전혀 없으므로 끝까지 `distance[5]` $= \infty$로 남아요.
5. 수업과의 연결: 1130 수업 Dijkstra 단계별 추적(S10 p29–34)에서 직접 경로가 없는 정점은 무한대(`INF`)로 두고, 도달할 수 없는 방향 정점은 끝까지 갱신되지 않는다는 점을 확인하는 문제예요.

**정답:** 선택 순서: 0, 3, 4, 1, 2 (정점 5는 5→4 단방향 간선만 있어 도달 불가) / 최종 distance: \[0, 45, 45, 10, 25, ∞\]

</details>

---

<a id="p9"></a>

### P9. 퀵 정렬 1차 partition 추적, 비교 횟수와 다음 재귀 호출

퀵 정렬을 이용해 주어진 정수 배열을 정렬하려고 해요. 가장 왼쪽 원소(`list[0] = 5`)를 피벗으로 삼는 수업의 `partition` 함수 기준으로 아래 물음에 답해 보세요.

![원문의 배열과 포인터](figures_1130/review-fig-5.svg)

*원문의 배열과 포인터 · 넓은 그림은 옆으로 스크롤해 보세요.*

- (A) 첫 번째 분할이 끝난 후의 배열 내용을 나타내 보세요.
- (B) 이 첫 번째 분할에서 몇 번의 비교 연산이 수행되었는지 구해 보세요.
- (C) 분할이 이루어지면 피봇값은 피봇값보다 작은 서브배열과 큰 서브배열의 중간에 놓여요. 이 피봇값의 위치는 다음 단계에서 변경될까요, 되지 않을까요? 이유도 함께 적어 보세요.
- (D) 첫 번째 분할 다음에 호출되는 순환 호출들은 무엇인지 적어 보세요.

<details><summary>교과서 원문 보기</summary>

12장 정렬 · 11번 · 492쪽

퀵정렬을 이용하여 다음의 정수 배열을 정렬하고자 한다.

![원문의 배열과 포인터](figures_1130/review-fig-6.svg)

*원문의 배열과 포인터 · 넓은 그림은 옆으로 스크롤해 보세요.*

(a)

첫 번째 분할이 끝난 후의 배열의 내용을 나타내라.

(b)

이 첫 번째 분할에서 몇 번의 비교연산이 수행되었는가?

(c)

분할이 이루어지면 피봇값은, 피봇값보다 더 작은 서브배열과 피봇값보다 더 큰 서브배열, 2개의 서브배열의 중간에 위치하게 된다. 이 피봇값의 위치는 다음 단계가 진행되었을 때 변경이 되는가 아니면 되지 않는가? 그 이유는?

(d)

첫 번째 분할 다음에 호출되는 순환호출들은 무엇인가?

</details>

<details><summary>힌트 보기</summary>

`low`는 `list[low] < pivot`일 때만 통과하고, `high`는 `list[high] > pivot`일 때만 통과해요. 그래서 피벗과 같은 값 `5`를 만나면 멈춰요. `low`와 `high`가 교차하면 `list[left]`와 `list[high]`를 교환해요.

</details>

<details><summary>풀이 보기</summary>

1. 초기 상태: `[5, 7, 4, 9, 8, 5, 6, 3]`, `pivot = 5`, `low = 0`, `high = 8`에서 시작해요.
2. 1회전: `low`→1(`7 < 5` 거짓, 비교 1), `high`→7(`3 > 5` 거짓, 비교 2). `low < high`이므로 `7 ↔ 3` 교환 → `[5, 3, 4, 9, 8, 5, 6, 7]`.
3. 2회전: `low`→2(`4 < 5` 참, 비교 3)→3(`9 < 5` 거짓, 비교 4), `high`→6(`6 > 5` 참, 비교 5)→5(`5 > 5` 거짓, 비교 6). `low < high`이므로 `9 ↔ 5` 교환 → `[5, 3, 4, 5, 8, 9, 6, 7]`.
4. 3회전: `low`→4(`8 < 5` 거짓, 비교 7), `high`→4(`8 > 5` 참, 비교 8)→3(`5 > 5` 거짓, 비교 9). `low(4) > high(3)`으로 교차해 루프를 빠져나와요.
5. (A) 마지막으로 `list[0]`(5)과 `list[3]`(5)을 교환해요. 결과 배열은 `[5, 3, 4, 5, 8, 9, 6, 7]`이고, 피벗 5가 인덱스 3(`q = 3`)에 확정돼요.
6. (B) S9 p26 `partition`의 `list[low] < pivot`과 `list[high] > pivot` 비교를 모두 세면 총 `9번`이에요.
7. (C) 변경되지 않아요. 피벗은 이미 최종 정렬 자리에 확정됐고, 다음 재귀 호출에서 인덱스 `q = 3`을 제외하고 양쪽 부분 배열만 정렬하기 때문이에요.
8. (D) `q = 3`이므로 다음 순환 호출은 `quick_sort(list, 0, 2)`와 `quick_sort(list, 4, 7)`이에요.
9. 수업과의 연결: 1130 수업(S9 p24–26)에서 `partition`의 `do-while` 조건과 교차 후 `SWAP(list[left], list[high], temp)`, 그리고 `quick_sort(list, left, q-1)`·`quick_sort(list, q+1, right)`로 피벗을 빼고 재귀 호출하는 구조를 그대로 확인하는 문제예요.

**정답:** (A) \[5, 3, 4, 5, 8, 9, 6, 7\] (피벗 5가 인덱스 3에 확정) / (B) 9번(S9 p26 partition 기준) / (C) 변경되지 않는다(이후 재귀 호출에서 인덱스 3을 제외) / (D) quick_sort(list, 0, 2)와 quick_sort(list, 4, 7)

</details>

---

<a id="p10"></a>

### P10. quick_sort() 재귀 호출 추적 출력 추가하기

재귀 호출을 추적하기 위해 `quick_sort()` 함수가 호출될 때마다 아래와 같이 함수 이름과 인수의 값을 화면에 출력하도록 코드를 작성해 보세요.

```
quick_sort(0,99)
quick_sort(0,50)
quick_sort(0,25)
....
quick_sort(0,1)
...
```

<details><summary>교과서 원문 보기</summary>

12장 정렬 · 17번 · PDF 4쪽

재귀 호출을 추적하기 위하여 quick_sort() 함수가 호출될 때마다 함수 이름과 인수의 값을 화면에 출력하라.

```
quick_sort(0,99)
quick_sort(0,50)
quick_sort(0,25)
....
quick_sort(0,1)
...
```

</details>

<details><summary>힌트 보기</summary>

`quick_sort(int list[], int left, int right)` 진입 직후에 `printf` 한 줄을 넣으면 호출될 때마다 현재 구간 `(left, right)`를 순서대로 볼 수 있어요.

</details>

<details><summary>풀이 보기</summary>

1. `quick_sort()` 함수의 첫 줄에 `printf("quick_sort(%d,%d)\n", left, right);`를 추가하면 함수가 호출될 때마다 `left`와 `right` 범위가 출력돼요. (원소가 2개 이상인 유효 구간만 보고 싶으면 `if (left < right)` 블록 바로 안쪽에 넣어도 돼요.)
2. 전체 `quick_sort()` 함수는 다음과 같아요.

   ```c
   void quick_sort(int list[], int left, int right)
   {
       printf("quick_sort(%d,%d)\n", left, right);
       if (left < right) {
           int q = partition(list, left, right);
           quick_sort(list, left, q - 1);
           quick_sort(list, q + 1, right);
       }
   }
   ```
3. 수업 예제 배열 `[5, 3, 8, 4, 9, 1, 6, 2, 7]`로 실행하면 `quick_sort(0,8)` → `quick_sort(0,3)` → `quick_sort(0,-1)` → `quick_sort(1,3)` → … 순서로 왼쪽 부분 배열을 먼저 바닥까지 내려간 뒤 오른쪽 부분 배열로 넘어가는 호출 흐름을 확인할 수 있어요.
4. 수업과의 연결: 1130 수업(S9 p24, p27)에서 다룬 `quick_sort`의 재귀 호출 구조와, 왼쪽 부분 리스트 `[1, 3, 2, 4]`를 바닥까지 쪼갠 뒤 오른쪽 `[9, 6, 8, 7]`으로 넘어가는 추적 순서를 코드로 직접 확인하는 문제예요.

**정답:** quick_sort() 함수 첫 줄(또는 if(left &lt; right) 내부)에 printf("quick_sort(%d,%d)\n", left, right);를 추가해 호출될 때마다 범위를 출력한다.

</details>

---

<a id="p11"></a>

### P11. merge_sort() 재귀 호출 추적 출력 추가하기

합병 정렬에서의 재귀 호출을 추적하기 위해 함수 `merge_sort`가 호출될 때마다 함수 이름과 인수의 값을 화면에 출력하도록 변경해 보고, 예측한 순서대로 출력되는지 확인해 보세요.

<details><summary>교과서 원문 보기</summary>

12장 정렬 · 19번 · PDF 4쪽

합병 정렬에서의 재귀 호출을 추적하기 위하여 함수 merge_sort가 호출되면 함수 이름과 인수의 값을 화면에 출력하게 변경하여보라. 예측한 것처럼 출력되는지를 확인하라.

</details>

<details><summary>힌트 보기</summary>

`merge_sort(int list[], int left, int right)`의 첫 줄에 `printf`를 넣어요. 절반씩 쪼개며 왼쪽 부분 배열부터 바닥(`left == right`)까지 내려간 뒤 오른쪽 부분 배열을 호출하는 순서로 찍혀요.

</details>

<details><summary>풀이 보기</summary>

1. `merge_sort()` 함수의 첫 줄에 `printf("merge_sort(%d,%d)\n", left, right);`를 추가해 호출될 때마다 현재 구간 `(left, right)`를 출력해요.
2. 전체 `merge_sort()` 함수는 다음과 같아요.

   ```c
   void merge_sort(int list[], int left, int right)
   {
       printf("merge_sort(%d,%d)\n", left, right);
       if (left < right) {
           int mid = (left + right) / 2;
           merge_sort(list, left, mid);
           merge_sort(list, mid + 1, right);
           merge(list, left, mid, right);
       }
   }
   ```
3. 원소 8개짜리 배열(`0..7`)로 실행하면 `merge_sort(0,7)` → `merge_sort(0,3)` → `merge_sort(0,1)` → `merge_sort(0,0)` → `merge_sort(1,1)` → `merge_sort(2,3)` → … 순서로 출력돼요. 먼저 왼쪽 절반을 원소 1개 바닥(`left == right`)까지 깊이 내려간 뒤, 오른쪽 절반을 호출하고 올라오면서 `merge()`를 수행해요.
4. 수업과의 연결: 1130 수업(S9 p16–19)에서 8개 → 4개 → 2개 → 1개(바닥)까지 균등 분할해 내려간 뒤 올라오며 합병한다고 설명한 분할 정복·순환 호출 순서를 코드로 검증하는 문제예요.

**정답:** merge_sort() 함수 첫 줄에 printf("merge_sort(%d,%d)\n", left, right);를 추가해 왼쪽 부분 배열부터 바닥(left == right)까지 내려간 뒤 오른쪽 부분 배열을 재귀 호출하는 순서를 출력한다.

</details>

---

출처: 자료구조및알고리즘(이해) 기출 — 2016 기말(이정원), 2015 미상(이정원), 2019 기말(출제자 미상), 2017 기말(출제자 미상), 2017 기말(김도희) 및 교과서 11장 5번·12장 11·17·19번. 풀이는 자체 작성이며 답은 Python 시뮬레이션과 C11 컴파일 실행으로 검증했습니다.
