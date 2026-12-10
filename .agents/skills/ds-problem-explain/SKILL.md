---
name: ds-problem-explain
description: 자구알의 기존 복습문제 원고로 문제 단서, 떠올릴 개념과 공식, 첫 줄, 단계별 이유, 완성 답과 검산을 펼친 문제설명 HTML·MD를 만든다. 문제해설, 입문 풀이 설명 또는 /ds-problem-explain [날짜|기간|JSON경로]에 사용한다. 복습팩 생성과 과제·실습 PDF 추출에는 사용하지 않는다.
---

# 자구알 문제풀이 입문 설명

이론을 읽었지만 풀이 경험이 부족한 학생에게 문제 풀이에 꼭 필요한 단서 → 첫 줄 → 핵심 풀이(주석 코드·2단 표) → 감점 주의만 문항 복잡도별 3-Tier 슬림 모드(`data-tier="1"|"2"|"3"`)로 기본 작성한다(기존 일곱 구역 형식도 하위 호환 유지). 기존 복습문제 원고를 입력으로 사용하며 머신러닝기초 문제설명 템플릿과 로컬 KaTeX/Pretendard를 그대로 사용한다.

## 대상과 보존

- `0917`: 해당 날짜. `0914-0917`: 양끝을 포함한 기간의 팩을 각각 처리한다.
- 저장소 내부 JSON 경로를 지정할 때는 발행 팩의 `.pack/자료_복습팩/복습문제_<range>_<slug>.json`을 선택한다. 예전 복습문제 HTML 경로도 지원한다.
- 인자 없음: 파일명 날짜 기준 최신 복습문제 팩.

여러 slug 또는 통합/개별 팩이 겹치면 후보를 보여 주고 경로를 명시하게 한다. 최신 또는 명시한 팩이 0문항이면 **문항 없음**과 비어 있지 않은 후보를 안내하고 중단한다. 이전 날짜로 자동 이동하지 않는다. 과제·실습 PDF와 과제 카드는 이번 스킬의 입력이 아니다. 새로운 문제를 출제하지 않는다.

원 HTML·MD·PDF·그림·은행·정리노트를 수정하지 않는다. `.problem` 전체의 코드·수치·연산 순서와 기출 원문을 보존한다. 참고 풀이·답은 독립 검산을 대신하지 않는다. 질문 소문항과 연산 목록을 구별하며, 질문 경계가 모호하면 추출을 보류한다. 소문항을 임의로 합치지 않는다.

## 실행

저장소 루트에서 Python 3.10 이상을 사용한다. 실행기는 표준 라이브러리만 필요하다. 설치만으로 실제 수업 산출물을 만들지 않는다.

1. 고유 RUN을 정하고 추출한다.

   ```sh
   python3 .agents/skills/ds-problem-explain/scripts/mpe_cli.py extract --repo . --target 0917 --run tmp/ds-problem-explain/0917-first
   ```

2. 대상 디렉터리의 `source.json`을 읽는다. 문항 ID·전체 문제·소문항·원문·그림·참고 풀이를 확인한다. 원 기출/문제은행(`from_the_past/기출/문제은행.json`), 강의록(`자료구조_강의록_2026/`), 관련 정리노트를 필요한 범위에서 실제로 읽고 원 페이지와 대조한다. STT는 필요한 경우 보조로 사용한다. 수업 밖 보충은 표시한다. `source.json`을 수동 수정하면 재추출 검사가 거부한다.
3. [저작 규칙](references/authoring.md)과 [위젯 규칙](references/widgets.md)을 읽고 `explanations/pN.html`을 작성한다. 기본은 **3-Tier 슬림 모드(`data-explanation="solve"`에 `data-tier="1"|"2"|"3"`)**이며 Tier 1·2는 `trigger → solve → [pitfall]`, Tier 3는 `trigger → start → solve → [pitfall]` 직계 구역과 모든 소문항 `solve` 표지, 펼친 답, 1~3줄 우측 요약(꼬리문제가 여러 개면 소문항별 `<p>` 줄바꿈)을 작성한다. 기존 일곱 구역(`understand → recall → start → solve → verify → pitfall → retry`)도 하위 호환으로 유지된다. 자료구조·알고리즘 단계 추적 문항(트리·BST/AVL·힙·허프만·그래프·정렬·탐색·해싱)은 저작 전 위젯 후보를 감사해 `widgets/<id>.json`과 `<div class="widget-slot" data-widget-id="<id>"></div>`를 함께 편성한다(위젯 4개 이상이면 문항 그룹별 병렬 저작 권장). CLI는 설명을 자동 저작하지 않는다.
4. 독립 추적·시뮬레이션·컴파일 실행·논증으로 답을 확인하고 `evidence/`에 근거를 보관한다. C는 정의된 동작과 입력 가정을 먼저 확인한다. 원문 오타·UB·비종료·은행 충돌은 몰래 수정하거나 정상 답으로 승인하지 않고 disputed로 남긴다.
5. 조립과 기계 검사를 실행한다. build는 새 stage를 만들고 검토 상태를 모두 `not_run`으로 초기화한다.

   ```sh
   python3 .agents/skills/ds-problem-explain/scripts/mpe_cli.py build --run tmp/ds-problem-explain/0917-first
   python3 .agents/skills/ds-problem-explain/scripts/mpe_cli.py check --run tmp/ds-problem-explain/0917-first
   ```

