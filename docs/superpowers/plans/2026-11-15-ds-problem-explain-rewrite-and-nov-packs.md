# ds-problem-explain 서술 규칙 개정 및 11월 이후(1029~1112) 5개 팩 병렬 재작성 Implementation Plan

> **For agentic workers:** REQUIRED SUBAGENT-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `ds-problem-explain`의 서술·검수 규칙을 학생 친화적인 7섹션 압축·시각화 중심으로 개정하고(템플릿 UI 및 `mpe_contract.py` 계약은 유지), 11월 이후 커밋·생성된 5개 문제설명 팩(`1029`, `1102`, `1105`, `1109`, `1112`, 총 53문항)을 개정 규칙에 맞춰 병렬로 재작성·검증·재발행한다.

**Architecture:** 2단계 구조로 진행한다. 먼저 **Task 1**에서 `.agents/skills/ds-problem-explain/references/authoring.md`와 `references/verification.md`를 개정하고 `assets/port-provenance.json`의 `local_overrides` 체인을 갱신해 스킬 계약을 확정한다. 이후 **Task 2~6**에서는 서로 독립된 작업 디렉터리(`tmp/ds-problem-explain-<MMDD>`)와 프리뷰 포트(`41029`~`41112`)를 할당받은 5명의 워커가 병렬로 `extract -> fragment 재작성 -> evidence 검증/보강 -> build -> check -> preview(6뷰포트 브라우저 점검) -> publish`를 실행한다. 마지막 **Task 7**에서 전체 5개 팩의 `validation.json`·원본 보존·링크/앵커를 통합 검증한다.

**Tech Stack:** Python 3.14 (`mpe_cli.py`, `mpe_contract.py`, `mpe_publish.py`, `mpe_render.py`), pytest, Playwright (`playwright.sync_api`), HTML5 / Markdown / KaTeX, PowerShell (`pwsh`)

