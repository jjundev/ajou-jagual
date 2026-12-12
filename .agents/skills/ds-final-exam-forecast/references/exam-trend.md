# 기말고사 출제 경향 및 모의고사 편성 기준

## 1. 확인된 출제 경향 (근거: `STT/1210 자구알.md` + `2016-final-ljw`)
- **시험 범위**: 큐(Queue) 다음부터 12장 탐색(Searching)까지 — 트리(Tree), 힙(Heap), 그래프(Graph), 정렬(Sorting), 해싱(Hashing, 11장·`1207`), 탐색(Searching, 12장·`1210`).
- **실제 풀이 시간**: 수업 시간 1시간 10분 중 정리·배포 약 10분 제외 → **실제 약 60분**.
- **코딩 문제 없음**: 제한 시간 특성상 직접 코드를 작성하는 문제는 제외하고, 이론 이해와 **직접 손 풀이·추적·설계** 중심으로 직관적으로 풀 수 있게 출제.
- **1번 문항 형식**: 중간고사 1번과 유사한 단답·선택형 **6소문항, 총 18점**(각 3점). 줄줄이 길게 서술하는 문제는 거의 없음.
- **12장 탐색 출제 확정**: 12장에서 **2문항** 출제, 그중 **AVL 트리**는 강의 개설 이래 최초 출제 확정(밸런스 팩터 계산, 최인접 불균형 조상 식별, LL·RR·LR·RL 회전, 특히 조상이 멀리 떨어진 복합 회전 강조).
- **답안 작성**: 별도 추가 답안지 없이 답안지 작성 + 연습 공간은 시험지 뒷면(백지) 활용.

## 2. 표준 7문항 · 100점 블루프린트 및 회차별 교차 출제 풀

이전 회차(`v1..v(N-1)`)에서 이미 출제한 세부 알고리즘을 피해서 아래 풀에서 교차 선택한다.

| 문항 | 기본 배점 | 단원 | 교차 출제 후보 풀 (`복습노트/1029~1210`) |
|---|---:|---|---|
| **P1** | 18점 | 전 범위 (6소문항×3점) | 매 회차 필수: 6개 단원에서 서로 다른 개념/공식/복잡도/성질 단답·선택 출제 |
| **P2** | 14점 | 트리 & 힙 (`1029`~`1112`) | ① BST+MaxHeap 구축·순회·삭제(v1) ② 수식 트리(Expression Tree)·전위/중위/후위 순회 복원 ③ 허프만 코딩(Huffman Tree) 구축·비트 수 계산 ④ MinHeap·우선순위 큐 응용 |
| **P3** | 14점 | 그래프 (`1116`~`1123`) | ① DFS/BFS + Dijkstra(v1) ② Kruskal & Prim MST 구축·가중치 합 비교 ③ 위상 정렬(Topological Sort) 및 진입 차수 추적 ④ Floyd-Warshall 최단경로 행렬 갱신 |
| **P4** | 14점 | 정렬 (`1126`~`1203`) | ① Quick Sort 분할 추적 + 최악 조건(v1) ② Merge Sort 분할·합병 단계 추적 + 공간 복잡도 ③ Heap Sort(또는 Shell/Insertion/Selection) 패스별 추적 + 안정성 비교 ④ Radix Sort(기수 정렬) 자릿수별 버킷 추적 |
| **P5** | 12점 | 해싱 (`1207`, `--no-hash` 시 제외) | ① 선형 조사 vs 이중 해싱(v1) ② 이차 조사(Quadratic Probing) vs 체이닝(Chaining) 탐색·충돌 비교 ③ 제산/폴딩/중간제곱 해시 함수 + 적재 밀도 변화 분석 |
| **P6** | 14점 | 12장 탐색 #1 (`1210`) | ① 이진 탐색 vs 보간 탐색 + 편향 분포(v1) ② 색인 순차 탐색(Indexed Sequential Search) 인덱스 테이블 설계·비교 횟수 ③ 개선된 순차 탐색(보초법 `seq_search2`) 추적 및 BST vs 이진 탐색 동적 삽입 비교 |
| **P7** | 14점 | 12장 탐색 #2 (**매 회차 AVL 필수**) | ① 7~8개 키 순차 삽입으로 LL·RR·LR·RL 회전(먼 조상 복합 회전 포함) ② 기존 AVL 트리에 2~3개 키 연속 삽입 시 깨지는 조상·BF 변화·회전 후 트리 작성 |

`--no-hash` 지정 시: P5(12점)를 제외하고 P2~P4, P6~P7에 2~3점씩 재분배해 총 6문항 100점으로 맞춘다.

## 3. 기존 파이프라인 호환 필수 제약 (세션 검증 교훈)
1. **원고 파일명**: `복습문제_1029-1210_FinalMockVN.json` (`review_input.py:31` 정규식 필수).
2. **카드 속성**: `data-source="lecture-mock-final-vN-pK"`, `data-source-kind="lecture-code"`.
3. **출제 근거 블록**: 모든 카드에 `<details class="original"><summary>출제 근거 보기</summary><p>...</p></details>` 필수(누락 시 `mpe_cli.py extract`가 `missing or ambiguous original` 오류 발생). 내부에 `(a)`/`(b)` 목록 금지.
4. **금지 표기**: 원문자(`①-⑳`) 금지, 소문항에 `<ol>` 대신 `<ul><li>(a) ...</li></ul>` 사용(`duplicate indexing in PDF` 방지).
5. **표 셀 수식 공백**: `<th> $h_1(k)$ </th>`, `<td> $x$ </td>`처럼 셀 경계 `$`가 붙어 `$$`로 오인되지 않도록 공백 유지.
6. **루트 산출물**: `review_pdf.py publish` 직후 `-답안.pdf`를 삭제해 루트에 `-문제.pdf`와 `문제설명_*.html` 2개만 남긴다.
7. **추적형 문항 인터랙티브 위젯 편성 규격**: BST·AVL·수식 트리·힙·허프만·그래프(DFS/BFS/MST/최단경로/위상정렬)·정렬·해싱(조사/체이닝)·탐색 단계 추적 문항은 `.agents/skills/ds-problem-explain/references/widgets.md`에 따라 선언적 인터랙티브 위젯(`widgets/<id>.json` + `<div class="widget-slot" data-widget-id="<id>"></div>`)으로 편성한다.
   - 트리 구성/복원 문항(BST·AVL·수식 트리·힙·허프만·MST)도 별도의 정적 완성 트리 `<figure><svg>`를 중복 배치하지 않고 위젯(`bst-trace`·`heap-trace`·`huffman-trace`·`graph-trace`)으로 일원화한다(`mpe_widgets.py`가 `.widget-static` 정적 스냅샷을 자동 생성하며, 마지막 스텝이 최종 완성 트리를 나타낸다).
   - 유형별 표기 관례: AVL은 노드 `sub`에 `BF`, 힙은 1-based 배열+트리 동시 표시, 허프만은 `pool`+`0`/`1` 간선, 수식 트리는 `bst-trace`의 `queue`(후위 토큰)+연산자 결합·`sub`(중간 계산값), 그래프/MST/위상정렬은 `graph-trace`의 간선 강조·`rows` 상태 표를 사용한다.
   - `forecast_helper.py browser-check`는 기본적으로 `--min-widgets 1`을 강제해 위젯 누락 발행을 차단한다.