6. [검토 기록](references/verification.md)을 읽고 실제 source_visual/content/independent/browser 결과를 `review.json`에 기록한다. 사용한 참조 파일의 절대 path와 SHA-256을 references에 기록한다. 구조 통과를 정답 검증으로 기록하지 않는다. `python3 .agents/skills/ds-problem-explain/scripts/mpe_cli.py preview --run <RUN>`이 출력한 로컬 URL을 브라우저에서 연다. 같은 RUN의 stage를 최종 발행과 동일한 상대 경로로 제공한다. 1280×900/375×812, light/dark의 모든 문항·목차·이전/다음·요약·수식·그림·코드·상태 표·인터랙티브 위젯(전 스텝 `0..max` 이동·리셋 및 SVG `<text>` `stroke === 'none'`/`fill !== 'none'`)을 확인한다. 콘솔·KaTeX 오류·누락 자원·외부 요청·문서 가로 넘침은 0이어야 한다. 코드 블록 내부 스크롤은 허용한다. stage의 원 문제/개념 링크는 최종 발행 디렉터리 기준이므로 실제 원 파일과 anchor도 대조한다. 문제는 넓은 화면에서 목차 오른쪽·본문 왼쪽의 문제 패널 [문제 | 원문] 탭(원문 탭은 원문이 있는 문항만)으로 기본 표시되고, 패널 머리 버튼이나 끌어서 붙이기·떼기로 오른쪽에 붙이거나 띄운 창(이동·크기 조절)으로 바꿀 수 있으며 방식·위치는 `od-panels:explain:v2:prob`에 기억된다. 요약은 오른쪽 요약 패널, 좁은 화면에서 해설 위 접힘 버튼으로 표시된다. 템플릿 결함은 근거를 보고하며 임의로 템플릿을 수정하지 않는다.
7. 실제 검토가 모두 pass이고 현재 해시가 일치하면 사용자 호출 범위에서 추가 확인 없이 발행한다. 미검토·변경·실패·disputed는 해당 팩의 발행을 막는다.

   ```sh
   python3 .agents/skills/ds-problem-explain/scripts/mpe_cli.py publish --run tmp/ds-problem-explain/0917-first
   ```

설명 소유 파일만 백업·교체하며 실패하면 복구한다. 다중 파일 교체는 OS 원자적 transaction이 아니다. 팩별 성공·보류 이유, HTML·MD와 백업 경로를 보고한다. 유용하면 HTML을 Codex 패널로 연다. 커밋·푸시는 별도 사용자 요청이 있을 때만 수행한다.

## 산출 위치

입력과 같은 날짜 폴더 루트에는 `문제설명_<range>_<slug>.html`만 두고, `.md`·`figures_문제설명_<range>_<slug>/`·`자료_문제설명_<range>_<slug>/`는 그 폴더의 숨김 폴더 `.pack/` 안에 저장한다(예: `복습노트/1012/.pack/문제설명_1012_Queue.md`). 숨김 폴더라 검색 도구가 건너뛸 수 있으니 이 경로를 직접 연다. 자료 폴더에는 생성 기록·검토·설명 조각·검산이 들어간다. HTML은 `복습노트/_assets/problem-explain/v1/`의 Pretendard·KaTeX를 상대 경로로 참조한다. build/check/publish는 이 자원의 SHA-256을 검증한다. 저장소 밖으로 HTML 한 장을 옮길 때는 `export-standalone-note`를 사용한다. 정리노트 링크를 자동 삽입하지 않는다. 읽음 상태 범위는 `ds-problem-explain-review-<range>-<slug>`다.

원본 고정 커밋과 바이트 해시는 [이식 기록](assets/port-provenance.json)에 있다. 실행 중 머신러닝기초 checkout이나 ds-review-pack을 참조하지 않는다.

## 독립 코드와 실행결과

독립된 코드 조각과 실행결과는 한 줄이어도 `<pre><code>...</code></pre>`로 묶는다. 설명 문장은 블록 밖의 문단에 두고, 문장 속 `head`, `p->link` 같은 짧은 표기는 인라인 `<code>`로 유지한다. pre에는 직계 code 하나와 공백만 허용하며 빈 블록을 만들지 않는다. 코드의 문자·공백·들여쓰기·줄바꿈·연산 순서를 보존하고 `<`, `&`는 HTML escape한다. `$`는 수식으로 해석하지 않는다. 공통 템플릿의 테마 배경·테두리·여백을 사용하고 긴 줄은 블록 안에서만 스크롤한다. 일반 문장에서 코드를 자동 추측해 변환하지 않는다.


