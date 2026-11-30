# 위젯 규칙

## 언제
- 팩 전체에 0~2개. "버튼·슬라이더를 움직이면 동작이 보이는" 경우만(예: 재귀 호출 상자를 한 단계씩 쌓고 풀기, 원형 큐에 넣고 빼며 front·rear 보기).
- [trace 생성기](trace-figures.md) 재생기(`widget-trace-*`)는 이 한도에 세지 않는다.
- manifest에는 적지 않는다. **메인 에이전트가** 작성자를 띄우기 전에 위젯을 둘 토픽(0~2개)을 정해 그 섹션 작성자 브리프의 `<위젯>` 자리에 적는다(SKILL.md 3단계).
- 섹션 작성자는 브리프에 적힌 토픽에만 위젯을 만든다. "위젯 없음"이면 만들지 않는다(그림은 정적 SVG로). 만든 위젯은 보고에 적는다.
- 위젯(단계 재생기 `widget-trace-*` 포함) 내부 readout·단계 설명에서 이미 텍스트로 설명한 내용을 바로 아래 본문에 목록이나 문단으로 중복해서 쓰지 않는다. 본문에는 위젯이 보여 주지 않는 결론·복잡도·주의점만 적는다.

## 마크업
```html
<div class="widget" id="widget-<name>"><h4>직접 해 보기: …</h4>
  <p class="widget-help">무엇을 움직이면 무엇이 보이는지 한 문장.</p>
  <div class="controls">
    <label>차수 <input type="range" id="<name>-a" min="1" max="9" step="1" value="3"> <b id="<name>-a-val">3</b></label>
  </div>
  <svg id="<name>-plot" viewBox="0 0 560 300" role="img" aria-label="…"></svg>
  <p class="readout">… <b id="<name>-out">…</b></p>
  <p class="legend"><span><span class="sw fit"></span>설명</span>…</p>
  <div class="widget-static" hidden>
    <figure class="figure"><svg id="widget-<name>-static-1" viewBox="0 0 560 300" role="img" aria-label="대표 설정 1">…</svg></figure>
    <div class="table-wrap"><table><tr><th>설정</th><th>결과</th></tr><tr><td>…</td><td>…</td></tr></table></div>
  </div>
</div>
<script id="widget-<name>-ui">(function () { /* 수학 + 그리기, 전역 오염 금지 */ })();</script>
```
- 스크립트는 조각 파일 끝에 둔다. 조립기가 `</body>` 앞으로 옮긴다. 외부 라이브러리 금지.
- 버튼: 템플릿에 위젯용 버튼 클래스는 없다. `.btn-ghost`·`.btn-primary`는 페이저용이라 `justify-self:start/end`로 줄마다 흩어지고, 고스트는 `.widget`과 같은 `--surface` 배경이라 다크모드에서 안 보인다(0921 하노이). 버튼을 두면 이렇게 인라인으로 덮는다.
  ```html
  <div class="controls" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
    <button class="btn btn-ghost" id="<name>-prev" type="button" style="justify-self:auto;min-width:0;padding:0 16px;border:1px solid var(--line)">이전</button>
    <button class="btn btn-primary" id="<name>-next" type="button" style="justify-self:auto;min-width:0;padding:0 16px">다음</button>
  </div>
  ```
- 그래프 선·점은 템플릿 CSS 클래스(`axis`, `tick`, `plot-truth`, `plot-fit`, `pt-train`, `pt-test`, `plot-like`, `plot-prior`, `plot-post`, `mark-ml`, `mark-map`, `fig-*`)를 쓴다.

## `.widget-static` (필수 — 없으면 check_html이 실패)
- MD 버전에서 위젯 대신 보이는 정적 대체물. `hidden` 속성으로 HTML에서는 숨긴다.
- 대표 설정 2~4개의 정적 SVG(위젯과 같은 모양, 스크립트 없이 path 좌표를 미리 계산해 박아 넣음)와 결과 표.
- 대표 설정의 수치는 **위젯 스크립트와 같은 수학**으로 계산한다: 위젯 수학을 `<RUN>/work/widget_<name>.js`로 저장하고 `node`로 실행해 좌표·값을 뽑는다.
- 정적 SVG id는 `widget-<name>-static-<n>`(파일명이 된다).
