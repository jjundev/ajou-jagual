---
name: ds-final-exam-forecast
description: 자구알(자료구조및알고리즘이해) 기말고사 출제 경향(1210 STT·기출·복습노트 1029~1210)에 맞춘 60분 가변 편성 실전 예상 모의고사를 기말고사대비/v1, v2, v3... 다음 버전 폴더에 자동 생성하고 문제지 PDF와 3-Tier 문제설명 HTML을 검증·발행할 때 사용한다. /ds-final-exam-forecast [--focus <단원>] [--no-hash] [--hard] [--past-only]. 기존 기출문제만으로 시험지를 요청하면 --past-only를 사용한다. 일일 복습팩(ds-review-pack), 기존 복습문제 해설(ds-problem-explain), 수업 직후 확인문제(ds-concept-check)에는 사용하지 않는다.
---

# 자구알 기말고사 예상 모의고사 (`ds-final-exam-forecast`)

[1210 자구알.md](../../../STT/1210%20자구알.md)에서 확인된 기말고사 출제 경향과 `복습노트/1029`~`1210`·기출(`from_the_past/기출/문제은행.json`)을 바탕으로, 제한시간 **약 60분 · 문항 수와 총점 가변 · 코딩 0문항** 실전 예상 모의고사 1세트를 `기말고사대비/vN/`에 생성한다. 기존 `v1`이 있으면 자동으로 `v2`, `v3`, … 다음 버전을 할당하며, 기존 회차 파일은 절대 덮어쓰지 않는다.

## 역할 경계
- 기존 복습팩(`복습노트/<MMDD>/`)·기출 문제은행·강의록을 수정하지 않는다.
- 기존 `ds-review-pack/scripts/review_pdf.py`와 `ds-problem-explain/scripts/mpe_cli.py`를 무수정으로 호출해 문제지 PDF와 문제설명 HTML을 생성·검증·발행한다.
- 루트 산출물은 **문제지 PDF**(`복습문제_1029-1210_FinalMockVN-문제.pdf`)와 **문제설명 HTML**(`문제설명_1029-1210_FinalMockVN.html`) 2종만 유지한다(`-답안.pdf`는 루트에 남기지 않는다).
- **자동 커밋·푸시 금지**: 발행과 보고만 수행하고, git 커밋·푸시는 사용자가 별도로 요청할 때만 실행한다.

## 인자 (모두 선택)
- 인자 없음: 전 범위(트리·힙·그래프·정렬·해싱·탐색) 기출 분포와 손풀이 시간에 맞춰 문항 수·배점·총점을 정한다.
- `--focus <단원목록>`: 예) `--focus avl,graph` — 지정 단원의 비중·소문항 깊이를 강화한다.
- `--no-hash`: P1을 포함해 해싱을 제외한 후보로 처음부터 다시 편성한다.
- `--hard`: 복합 회전·경계 케이스·비교 분석 비중을 높인 심화 난이도로 편성한다.
- `--past-only` (기본값 `false`): **기존 실제 기출 원문만** 선발한다. 생략하면 기존 예상 모의고사 방식 그대로 진행한다. 예) `/ds-final-exam-forecast --past-only --focus avl,graph --hard`. `--no-hash`와도 조합할 수 있다.

## 실행 절차

모든 명령은 저장소 루트에서 Playwright·PyMuPDF가 설치된 Python(macOS/Linux는 `.venv/bin/python`, Windows PowerShell은 `.venv/Scripts/python.exe` 또는 시스템 `python`)으로 실행한다. 아래 예시는 `.venv/bin/python` 기준으로 표기한다.

### 1. 다음 버전(`vN`) 할당 및 이전 회차 이력 조회
```sh
.venv/bin/python .agents/skills/ds-final-exam-forecast/scripts/forecast_helper.py next-version
```
출력 JSON에서 다음 항목을 확인한다:
- `version`: 예) `v2` (`기말고사대비/` 내 `^v([1-9]\d*)$` 최댓값 + 1, 없으면 `v1`)
- `slug`: `FinalMockV2`
- `archive_path`: `기말고사대비/v2/.pack/자료_복습팩/복습문제_1029-1210_FinalMockV2.json`
- `pdf_run` / `explain_run`: 비어 있는 `tmp/` 스테이징 경로
- `final_profiles`: 검수된 기말별 원래 대문항 수, 범위·유형 필터 후 단답을 묶은 문항 수, 문항별 단원·유형·원배점
- `previous_versions`: `v1..v(N-1)`에서 이미 출제한 문항 제목 및 사용된 인터랙티브 위젯 ID 목록(`widgets`) 요약