## 공통 업데이트: 대상·화면·검토 기준

- `all`: 기존 복습팩만 끝 날짜 내림차순으로 처리한다. 과제·forecast는 자동 선택하지 않는다. 전자회로2는 `.assets/problems.txt`가 있는 팩만 선택한다. 여러 후보는 명시 경로(전자회로2는 날짜 범위)로 해소하고 새 문제를 출제하지 않는다.
- 화면: 1024px 이상은 목차와 문제 패널이 기본으로 함께 열린다. 저장된 닫힘 선택은 유지한다. 문제 패널은 `문제 | 원문` 탭, 왼쪽·오른쪽 붙이기·띄우기, 이동·크기 조절을 지원한다. 상태 키는 `od-panels:explain:v2:prob`다. 원문 없는 문항은 원문 탭을 숨기고, 모바일은 해설 위 `문제 보기`로 펼친다. 그림 확대와 인쇄 원문 보존도 검토한다.
- 객관식: 입력에 명시된 정답 모델의 보기 ID·순서·정답·mode가 실제 보기와 맞을 때만 클릭 판정·알림·다시 풀기를 제공한다. 모델 없음/불일치는 정적 표시하고 진단한다. 해설 문장이나 보기 위치로 정답 모델을 추측하지 않는다. 전자회로2 workbook 입력은 정적 표시한다.
- 현재 검토 기준은 `review_policy_version="problem-explain-2026-10-15"`다. build의 review.json과 manifest에 기록하며, 이전 기준이나 기준 없는 기록은 새 발행을 승인하지 못한다. 기존 발행 HTML의 열람에는 영향을 주지 않는다.

### 레이아웃만 바뀐 기존 발행분 재발행

발행 자료 `.pack/자료_문제설명_<range>_<slug>/`의 fragments·evidence를 새 RUN으로 복사하고 stage만 조립한다. CLI의 rerender는 자동 발행하지 않는다.

```sh
python3 ".agents/skills/ds-problem-explain/scripts/mpe_cli.py" rerender --repo "<저장소 절대경로>" --target 1007 --run "<비어 있는 새 RUN 절대경로>"
```

입력·설명 조각·입력 그림·검산 자료·참조 파일이 검증되고 검토 기준도 현재와 같을 때만 content·independent를 재사용한다. 전자회로2는 problems.txt뿐 아니라 문제 MD·그림 전체의 합성 해시가 같아야 한다. 참조 누락·내용 변경·기준 누락/변경이면 content·independent도 not_run으로 되돌리고 실제 검토를 다시 한다. 경로 이전은 실제 대상과 바이트/링크 동등성을 입증할 때만 허용하며, 입증하지 못하면 재검토한다. 원본 HTML의 스타일·실행 스크립트만 바뀐 경우는 과거 입력을 확인할 수 있을 때만 동일 문항으로 인정하고 JSON 정답 데이터는 내용으로 취급한다.

`check` 뒤 source_visual·browser를 실제로 다시 확인한다. 검토 기준이 바뀐 이번 업데이트의 옛 발행분은 내용 검토·독립 검산도 새로 필요하다. 네 검토가 모두 pass인 뒤에만 별도 publish 절차를 사용한다. 사용자가 stage까지만 요청했다면 publish를 실행하지 않는다. 새로 해설을 저작해야 하면 기존 정상 저작 절차로 돌아간다.

## 패널 제목과 요약 계약
중앙 제목과 고정 패널 제목을 유지하고 오른쪽의 중복 주제·문항 제목은 출력하지 않는다. `sum-for`는 `.sums` 컨테이너의 유일한 ID로 보존하며 `aid-for`와 제거한 제목의 JavaScript 참조는 두지 않는다.

요약 항목 수에 고정 상한을 두지 않는다. 같은 토픽 본문의 핵심 개념·원리·성립 조건·혼동 구분을 압축하고, 본문에 없는 사실을 추가하지 않는다. 보충의 범위·출처·불확실성을 유지한다. 모든 학습 토픽의 일반·강조·주의·보충 핵심을 본문 주장, 대응 요약, 판정 또는 생략 이유로 대조한다. 누락은 unresolved로 기록하고 보완된 실제 요약을 다시 읽은 뒤 pass로 바꾼다. 기존 동반 MD와 실제 생성 원고를 동기화하고 동반 MD가 없으면 새 형식을 만들지 않는다.

브라우저는 `preview --run <RUN>`이 출력한 URL에서 1280×900, 375×812 각각 light/dark로 검사한다. 요약·풀이 패널을 열어 중앙 제목 표시, 우측 중복 제목 없음, 토픽별 요약 하나와 정확한 내용, 표지 안내, 이전 요약 숨김, 수식 오류와 페이지 오류 0을 확인한다. 문제·원문 탭, 이전/다음, 힌트·풀이, 푼 문제 토글과 기존 read/solved 저장 키를 유지한다. missing-sum 실패 탐지와 no-panel legacy 검사를 유지한다.