**Spec:** 본 작업은 대화 내 `/lateral`(제1 추천안 선택) 및 `/grill-yourself` 합의 결과를 기반으로 하며, 비교 시안 기준은 [explanation_rewrite_comparison.md](file:///C:/Users/Hyunjun/.gemini/antigravity/brain/404b10d8-0bf0-42c1-a675-d12dc4aa6776/explanation_rewrite_comparison.md)에 정리되어 있다. 별도 외부 스펙 파일은 없다.

---

## Global Constraints

1. **계약·UI 비파괴 (`Option 1`)**: `.agents/skills/ds-problem-explain/scripts/mpe_contract.py`의 `KEYS` (`understand`, `recall`, `start`, `solve`, `verify`, `pitfall`, `retry`), `validate_fragment()` 시그니처, `.agents/skills/ds-problem-explain/assets/note-template.html`의 UI 구조, `SKILL.md`는 변경하지 않는다.
2. **원본·공용 파일 불변**: `복습노트/<MMDD>/복습문제_*.html`, `정리노트_*.html`, PDF, `기출 문제은행`, `복습노트/_assets/**`는 일절 수정하지 않는다. `publish`는 소유 파일(`문제설명_<MMDD>_<slug>.html`, `.pack/자료_문제설명_<MMDD>_<slug>/*`)만 교체한다.
3. **`port-provenance.json` 선행 베이스라인 이슈 인지**: 현재 리포지토리 기준 `.agents/skills/ds-problem-explain/scripts/vendor/html2md.py`에 기존 SHA-256 불일치(`bd57977c9ef3...` vs `8d0dd91b629c...`)가 존재하여 `test_claude_link_and_provenance`가 실패한다. Task 1에서는 `html2md.py`를 건드리지 않되, 우리가 수정하는 `references/authoring.md`와 `references/verification.md`의 `local_overrides` 체인은 `undo_overrides()`가 원래 `destination_sha256`으로 정확히 역변환되도록 반드시 갱신·검증한다.
4. **`rerender` 사용 금지**: `authoring.md`·`verification.md` 및 전 53문항 fragment가 변경되고, 기존 `.pack/*/validation.json`에 macOS 경로(`/Users/hyunjun_macbook_pro/...`)가 남아 있으므로 `mpe_cli.py rerender`가 아닌 전체 파이프라인(`extract -> build -> check -> preview -> publish`)을 수행해 Windows 절대 경로와 최신 SHA-256을 `review.json`/`validation.json`에 기록한다.
5. **실행 순서**: Task 1이 완전히 끝나고 `pytest` 및 provenance 검증을 통과한 뒤에야 Task 2~6(5개 팩)을 병렬 실행한다. (각 팩의 `review.json` `references`가 개정된 `authoring.md`/`verification.md`의 SHA-256을 기록해야 하므로.)
6. **Git 정책**: 명시적 요청이 없으므로 커밋·푸시는 수행하지 않는다.

---

## Review Focus

구현 및 병렬 워커 결과 리뷰 시 아래 5가지 실제 실패 지점을 우선 점검한다.

1. **표 경계 `$` 결합 → `$$` 오탐 (`math_checks.py`)**: `prose_text()`가 인접 HTML 태그 텍스트를 빈 문자열로 이어 붙이므로 `<td>$x$</td><td>$x$</td>`는 `$$`가 되어 `mpe_contract.validate_fragment`에서 `unbalanced $$` 오류가 난다. 표 셀 안 수식 앞뒤에 공백/줄바꿈을 넣거나 코드·자연어 표기를 써서 방지했는가?
2. **`port-provenance.json` 체인 파손 & `test_skill_files.py` 문자열 누락**: `references/verification.md`에서 `'원문 탭'`·`'띄우기'` 문구가 삭제되지 않았는가? `authoring.md`·`verification.md` 수정 후 `local_overrides`에 정확한 `base_sha256` → `current_sha256` → `replacements`가 추가되어 `undo_overrides()` 검증이 통과하는가?
3. **기존 `validation.json`의 macOS 경로 잔존**: 이전 macOS 작업 환경에서 기록된 `/Users/hyunjun_macbook_pro/...` 경로를 그대로 복사하면 `mpe_publish.py`가 `references` 파일/해시 검증에서 실패한다. Windows 실제 경로(`c:\Users\Hyunjun\...`)와 현재 SHA-256으로 재계산했는가?
4. **유연한 포맷 적용 및 객관식·논란 주석 누락**: 1~2줄짜리 단순 단답·객관식 문항에 무리하게 거대한 표를 강제하지 않고 간결한 글머리를 썼는가? 반대로 추적·다중 단서 문항은 `<table class="cmp">` 등 시각적 비교로 압축했는가? 전 5개 팩(`choices=True`)의 객관식 선지 소거와 `1112`의 `disputed_mention=True` 관련 단서/주의점이 빠져 있지 않은가?
5. **병렬 실행 시 포트/Stage 충돌**: 5개 워커가 각자 고유 `--run` 경로와 고유 `--port` (`41029`, `41102`, `41105`, `41109`, `41112`)를 사용하고, `preview` 서버를 검증 직후 확실히 종료하여 좀비 프로세스나 파일 락을 남기지 않았는가?

---

### Task 1: `ds-problem-explain` 서술 규칙 개정 및 provenance 갱신

**Files:**
- Modify: `.agents/skills/ds-problem-explain/references/authoring.md`
- Modify: `.agents/skills/ds-problem-explain/references/verification.md`
- Modify: `.agents/skills/ds-problem-explain/assets/port-provenance.json`
- Test: `.agents/skills/ds-problem-explain/tests/` (기존 151개 단위 테스트 + `undo_overrides` 직접 검증)

**개정 핵심 내용 (Option 1: 학생 관점 압축·시각화 규칙):**
- `authoring.md` 7개 섹션 역할 표 및 세부 지침 개정:
  - `understand`: 핵심 요구사항과 주어진 조건을 **1~2문장 + 단서 글머리(또는 2열 표)** 로 압축. 문제 전문 복사나 불필요한 서론 금지.
  - `recall`: 정의·공식 제시에 그치지 않고 **이 문제에서 왜 쓰이는지 / 어떤 단서가 어디에 대입되는지 1줄 연결** 필수.
  - `start`: "먼저 ~를 살펴보아요" 같은 메타 선언 금지. **구체적 첫 대입·초기 상태·첫 그림**을 첫 문장부터 바로 제시.
  - `solve`: **번호 매긴 상태 변화 / 추론 단계**로 작성. 상태 추적·트리/힙 연산·다중 조건 비교는 `<table class="cmp">` 등 표/상태 비교를 우선 사용하고, **단순 1~2줄 선지 판별·단답형은 과잉 표 대신 간결한 글머리 리스트를 허용(유연성)**. 객관식(`choices`)은 정답 근거뿐 아니라 오답 선지 소거 이유를 명시하고, 표 셀 경계에서 인접 `$...$`가 `$$`로 합쳐지지 않도록 셀 내부 앞뒤 공백/줄바꿈 또는 `<code>` 표기를 사용.
  - `verify`: 결론 숫자/답 재진술 금지. **단위·경계값($n=0,1$, 빈 트리/배열)·역연산·선지 소거 교차검산**을 구체적 값으로 확인.
  - `pitfall`: 단순 "조심하세요" 금지. **오해하는 이유 → 실제 반례/틀린 결과** 구조 1~2항목.
  - `retry`: 개념명 나열 금지. **"문제에서 X를 보면 → Y부터 적는다"** 식의 행동형 체크리스트 + `<div class="sum" hidden>` 핵심 1~2줄 요약 유지.
- `verification.md` 개정:
  - 기존 `'원문 탭'`, `'띄우기'` 문구 및 `problem-explain-2026-10-15` 정책(`POLICY_VERSION`) 유지.
  - `content` 검증 체크리스트에 **메타 선언 제거, 표/상태 비교 vs 단답 유연성, 표 셀 `$` 공백 규칙, 실질 검산(반복 금지), 선지·예외 주석 누락 여부** 추가.
  - `independent` 검증에 `evidence/` 재실행 또는 Windows 경로 기준 SHA-256 `references` 기록 명시.

- [ ] **Step 1: 수정 전 `authoring.md`와 `verification.md`의 현재 SHA-256 및 본문 확인**

Run (PowerShell):
```powershell
python -c "import hashlib; from pathlib import Path; S=Path('.agents/skills/ds-problem-explain'); print({p: hashlib.sha256((S/p).read_bytes()).hexdigest() for p in ['references/authoring.md','references/verification.md']})"
```
Expected: `references/authoring.md`와 `references/verification.md`의 SHA-256이 출력되며, `port-provenance.json` 내 각 파일의 마지막 `local_overrides[-1]['current_sha256']`과 일치한다.

- [ ] **Step 2: `references/authoring.md` 및 `references/verification.md` 읽기 후 개정안 편집**

`.agents/skills/ds-problem-explain/references/authoring.md`(1~74행)와 `.agents/skills/ds-problem-explain/references/verification.md`(1~54행)를 읽어 기존 계약(금지 규칙, `data-subpart`, `~해요` 어조, `원문 탭`·`띄우기` 문구)을 보존하면서 위 개정 핵심 내용을 반영한다.

- [ ] **Step 3: `assets/port-provenance.json`의 `local_overrides`에 두 파일 변경 이력 추가**

기존 파일 바이트(`old_bytes`)와 수정 후 파일 바이트(`new_bytes`)로부터 `base_sha256`, `current_sha256`, `replacements`를 생성해 `assets/port-provenance.json`의 `local_overrides` 배열 끝에 각각 항목을 추가한다. (필요 시 Python 스크립트로 UTF-8 줄바꿈 `\n` 기준으로 정확한 `old`/`new` 블록을 계산하고, `undo_overrides()`가 `port-provenance.json`의 `destination_sha256`과 일치하는지 즉시 검증한다.)

- [ ] **Step 4: provenance 역변환 검증 및 `ds-problem-explain` 테스트 스위트 실행**

Run (PowerShell):
```powershell
python -c "import json, hashlib; from pathlib import Path; import sys; sys.path.insert(0,'.agents/skills/ds-problem-explain/tests'); from test_skill_files import undo_overrides; S=Path('.agents/skills/ds-problem-explain'); d=json.loads((S/'assets/port-provenance.json').read_text(encoding='utf-8')); ov={}; [ov.setdefault(o['destination'],[]).append(o) for o in d['local_overrides']]; files={e['destination']:e['destination_sha256'] for e in d['files']}; print({k: (hashlib.sha256((S/k).read_bytes()).hexdigest()==ov[k][-1]['current_sha256'], hashlib.sha256(undo_overrides((S/k).read_bytes(), ov[k])).hexdigest()==files[k]) for k in ['references/authoring.md','references/verification.md']})"
python -m pytest .agents/skills/ds-problem-explain/tests -k "not test_claude_link_and_provenance" -q
python -m pytest .agents/skills/ds-problem-explain/tests/test_skill_files.py -k "not test_claude_link_and_provenance" -q
```
Expected:
- `{'references/authoring.md': (True, True), 'references/verification.md': (True, True)}`
- `151 passed, 1 deselected` (기존 테스트 전체 통과)
- `2 passed, 1 deselected` (`test_skill_documents_rerender_and_panel` 포함 통과)

---

### 병렬 작업 공통 절차 (Tasks 2 ~ 6 공통 참고 규약)

Task 1 완료 후 **Task 2~6**은 각각 독립된 subagent가 병렬로 실행한다. 각 워커는 할당된 `<MMDD>`에 대해 아래 공통 파이프라인을 자기 전용 `--run` 경로(`tmp/ds-problem-explain-<MMDD>`)와 전용 `--port`로 실행한다.

1. **Extract & 기존 자산 점검**:
   - `python .agents/skills/ds-problem-explain/scripts/mpe_cli.py extract --repo . --target <MMDD> --run tmp/ds-problem-explain-<MMDD>`
   - 기존 발행본의 `.pack/자료_문제설명_<MMDD>_<slug>/evidence/`, `validation.json`, `그림/소스 참고자료`를 읽어 문항 수, 객관식 선지 모델(`choices`), 기존 검증 증거(`evidence/*.json`), 특이 조건(`disputed_mention` 등)을 파악한다.
   - 주의: 기존 `.pack/.../evidence/`는 `mpe_cli.py build` 시 `run/build/<pack>/evidence`로 자동 복사되지 않거나(`extract`는 stage `evidence`만 생성, `build`가 `folder/evidence` 복사) 경로가 다를 수 있으므로, `extract` 출력 JSON(`manifest` 또는 stage 경로)을 확인해 필요한 Python 계산/추적 검증을 Windows에서 직접 재실행하고 결과를 `stage/<pack>/evidence/*.json`(또는 build가 기대하는 `evidence` 위치)에 저장한다.
2. **Fragments 재작성 (Task 1의 `authoring.md` v2 기준)**:
   - 모든 문항의 7개 `<section data-explain="...">` (`understand`, `recall`, `start`, `solve`, `verify`, `pitfall`, `retry`)와 `<div class="sum" hidden>`을 개정 규칙에 맞게 새로 작성한다.
   - `mpe_contract.validate_fragment()` 및 `code_block_errors()`를 위반하지 않도록 `<table class="cmp">` 셀 경계 `$` 인접(`$$`) 방지, 인라인 `style` 금지, `hidden/details` 금지(단 `.sum`의 `hidden` 제외)를 엄수한다.
3. **Build & Check**:
   - `python .agents/skills/ds-problem-explain/scripts/mpe_cli.py build --run tmp/ds-problem-explain-<MMDD>`
   - `python .agents/skills/ds-problem-explain/scripts/mpe_cli.py check --run tmp/ds-problem-explain-<MMDD>`
   - `check`가 `0 errors`로 통과할 때까지 fragment/code/math 오류를 수정 후 재빌드한다.
4. **4단계 검증 및 `review.json` 작성 (`references/verification.md` 기준)**:
   - `source_visual`: 소스 `복습문제_<MMDD>_<slug>.html`과 추출·설명 내용 대조(그림/트리/힙 구조, 조건 수치, 선지 번호 일치).
   - `content`: 개정된 `authoring.md` 체크리스트 준수 여부 전 문항 검수(메타 선언 제거, `recall` 연결 문장, `solve` 표/글머리 적정성, `verify` 교차검산, `pitfall` 반례·원인, `retry` 행동 트리거).
   - `independent`: 실제 알고리즘/수식/코드 추적 결과를 Python 스크립트로 독립 검증(`evidence/*.json` 저장 및 대조).
   - `browser`: `mpe_cli.py preview --run tmp/ds-problem-explain-<MMDD> --port <PORT>`를 백그라운드로 띄운 뒤 Playwright(`playwright.sync_api`)로 **1280×900, 1024×900, 375×812 × light/dark (6조합)** 을 점검하고:
     - console error 0, pageerror 0, 404/network error 0
     - KaTeX render error 0, 이미지 naturalWidth > 0
     - `scrollWidth <= innerWidth` (수평 오버플로 없음)
     - `.layout[data-prob-dock]` / 원문 탭 / 접기·펼치기 동작 확인
     - 확인 완료 즉시 `preview` 서버 프로세스를 종료한다.
   - `review.json`의 4개 stage(`source_visual`, `content`, `independent`, `browser`)를 `passed`로 갱신하고, `references`에 **Windows 실제 절대 경로**로 소스 HTML, 정리노트(있을 경우), 개정된 `references/authoring.md`, `references/verification.md` 등의 현재 SHA-256을 기록한 뒤 `mpe_publish.py`가 요구하는 `verified_references` 조건까지 일치시킨다.
5. **Publish & Stage 정리**:
   - `python .agents/skills/ds-problem-explain/scripts/mpe_cli.py publish --run tmp/ds-problem-explain-<MMDD>`
   - 발행 후 `복습노트/<MMDD>/.pack/자료_문제설명_<MMDD>_<slug>/validation.json`이 Windows 경로·approved 상태로 기록되었는지 확인하고 `tmp/ds-problem-explain-<MMDD>` 임시 RUN 디렉터리를 정리한다.

---

### Task 2: `1029` 팩 재작성 및 재발행 (Tree, 10문항) [Parallel]

**Files:**
- Read (source): `복습노트/1029/복습문제_1029_Tree.html` (및 동일 폴더 `정리노트_1029_Tree.html` 등 참고 자료)
- Modify/Republish (owned outputs): `복습노트/1029/문제설명_1029_Tree.html`, `복습노트/1029/.pack/문제설명_1029_Tree.md`, `복습노트/1029/.pack/자료_문제설명_1029_Tree/*`
- Ephemeral Run/Port: `--run tmp/ds-problem-explain-1029`, `--port 41029`

- [ ] **Step 1: `1029` 추출 및 기존 `.pack` 메타·문항 파악**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py extract --repo . --target 1029 --run tmp/ds-problem-explain-1029
```
Expected: `10문항` 추출 완료(`choices=True` 포함 확인). 기존 `.pack/자료_문제설명_1029_Tree/` 내 `evidence/`·`validation.json`을 참고해 원문 단서 및 기존 검산 포인트를 확인한다.

- [ ] **Step 2: 10개 문항 fragment를 개정 `authoring.md` 규칙에 맞게 재작성**

트리 순회·노드/간선 수식·재귀/포인터 코드 추적 문항은 `<table class="cmp">` / 단계 표로 상태를 압축하고, 단순 개념 판별 객관식은 간결한 글머리 리스트 + 선지 소거로 작성한다. 표 셀 `$` 공백 규칙을 준수한다.

- [ ] **Step 3: 독립 검증(`evidence`) + `build` + `check` 통과**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py build --run tmp/ds-problem-explain-1029
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py check --run tmp/ds-problem-explain-1029
```
Expected: exit code 0, 오류 0건.

- [ ] **Step 4: 포트 `41029` preview 브라우저 6뷰포트 검증 + `review.json` 갱신 + `publish`**

Playwright로 `1280x900`, `1024x900`, `375x812` (light/dark) 점검 후 서버 종료, Windows 경로 `references` 및 4개 review stage 기록 후 실행:
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py publish --run tmp/ds-problem-explain-1029
```
Expected: `문제설명_1029_Tree.html` 및 `.pack/자료_문제설명_1029_Tree/validation.json` 발행 성공. 이후 `tmp/ds-problem-explain-1029` 삭제.

---

### Task 3: `1102` 팩 재작성 및 재발행 (Tree, 12문항) [Parallel]

**Files:**
- Read (source): `복습노트/1102/복습문제_1102_Tree.html`
- Modify/Republish (owned outputs): `복습노트/1102/문제설명_1102_Tree.html`, `복습노트/1102/.pack/자료_문제설명_1102_Tree/*`
- Ephemeral Run/Port: `--run tmp/ds-problem-explain-1102`, `--port 41102`

- [ ] **Step 1: `1102` 추출 및 기존 `.pack` 메타·문항 파악**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py extract --repo . --target 1102 --run tmp/ds-problem-explain-1102
```
Expected: `12문항` 추출 완료(`choices=True` 포함 확인).

- [ ] **Step 2: 12개 문항 fragment를 개정 `authoring.md` 규칙에 맞게 재작성**

유연한 포맷 기준(추적·비교 문항은 표, 단순 단답·객관식은 간결 글머리 + 선지 소거)과 7섹션 압축·행동형 `retry` 규칙을 전 12문항에 적용한다.

- [ ] **Step 3: 독립 검증(`evidence`) + `build` + `check` 통과**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py build --run tmp/ds-problem-explain-1102
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py check --run tmp/ds-problem-explain-1102
```
Expected: exit code 0, 오류 0건.

- [ ] **Step 4: 포트 `41102` preview 브라우저 6뷰포트 검증 + `review.json` 갱신 + `publish`**

Playwright 6조합 검증 및 Windows 경로 `references` 기록 후 실행:
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py publish --run tmp/ds-problem-explain-1102
```
Expected: `문제설명_1102_Tree.html` 및 `.pack/자료_문제설명_1102_Tree/validation.json` 발행 성공. 이후 `tmp/ds-problem-explain-1102` 삭제.

---

### Task 4: `1105` 팩 재작성 및 재발행 (Tree, 12문항) [Parallel]

**Files:**
- Read (source): `복습노트/1105/복습문제_1105_Tree.html`
- Modify/Republish (owned outputs): `복습노트/1105/문제설명_1105_Tree.html`, `복습노트/1105/.pack/자료_문제설명_1105_Tree/*`
- Ephemeral Run/Port: `--run tmp/ds-problem-explain-1105`, `--port 41105`

- [ ] **Step 1: `1105` 추출 및 기존 `.pack` 메타·문항 파악**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py extract --repo . --target 1105 --run tmp/ds-problem-explain-1105
```
Expected: `12문항` 추출 완료(`choices=True` 포함 확인).

- [ ] **Step 2: 12개 문항 fragment를 개정 `authoring.md` 규칙에 맞게 재작성**

이진 탐색 트리(BST)·트리 연산 추적 문항은 `<table class="cmp">` / 상태 표로, 단답·선지 판별은 간결 글머리로 작성하고 실질 교차검산을 `verify`에 배치한다.

- [ ] **Step 3: 독립 검증(`evidence`) + `build` + `check` 통과**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py build --run tmp/ds-problem-explain-1105
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py check --run tmp/ds-problem-explain-1105
```
Expected: exit code 0, 오류 0건.

- [ ] **Step 4: 포트 `41105` preview 브라우저 6뷰포트 검증 + `review.json` 갱신 + `publish`**

Playwright 6조합 검증 및 Windows 경로 `references` 기록 후 실행:
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py publish --run tmp/ds-problem-explain-1105
```
Expected: `문제설명_1105_Tree.html` 및 `.pack/자료_문제설명_1105_Tree/validation.json` 발행 성공. 이후 `tmp/ds-problem-explain-1105` 삭제.

---

### Task 5: `1109` 팩 재작성 및 재발행 (Heap, 11문항) [Parallel]

**Files:**
- Read (source): `복습노트/1109/복습문제_1109_Heap.html`
- Modify/Republish (owned outputs): `복습노트/1109/문제설명_1109_Heap.html`, `복습노트/1109/.pack/자료_문제설명_1109_Heap/*`
- Ephemeral Run/Port: `--run tmp/ds-problem-explain-1109`, `--port 41109`

- [ ] **Step 1: `1109` 추출 및 기존 `.pack` 메타·문항 파악**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py extract --repo . --target 1109 --run tmp/ds-problem-explain-1109
```
Expected: `11문항` 추출 완료(`choices=True` 포함 확인).

- [ ] **Step 2: 11개 문항 fragment를 개정 `authoring.md` 규칙에 맞게 재작성**

힙 삽입·삭제·배열 인덱스(`2i`, `2i+1`, `floor(i/2)`) 추적 문항은 배열/단계 비교 표로 한눈에 보이게 정리하고, 단순 개념 문항은 간결 글머리 + 선지 소거를 유지한다.

- [ ] **Step 3: 독립 검증(`evidence`) + `build` + `check` 통과**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py build --run tmp/ds-problem-explain-1109
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py check --run tmp/ds-problem-explain-1109
```
Expected: exit code 0, 오류 0건.

- [ ] **Step 4: 포트 `41109` preview 브라우저 6뷰포트 검증 + `review.json` 갱신 + `publish`**

Playwright 6조합 검증 및 Windows 경로 `references` 기록 후 실행:
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py publish --run tmp/ds-problem-explain-1109
```
Expected: `문제설명_1109_Heap.html` 및 `.pack/자료_문제설명_1109_Heap/validation.json` 발행 성공. 이후 `tmp/ds-problem-explain-1109` 삭제.

---

### Task 6: `1112` 팩 재작성 및 재발행 (Heap, 8문항 — `disputed_mention=True`) [Parallel]

**Files:**
- Read (source): `복습노트/1112/복습문제_1112_Heap.html`, 기존 `.pack/자료_문제설명_1112_Heap/validation.json`
- Modify/Republish (owned outputs): `복습노트/1112/문제설명_1112_Heap.html`, `복습노트/1112/.pack/자료_문제설명_1112_Heap/*`
- Ephemeral Run/Port: `--run tmp/ds-problem-explain-1112`, `--port 41112`

**특이사항:** 기존 `validation.json`에 `disputed_mention=True`가 기록되어 있으므로 원문·P6 등 쟁점/주의 조건이 재작성 과정에서 탈락하지 않았는지 `source_visual`과 `content` 단계에서 특히 확인한다. (비교 시안 `scratch/1112_Heap_p1_draft.html`의 톤·밀도 수준을 참고하되, 실제 `1112` 전 8문항을 통합 규칙으로 작성한다.)

- [ ] **Step 1: `1112` 추출 및 기존 `.pack` 메타·`disputed_mention` 맥락 파악**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py extract --repo . --target 1112 --run tmp/ds-problem-explain-1112
```
Expected: `8문항` 추출 완료(`choices=True` 및 쟁점 문항 조건 확인).

- [ ] **Step 2: 8개 문항 fragment를 개정 `authoring.md` 규칙에 맞게 재작성**

힙 정렬·우선순위 큐 추적 문항은 배열/인덱스 비교 표로 압축하고, `disputed_mention` 관련 문항의 전제·해석 주의점은 `understand`/`verify` 또는 `pitfall`에서 원문과 어긋나지 않게 명확히 유지한다.

- [ ] **Step 3: 독립 검증(`evidence`) + `build` + `check` 통과**

Run (PowerShell):
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py build --run tmp/ds-problem-explain-1112
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py check --run tmp/ds-problem-explain-1112
```
Expected: exit code 0, 오류 0건.

- [ ] **Step 4: 포트 `41112` preview 브라우저 6뷰포트 검증 + `review.json` 갱신 + `publish`**

Playwright 6조합 검증 및 Windows 경로 `references` 기록 후 실행:
```powershell
python .agents/skills/ds-problem-explain/scripts/mpe_cli.py publish --run tmp/ds-problem-explain-1112
```
Expected: `문제설명_1112_Heap.html` 및 `.pack/자료_문제설명_1112_Heap/validation.json` 발행 성공. 이후 `tmp/ds-problem-explain-1112` 삭제.

---

### Task 7: 5개 팩 통합 사후 검증 (Cross-Pack Final Verification)

병렬 워커(Task 2~6)가 모두 완료된 뒤 메인 에이전트가 전체 일관성과 원본 무결성을 확인한다.

- [ ] **Step 1: 5개 팩 `validation.json` 및 `manifest.json` 일괄 검사**

Run (PowerShell):
```powershell
python -c "import json, re; from pathlib import Path; packs=[('1029','Tree',10),('1102','Tree',12),('1105','Tree',12),('1109','Heap',11),('1112','Heap',8)];
for d,s,n in packs:
    html=Path(f'복습노트/{d}/문제설명_{d}_{s}.html').read_text(encoding='utf-8')
    v=json.loads(Path(f'복습노트/{d}/.pack/자료_문제설명_{d}_{s}/validation.json').read_text(encoding='utf-8'))
    m=json.loads(Path(f'복습노트/{d}/.pack/자료_문제설명_{d}_{s}/manifest.json').read_text(encoding='utf-8'))
    refs=v.get('references',{})
    mac=[k for k in refs if k.startswith('/Users/')]
    st={k:rv['status'] for k,rv in v['reviews'].items()}
    print(d, 'sections:', len(re.findall(r'data-explain=\"understand\"', html)), 'expected:', n, 'reviews:', st, 'policy:', m.get('review_policy_version'), 'mac_refs:', len(mac))"
```
Expected: 5개 팩 모두 `sections == expected` (10, 12, 12, 11, 8), 모든 4개 review status가 `passed`, `policy: problem-explain-2026-10-15`, `mac_refs: 0`.

- [ ] **Step 2: HTML/Markdown 링크·KaTeX 구분자 및 원본 불변 확인**

Run (PowerShell):
```powershell
git status --short
```
Expected:
- 수정된 파일은 `.agents/skills/ds-problem-explain/{references/authoring.md,references/verification.md,assets/port-provenance.json}` 및 `복습노트/{1029,1102,1105,1109,1112}` 내 `문제설명_*`와 `.pack/자료_문제설명_*` 소유 파일만 포함된다.
- `복습문제_*.html`, `정리노트_*.html`, `복습노트/_assets/**`는 수정 목록에 없다.
- `tmp/ds-problem-explain-*` 임시 폴더가 남아있지 않다.

- [ ] **Step 3: 스킬 테스트 재확인**

Run (PowerShell):
```powershell
python -m pytest .agents/skills/ds-problem-explain/tests -k "not test_claude_link_and_provenance" -q
```
Expected: `151 passed, 1 deselected`.
