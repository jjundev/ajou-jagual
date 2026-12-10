# 선언적 인터랙티브 위젯 저작 규칙 (`mpe_widgets.py` v1)

자료구조·알고리즘의 단계별 상태 변화(삽입·삭제·순회·회전·탐색·정렬·최단경로·MST·해싱)를 다루는 문항은 정적 표나 문장 설명만으로 끝내지 않고, `mpe_widgets.py`가 지원하는 **선언적 인터랙티브 위젯**을 기본 편성한다.

## 1. 위젯 후보 감사 (저작 전 필수)

`explanations/pN.html`을 작성하기 전에 `source.json`의 모든 문항·소문항을 훑어 위젯 편성표를 먼저 만든다.

| 문제 유형 / 연산 | 사용할 `kind` | 기본 적용 대상 예시 |
|---|---|---|
| 이진 탐색 트리(BST)·AVL 트리 삽입·탐색·순회·회전 | `bst-trace` | BST/AVL 구축, 탐색 경로 비교, 중위 순회, LL/RR/LR/RL 회전(`sub`로 `BF` 표기) |
| 이진 힙(Max/Min Heap) 삽입·삭제·힙 정렬 | `heap-trace` | 1-based 배열 + 트리 동시 추적, percolate-up/down, 삭제 출력 |
| 허프만 트리 구축·인코딩 | `huffman-trace` | 우선순위 큐 풀 + 0/1 간선 병합 과정 |
| 그래프 탐색·MST·최단경로·위상정렬 | `graph-trace` | DFS/BFS, Kruskal, Prim, Dijkstra, Floyd, Topological Sort |
| 배열 기반 정렬·탐색 | `sort-trace` | 선택/삽입/버블/셸/합병/퀵 정렬, 순차/보초/이진/보간/색인순차 탐색 |
| 기수 정렬(Radix Sort) | `radix-trace` | 자릿수별 0..9 버킷(큐/스택) 분배·수집 |
| 해시 테이블 삽입·조사·충돌 해결 | `hash-trace` | 선형/이차 조사, 이중 해싱, 다중 슬롯 버킷, 체이닝 |

**위젯 제외 대상**: 단순 용어 정의, 시간복잡도 단답·비교, 순수 수식 유도·증명, 1단계로 끝나는 O/X·단순 선지 판별. (제외 시에도 억지로 위젯을 넣지 않는다.)

## 2. 파일 배치와 슬롯 문법

- 위젯 스펙 파일: `RUN/<대상>/widgets/<id>.json`
- `<id>` 규칙: 소문자·숫자·하이픈(`^[a-z0-9]+(?:-[a-z0-9]+)*$`), 관례는 `pN-<topic>` (예: `p1-bst-build`, `p4-avl-search`). 파일명(`<id>.json`)과 JSON 내부 `"id"`가 반드시 일치해야 한다.
- 해설 조각(`explanations/pN.html`) 안의 원하는 위치(`solve`의 해당 `data-subpart` 내부 등)에 슬롯을 둔다:

```html
<div class="widget-slot" data-widget-id="p1-bst-build"></div>
```

- `mpe_cli.py build`가 슬롯을 실제 `<div class="widget">...</div>` + 숨김 `.widget-static` 정적 스냅샷으로 자동 확장한다. 참조되지 않은 `widgets/*.json`이나 파일이 없는 슬롯 ID는 `build` 단계에서 즉시 오류로 거부된다.

## 3. 공통 JSON 스키마 및 `kind`별 핵심 필드

모든 위젯 JSON은 공통으로 다음 최상위 필드를 갖는다:
- `version`: `1` (고정)
- `id`: 파일명과 동일한 위젯 ID
- `kind`: 위 7종 중 하나
- `title`: 위젯 제목 (예: `"직접 따라가기: BST 삽입 과정"`)
- `help`: 조작 안내 1문장
- `steps`: 최소 2단계 이상 배열. 각 원소는 `tag`(단계 꼬리표)와 `msg`(현재 상태 설명) 필수.

| `kind` | 최상위 필수/주요 필드 | 각 `step` 필수/주요 필드 |
|---|---|---|
| `bst-trace` | `queue` (선택, 입력 키 배열) | `nodes`(`[{id, label, x, y, sub?, hi?, danger?, inserted?, ghost?}]`), `edges`(`[{from, to, hi?, danger?}]`), `cmp` (선택, 비교식), `queueDone`, `queueCur` |
| `heap-trace` | `maxSlots` (`1..15` 정수) | `arr`(1-based 값 배열), `activeSize`(선택), `hi`/`danger`(1-based 인덱스 배열), `moving`(1-based 또는 `null`), `out`(선택, 출력 배열) |
| `huffman-trace` | — | `pool`(선택, 큐 항목 배열), `nodes`(`[{id, x, y, ...}]`), `edges`(`[{from, to, ...}]`) |
| `graph-trace` | `nodes`(`[{id, x, y, ...}]`), `edges`(`[{u, v, ...}]`) | `rows`(선택, 상태 표 2차원 배열) 및 활성 정점/간선 상태 |
| `sort-trace` | — | `arr`(비어 있지 않은 배열), `hi`/`done`/`danger`(0-based 인덱스 배열), 포인터·구간·보조 배열(선택) |
| `radix-trace` | — | `arr`(배열), `buckets`(길이 10의 2차원 배열) |
| `hash-trace` | `size`(`2..20` 정수), `slotsPerBucket`(`1..4`, 기본 1) | `table`(길이 `size` 배열) |

정확한 세부 렌더링 옵션은 [mpe_widgets.py](../scripts/mpe_widgets.py)와 [test_widgets.py](../tests/test_widgets.py)를 참조한다.

## 4. 품질 관례와 병렬 저작

- **2단계/키 분해**: BST·AVL 구축처럼 비교 경로가 중요한 위젯은 키당 2단계(1단계: 비교 경로·판정·ghost 위치 표시 → 2단계: 실제 삽입·회전 완료)로 나누어 중간 사고 과정을 보여 준다.
- **중복 서술 최소화**: 위젯의 `msg`와 표가 완전히 같은 문장을 길게 복제하지 않도록 본문은 핵심 결론·비교 횟수·규칙 중심으로 간결하게 유지한다.
- **인라인 스타일·SVG 텍스트 계약**: 해설 조각과 위젯 모두 인라인 `style="..."`을 금지하며, SVG `<text>`/`<tspan>`에는 선용 클래스(`fig-ink`, `fig-accent`, `fig-danger`)나 `stroke`를 쓰지 않는다.
- **병렬 저작 패턴(위젯 4개 이상)**: 위젯이 4개 이상이면 문항 그룹별로 disjoint ownership(`explanations/pN.html` + 전용 `widgets/pN-*.json`)을 나누어 병렬 서브에이전트로 작성한 뒤, 메인 에이전트가 한 번에 `build` → `check` → 브라우저 전수 스윕 → `publish`를 수행한다.
- **엔진 수정 시 주의**: `mpe_widgets.py`와 함께 `assets/note-template.html`을 수정할 때는 반드시 `assets/port-provenance.json`의 `local_overrides`에 정확한 `base_sha256`·`current_sha256`·`replacements`를 추가하고 `pytest tests/test_skill_files.py tests/test_render.py tests/test_widgets.py`를 통과시킨다.