기출 전용이면 위 `next-version` 명령 끝에 `--past-only`를 붙인다. `past_candidates`에 실제 기출 예비 후보와 이전 사용 내역(`used`), `previous_versions[].past_sources`에 회차별 출처가 추가된다. `--focus`·`--hard`·`--no-hash`는 2단계 선발 시 적용한다.

### 2. 출제 경향 확인 및 가변 편성 · 독립 검산
1. [exam-trend.md](references/exam-trend.md)의 기준으로 `final_profiles`를 비교한다. P1 단답·선택 6개 총 18점, P1 외 12장 탐색 대문항 2개(AVL 포함), 코딩 작성 제외, 약 60분을 지킨다. 나머지 문항 수·배점·총점·단원 순서는 매회 결정한다.
2. 기출 빈도와 배점 비율, 실제 손풀이 단계로 후보안을 비교한다. `previous_versions`의 제목·위젯을 참고해 비슷한 후보 중 덜 출제된 유형을 택한다. 검산 후 예상 시간을 다시 산정하고 60분 초과 시 재편성한다.
3. 문항을 확정하기 전에 독립 Python 검산 스크립트(`verify_all.py`)를 작성해 실행하고, 모든 수치·순회·배열 상태·회전 단계를 100% 검증한다.

**기출 전용일 때** [기출 선발 기준](references/exam-trend.md#기출-전용-선발)을 추가 적용한다. 가변 편성 기준에 맞는 미사용 원문을 먼저 고르고, 해당 유형에 적합한 미사용 후보가 소진되면 재사용한다. 복습노트·STT는 선발과 검산·해설에만 쓴다. 조건을 충족할 수 없으면 부족한 단원·문항 수와 이유를 보고하고 발행하지 않는다.

### 3. 원고 아카이브 JSON 작성
`archive_path`(`기말고사대비/vN/.pack/자료_복습팩/복습문제_1029-1210_FinalMockVN.json`)를 작성한다. 다음 계약을 반드시 지켜야 한다:
- `version`: `1`, `name`: `"복습문제_1029-1210_FinalMockVN.html"`, `html_sha256`: `""`, `scripts`: `[]`
- 두 모드 모두 최상위 `exam_plan` 배열에 카드 순서대로 P1은 `{"minutes": 7}`, 이후는 `{"chapter": 10, "minutes": 8.5}`처럼 주 단원 번호와 예상 분을 기록한다. 값은 예시다. 각 카드의 `<h3>` 끝은 `(14점)`처럼 실제 양의 정수 배점으로 쓰고 `<div class="problem">` 안에 문제를 넣는다. AVL 문항 본문에는 AVL을 명시한다.
- 기본 모드 문항 카드: `<article class="card" id="pK" data-source="lecture-mock-final-vN-pK" data-source-kind="lecture-code">`
- 소문항은 `<ul><li>(a) ...</li><li>(b) ...</li></ul>` 형식 사용(`<ol>` 금지, 원문자 `①-⑳` 금지)
- 기본 모드 모든 카드에 `<details class="original"><summary>출제 근거 보기</summary><p>...</p></details>` 필수 포함(단, 내부에 `(a)`/`(b)` 목록을 넣지 않는다)
- 그래프·트리 그림이 필요하면 정적 inline `<figure><svg ...>...</svg></figure>` 사용

#### 기출 전용 원고 작성 및 검증

1. [출처 표기 예시](references/exam-trend.md#기출-전용-선발)에 따라 선발한 출처 맵을 `tmp/` 아래 별도 JSON으로 저장한다. 다음 명령으로 문제은행에서 문항 본문과 기출 원문 블록을 생성한다. **해싱 제외 시** 아래 두 명령 끝에 모두 `--no-hash`를 붙인다.
2. 원고 최상위 `past_sources`에 출처 맵을 그대로 저장한다. 각 카드의 `data-source-kind="past-exam"`, `data-source`는 반환된 `source`를 쓴다. `problem`과 `original`은 반환된 HTML 전체를 그대로 넣는다. 제목에는 단원과 조정한 배점을 쓰고, 힌트·풀이·정답은 별도로 작성한다. 출제 조건을 제목이나 힌트에 추가하지 않는다.
3. `[그림…]` 전사가 있는 문항은 전사를 유지하고 필요하면 `problem`의 직계 자식으로 `<figure><svg ...>...</svg></figure>`를 추가한다. `check-past`는 보조 SVG 내부를 대조하지 않으므로 정점·간선·가중치·배치를 원본과 직접 대조한다.
4. `check-past` 통과 후에만 PDF를 빌드한다. 선택한 발췌가 독립적으로 풀리는지, 공통 지문·그림 정보·지시 대상이 빠지지 않았는지 원본과 직접 대조한다. 원고를 수정하면 재검사한다.

```sh
.venv/bin/python .agents/skills/ds-final-exam-forecast/scripts/forecast_helper.py past-cards --selection "<출처 맵.json>"
.venv/bin/python .agents/skills/ds-final-exam-forecast/scripts/forecast_helper.py check-past --archive "<archive_path>"
```

기출 전용이면 아래 4·5단계의 **`write-pdf-review`와 `write-explain-review` 두 명령 모두** 끝에 `--past-only`를 붙이고, 해싱 제외 시 `--no-hash`도 붙인다. 두 명령은 빌드·추출 당시의 원고 해시와 기출 원문을 다시 검사한다. 실패하면 발행하지 않는다. 기존 PDF·해설 도구에는 두 플래그를 전달하지 않는다.

### 4. 편성 검사 · 문제지 PDF 빌드 · 시각 확인 · 발행

문제지에서 자료 표와 답안 표는 중앙 풀이 영역에만 한 번씩 둔다. 소문항 내부 표도 포함한다. 새 문항은 실제 HTML 표로 작성하고 기출 원문이 그림 설명뿐이면 원문을 보존한 채 PDF 변환 단계에서 표를 복원한다. 표가 있는 모든 쪽에서 왼쪽 중복, 셀 잘림, 필기 공간과 필요한 답안 행 수를 확인한다.
두 모드 모두 빌드 전에 아래 검사를 통과해야 한다. 출력된 문항 수·총점·시간을 편성표와 대조한다. 해싱 제외 시 `check-plan`과 두 `write-*-review`에 `--no-hash`를 붙인다. 두 리뷰에서 원고 해시와 편성을 재검사하므로 수정하면 다시 빌드·추출한다.

```sh
.venv/bin/python .agents/skills/ds-final-exam-forecast/scripts/forecast_helper.py check-plan --archive "<archive_path>"
```

```sh
.venv/bin/python .agents/skills/ds-review-pack/scripts/review_pdf.py build \
  --review "<archive_path>" --run "<pdf_run>"
```
1. `<pdf_run>/report.json`에서 `checks.status == "pass"`와 오버플로 0을 확인한다.
2. `<pdf_run>/stage/pages/problems/*.png` 중 핵심 페이지(P1, SVG 포함 문항, 수식 포함 문항)를 직접 열어 시각 확인한다.
3. `forecast_helper.py write-pdf-review`로 `<pdf_run>/review.json`을 `pass`로 기록한 뒤 발행하고, 루트에서 `-답안.pdf`를 제거해 `-문제.pdf`만 남긴다:
```sh
.venv/bin/python .agents/skills/ds-final-exam-forecast/scripts/forecast_helper.py write-pdf-review \
  --pdf-run "<pdf_run>" --evidence "<시각 확인 요약>"
.venv/bin/python .agents/skills/ds-review-pack/scripts/review_pdf.py publish \
  --run "<pdf_run>" --repo .
rm -f "기말고사대비/<version>/복습문제_1029-1210_<slug>-답안.pdf" # Windows PowerShell: Remove-Item -Force
```

### 5. 문제설명 HTML 저작 · 기계/브라우저 검증 · 발행
1. 원고 추출 및 검산 근거 보관:
```sh
.venv/bin/python .agents/skills/ds-problem-explain/scripts/mpe_cli.py extract \
  --repo . --target "<archive_path>" --run "<explain_run>"
```
   - `verify_all.py`와 실행 결과 `verify_all.txt`를 `<explain_run>/review-1029-1210-<slug>/evidence/`에 저장한다.
2. `.agents/skills/ds-problem-explain/references/authoring.md`의 **3-Tier 슬림 모드**와 `.agents/skills/ds-problem-explain/references/widgets.md`의 **선언적 인터랙티브 위젯 규칙**에 따라 `explanations/p1.html`부터 마지막 카드까지의 해설 조각과 `widgets/<id>.json`을 작성한다. 단, 아래 모의고사 전용 규칙이 `authoring.md`와 충돌할 경우 **본 스킬 규칙을 우선 적용(override)**한다.
   - Tier 1(`p1`): `trigger` → `solve(data-tier="1")` → `pitfall` → `sum`
   - Tier 2(단일/2단계 추적): `trigger` → `solve(data-tier="2")` → `pitfall` → `sum`
   - Tier 3(다단계·복합 추적): `trigger` → `start` → `solve(data-tier="3")` → `pitfall` → `sum`
   - **소문항 라벨 카드 분리**: `note-template.html` CSS가 `solve` 내부의 비-`main` `<div data-subpart="a">...</div>`를 테두리 카드와 상단 `(a)` 뱃지로 자동 렌더하므로, 각 소문항은 반드시 별도 `data-subpart` 블록으로 나누고 본문 첫 문장에 중복 `(a)` 접두사를 붙이지 않는다(카드 하단 최종 답 `<p><b>(a) ...</b></p>`만 유지).
   - **저작 전 위젯 후보 감사 필수**: P2 이후 모든 문항 중 트리(BST/AVL)·수식 트리·힙·허프만·그래프(DFS/BFS/MST/최단경로/위상정렬)·정렬·해싱(조사/체이닝)·탐색 단계 추적 문항에는 `widgets/<id>.json`과 `<div class="widget-slot" data-widget-id="<id>"></div>`를 기본·필수로 편성한다(위젯 4개 이상이면 문항 그룹별 병렬 저작 권장). 단순 용어·공식·1단계 판별·조사 없는 순수 해시 함수 산술 계산은 제외한다.
   - **트리 구성 문항도 인터랙티브 위젯으로 일원화 (`authoring.md` 정적 SVG 규칙 override)**: BST·AVL·힙·허프만·수식 트리·MST(신장 트리) 구성/복원 문항은 정적 `<figure class="figure"><svg ...>` 완성 트리 그림을 중복 배치하지 않고, `bst-trace`·`heap-trace`·`huffman-trace`·`graph-trace` 위젯의 마지막 스텝이 최종 완성 트리를 보여 주도록 구성한다(`mpe_widgets.py`가 인쇄·정적용 `.widget-static`을 자동 생성한다). 정적 SVG는 위젯 7종 `kind`로 표현 불가능한 특수 도해에만 예외적으로 사용한다.
   - **알고리즘 설명 정확도 기준**: 분할정복 정렬(Quick/Merge Sort)은 실제 C 재귀 호출 순서(DFS)와 단계별 표의 층별 기록(BFS) 차이를 명시해 혼동을 막는다. AVL 회전은 삽입 노드 바로 위가 아니라 **불균형($|\text{BF}|=2$)이 처음 발생한 최인접 조상**에서 내려가는 첫 두 간선으로 LL·RR·LR·RL을 판정하고, 이중 회전 시 서브트리(가지) 이동을 단계별로 명시한다.
   - 표 셀(`<th>`, `<td>`) 경계에서 인접 `$`가 `$$`로 합쳐지지 않도록 셀 안쪽 `$...$` 앞뒤에 공백을 둔다(`<th> $h_1(k)$ </th>`).
   - **오른쪽 요약 패널 관련 개념 링크 (`authoring.md` `trigger` 링크 규칙 override)**: 각 문항 조각의 `<div class="sum" hidden>` 안에 기존 `최종 답` `<div class="summary-group">` 아래로 `<div class="summary-group"><h4>관련 개념 정리</h4>...</div>`을 추가한다. 단순 링크 목록 대신 `~해요` 체의 자연스러운 문장 속에 `복습노트/1029`~`1210`의 실존 `정리노트_<MMDD>_<Topic>.html#<article-id>` 토픽 앵커 링크(`../../복습노트/...`, 현재 탭 이동이므로 `target` 속성 금지)를 녹여 넣는다(P1은 소문항별 핵심 개념 6개 이상, P2 이후 모든 문항은 핵심 개념 1~3개). 중앙 본문(`trigger`·`start`·`solve`·`pitfall`)에는 `정리노트` 하이퍼링크를 넣지 않는다.
3. 조립·기계 검사·Playwright 브라우저 검사:
```sh
.venv/bin/python .agents/skills/ds-problem-explain/scripts/mpe_cli.py build --run "<explain_run>"
.venv/bin/python .agents/skills/ds-problem-explain/scripts/mpe_cli.py check --run "<explain_run>"
.venv/bin/python .agents/skills/ds-final-exam-forecast/scripts/forecast_helper.py browser-check --run "<explain_run>" --min-widgets <감사에서_정한_위젯_수>
```
4. `review.json` 기록 및 발행:
```sh
.venv/bin/python .agents/skills/ds-final-exam-forecast/scripts/forecast_helper.py write-explain-review \
  --run "<explain_run>" --archive "<archive_path>"
.venv/bin/python .agents/skills/ds-problem-explain/scripts/mpe_cli.py publish --run "<explain_run>"
```

### 6. 최종 보고
- 발행된 `기말고사대비/vN/`의 문제지 PDF·문제설명 HTML 클릭 가능한 링크
- 문항 수·총점·예상 풀이 시간 합계·남는 시간, 참고한 기출과 선택 근거, 문항별 단원·배점·예상 분·작업량·이전 회차 대비 변주 포인트
- 기출 전용이면 변주 포인트 대신 문항별 기출 ID와 발췌 행(P1은 소문항별), 재사용 사유, `check-past` 결과를 보고한다.
- 독립 검산(`verify_all.py`)·PDF 검사·Playwright 브라우저 검사 결과 요약
