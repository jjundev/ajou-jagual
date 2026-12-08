"""Declarative interactive widgets for problem explanations (heap-trace v1)."""
from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path
from mpe_types import ExplainError

WIDGET_ID_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
SLOT_RE = re.compile(
    r'<div\s+class="widget-slot"\s+data-widget-id="([^"]+)"\s*>\s*</div>'
)

RAD = 15
TREE_POS = {
    1: (300.0, 46.0),
    2: (160.0, 100.0), 3: (440.0, 100.0),
    4: (90.0, 154.0), 5: (230.0, 154.0), 6: (370.0, 154.0), 7: (510.0, 154.0),
    8: (55.0, 208.0), 9: (125.0, 208.0), 10: (195.0, 208.0), 11: (265.0, 208.0),
    12: (335.0, 208.0), 13: (405.0, 208.0), 14: (475.0, 208.0), 15: (545.0, 208.0),
}


def _esc(val) -> str:
    return html.escape(str(val), quote=True)


def _num(v: float) -> str:
    r = round(v, 1)
    s = f'{r:.1f}'
    return s[:-2] if s.endswith('.0') else s


def validate_widget(spec: dict, expected_id: str | None = None) -> list[str]:
    errors = []
    if not isinstance(spec, dict):
        return ['위젯 JSON은 객체여야 해요']
    if spec.get('version') != 1:
        errors.append('위젯 version은 1이어야 해요')
    if spec.get('kind') != 'heap-trace':
        errors.append(f'지원하지 않는 위젯 kind: {spec.get("kind")}')
    wid = spec.get('id')
    if not isinstance(wid, str) or not WIDGET_ID_RE.fullmatch(wid):
        errors.append('위젯 id는 소문자·숫자·하이픈 형식이어야 해요')
    elif expected_id is not None and wid != expected_id:
        errors.append(f'파일명({expected_id})과 위젯 id({wid}) 불일치')
    for field in ('title', 'help'):
        if not isinstance(spec.get(field), str) or not spec[field].strip():
            errors.append(f'위젯 {field} 필요')
    max_slots = spec.get('maxSlots')
    if not isinstance(max_slots, int) or isinstance(max_slots, bool) or not 1 <= max_slots <= 15:
        errors.append('maxSlots는 1~15 정수여야 해요')
    steps = spec.get('steps')
    if not isinstance(steps, list) or len(steps) < 2:
        errors.append('steps는 최소 2단계 이상 배열이어야 해요')
        return errors
    for idx, step in enumerate(steps):
        if not isinstance(step, dict):
            errors.append(f'step[{idx}]는 객체여야 해요')
            continue
        if not isinstance(step.get('tag'), str) or not step['tag'].strip():
            errors.append(f'step[{idx}].tag 필요')
        if not isinstance(step.get('msg'), str) or not step['msg'].strip():
            errors.append(f'step[{idx}].msg 필요')
        arr = step.get('arr')
        if not isinstance(arr, list) or (isinstance(max_slots, int) and len(arr) > max_slots):
            errors.append(f'step[{idx}].arr 길이 오류')
        active = step.get('activeSize')
        if active is not None:
            if not isinstance(active, int) or isinstance(active, bool) or not 0 <= active <= len(arr or []):
                errors.append(f'step[{idx}].activeSize 범위 오류')
        for key in ('hi', 'danger'):
            vals = step.get(key, [])
            if not isinstance(vals, list) or any(not isinstance(v, int) or isinstance(v, bool) or v < 1 for v in vals):
                errors.append(f'step[{idx}].{key}는 1-based 정수 배열이어야 해요')
        moving = step.get('moving')
        if moving is not None and (not isinstance(moving, int) or isinstance(moving, bool) or moving < 1):
            errors.append(f'step[{idx}].moving은 1-based 정수 또는 null이어야 해요')
        out = step.get('out')
        if out is not None and not isinstance(out, list):
            errors.append(f'step[{idx}].out은 배열이어야 해요')
    return errors


def load_widgets_dir(widgets_dir: Path) -> dict[str, dict]:
    if not widgets_dir.is_dir():
        return {}
    result: dict[str, dict] = {}
    for path in sorted(widgets_dir.glob('*.json')):
        try:
            spec = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            raise ExplainError(f'위젯 JSON 읽기 실패({path.name}): {exc}') from exc
        errs = validate_widget(spec, expected_id=path.stem)
        if errs:
            raise ExplainError(f'위젯 스키마 오류({path.name}): ' + ' / '.join(errs))
        result[path.stem] = spec
    return result


def _layout_metrics(spec: dict) -> tuple[int, int, int, bool]:
    max_slots = spec['maxSlots']
    has_out = any('out' in s and s['out'] is not None for s in spec['steps'])
    if max_slots <= 3:
        arr_y = 148
    elif max_slots <= 7:
        arr_y = 202
    else:
        arr_y = 256
    out_y = arr_y + 58
    total_h = (out_y + 52) if has_out else (arr_y + 58)
    return arr_y, out_y, total_h, has_out


def _edge(a: int, b: int) -> str:
    px, py = TREE_POS[a]
    cx, cy = TREE_POS[b]
    dx, dy = cx - px, cy - py
    dist = math.hypot(dx, dy) or 1.0
    ux, uy = dx / dist, dy / dist
    return (
        f'<line class="fig-ink" x1="{_num(px + ux * RAD)}" y1="{_num(py + uy * RAD)}" '
        f'x2="{_num(cx - ux * RAD)}" y2="{_num(cy - uy * RAD)}"/>'
    )


def _step_label(spec: dict, k: int) -> str:
    steps = spec['steps']
    tag = steps[k]['tag']
    return tag if k == 0 else f'{k}/{len(steps) - 1} · {tag}'


def render_heap_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    arr_y, out_y, total_h, has_out = _layout_metrics(spec)
    step = spec['steps'][k]
    arr = step['arr']
    active = step.get('activeSize')
    if active is None:
        active = len(arr)
    hi = set(step.get('hi') or [])
    danger = set(step.get('danger') or [])
    moving = step.get('moving')
    max_slots = spec['maxSlots']
    show_zero = bool(spec.get('showZeroSlot'))

    parts = [f'<text class="fig-muted" x="12" y="20">{_esc(_step_label(spec, k))}</text>']
    vars_text = step.get('vars')
    if vars_text:
        parts.append(f'<text class="fig-muted" x="588" y="20" text-anchor="end">{_esc(vars_text)}</text>')

    if active == 0:
        empty_y = (arr_y // 2) + 6
        parts.append(f'<text class="fig-muted" x="300" y="{empty_y}" text-anchor="middle">(빈 힙)</text>')
    else:
        for i in range(2, active + 1):
            parts.append(_edge(i >> 1, i))
        for j in range(1, active + 1):
            px, py = TREE_POS[j]
            cls = 'fig-danger' if j in danger else ('fig-accent' if j in hi else 'fig-ink')
            parts.append(f'<circle class="{cls}" cx="{_num(px)}" cy="{_num(py)}" r="{RAD}"/>')
            if moving == j:
                ring_cls = 'fig-danger' if j in danger else 'fig-accent'
                parts.append(f'<circle class="{ring_cls}" cx="{_num(px)}" cy="{_num(py)}" r="{RAD + 5}"/>')
            parts.append(f'<text class="fig-text" x="{_num(px)}" y="{_num(py + 4.5)}" text-anchor="middle">{_esc(arr[j - 1])}</text>')
            lx = px - 23 if j % 2 == 0 else px + 23
            parts.append(f'<text class="fig-muted" x="{_num(lx)}" y="{_num(py - 11)}" text-anchor="middle">{j}</text>')

    # Array row
    parts.append(f'<text class="fig-muted" x="12" y="{arr_y + 21}">배열</text>')
    cols = max_slots + (1 if show_zero else 0)
    gap = 4
    avail = 524
    cell_w = min(42, (avail - (cols - 1) * gap) / max(1, cols))
    start_x = 64.0
    col_idx = 0
    if show_zero:
        x = start_x
        parts.append(
            f'<rect class="fig-ink" stroke-dasharray="4 3" x="{_num(x)}" y="{arr_y}" '
            f'width="{_num(cell_w)}" height="32" rx="4"/>'
        )
        parts.append(f'<text class="fig-muted" x="{_num(x + cell_w / 2)}" y="{arr_y + 47}" text-anchor="middle">0</text>')
        col_idx = 1
    for c in range(1, max_slots + 1):
        x = start_x + col_idx * (cell_w + gap)
        col_idx += 1
        in_active = c <= active
        in_arr = c <= len(arr)
        if c in danger:
            cls = 'fig-danger'
        elif c in hi and in_arr:
            cls = 'fig-accent'
        else:
            cls = 'fig-ink'
        dash = ' stroke-dasharray="4 3"' if (not in_active and in_arr) else ''
        parts.append(
            f'<rect class="{cls}"{dash} x="{_num(x)}" y="{arr_y}" '
            f'width="{_num(cell_w)}" height="32" rx="4"/>'
        )
        if in_arr:
            tcls = 'fig-text' if in_active else 'fig-muted'
            parts.append(f'<text class="{tcls}" x="{_num(x + cell_w / 2)}" y="{arr_y + 21}" text-anchor="middle">{_esc(arr[c - 1])}</text>')
        parts.append(f'<text class="fig-muted" x="{_num(x + cell_w / 2)}" y="{arr_y + 47}" text-anchor="middle">{c}</text>')

    # Optional output / sorted row
    if has_out:
        out_vals = step.get('out') or []
        out_label = step.get('outLabel') or spec.get('outLabel') or '꺼낸 값'
        parts.append(f'<text class="fig-muted" x="12" y="{out_y + 21}">{_esc(out_label)}</text>')
        out_slots = max(max_slots, len(out_vals), 1)
        out_w = min(42, (avail - (out_slots - 1) * gap) / out_slots)
        for i in range(out_slots):
            x = start_x + i * (out_w + gap)
            filled = i < len(out_vals) and out_vals[i] is not None and out_vals[i] != ''
            cls = 'fig-accent' if filled else 'fig-ink'
            parts.append(f'<rect class="{cls}" x="{_num(x)}" y="{out_y}" width="{_num(out_w)}" height="32" rx="4"/>')
            if filled:
                parts.append(f'<text class="fig-text" x="{_num(x + out_w / 2)}" y="{out_y + 21}" text-anchor="middle">{_esc(out_vals[i])}</text>')

    arr_desc = ', '.join(str(v) for v in arr[:active]) if active else '비어 있음'
    aria = f'{spec["title"]} {_step_label(spec, k)} 단계. 힙 배열(1번부터): {arr_desc}. {step["msg"]}'
    attr = ' data-widget-svg=""' if interactive else ''
    return f'<svg id="{_esc(svg_id)}"{attr} viewBox="0 0 600 {total_h}" role="img" aria-label="{_esc(aria)}">{"".join(parts)}</svg>'


def _key_indices(spec: dict) -> list[int]:
    steps = spec['steps']
    keys = [i for i, s in enumerate(steps) if s.get('key')]
    if not keys:
        if len(steps) <= 3:
            keys = list(range(len(steps)))
        else:
            keys = [0, len(steps) // 2, len(steps) - 1]
    return keys


def render_widget_html(spec: dict) -> str:
    wid = spec['id']
    steps = spec['steps']
    s0 = steps[0]
    arr0 = '[' + ', '.join(str(v) for v in s0['arr'][:s0.get('activeSize', len(s0['arr']))]) + ']'
    legend_items = spec.get('legend') or [
        {'cls': 'fit', 'text': '강조색 테두리 원·칸: 이번 단계에서 비교·교환한 값'},
        {'cls': 'fit', 'text': '한 겹 더 두른 원: 지금 이동 중인 값'},
    ]
    legend_html = ''.join(
        f'<span><span class="sw {_esc(item.get("cls", "fit"))}"></span>{_esc(item["text"])}</span>'
        for item in legend_items
    )

    static_figs = []
    for n, idx in enumerate(_key_indices(spec), 1):
        svg = render_heap_step_svg(spec, idx, f'widget-{wid}-static-{n}', interactive=False)
        static_figs.append(
            f'<figure class="figure">{svg}'
            f'<figcaption>{_esc(_step_label(spec, idx))} — {_esc(steps[idx]["msg"])}</figcaption></figure>'
        )

    rows = []
    for idx, st in enumerate(steps):
        active = st.get('activeSize', len(st['arr']))
        a_txt = '[' + ', '.join(str(v) for v in st['arr'][:active]) + ']'
        rows.append(
            f'<tr><td>{_esc(_step_label(spec, idx))}</td>'
            f'<td>{_esc(st["msg"])}</td>'
            f'<td><code>{_esc(a_txt)}</code></td></tr>'
        )

    init_svg = render_heap_step_svg(spec, 0, f'widget-{wid}-plot', interactive=True)
    return (
        f'<div class="widget" id="widget-{_esc(wid)}" data-widget="heap-trace" data-widget-id="{_esc(wid)}">'
        f'<h4>직접 해 보기: {_esc(spec["title"])}</h4>'
        f'<p class="widget-help">{_esc(spec["help"])}</p>'
        f'<div class="controls widget-controls">'
        f'<button class="btn btn-ghost widget-btn" type="button" data-widget-reset="" disabled>처음부터</button>'
        f'<button class="btn btn-ghost widget-btn" type="button" data-widget-prev="" disabled>이전</button>'
        f'<button class="btn btn-primary widget-btn" type="button" data-widget-next="">다음</button>'
        f'<span class="widget-step-count" data-widget-count="">0/{len(steps) - 1}</span>'
        f'</div>'
        f'{init_svg}'
        f'<p class="readout">지금 상태: <b data-widget-out="">{_esc(s0["msg"])} 배열 {_esc(arr0)}</b></p>'
        f'<p class="legend">{legend_html}</p>'
        f'<div class="widget-static" hidden>'
        f'{"".join(static_figs)}'
        f'<div class="table-wrap"><table><thead><tr><th>단계</th><th>동작</th><th>힙 배열(1번부터)</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
        f'</div>'
        f'</div>'
    )


def find_slot_ids(fragment: str) -> list[str]:
    return SLOT_RE.findall(fragment)


def expand_widgets(fragments: dict[str, str], widgets: dict[str, dict]) -> dict[str, str]:
    referenced: list[str] = []
    expanded: dict[str, str] = {}
    for pid, text in fragments.items():
        ids = find_slot_ids(text)
        referenced.extend(ids)
        def repl(match: re.Match) -> str:
            wid = match.group(1)
            if wid not in widgets:
                raise ExplainError(f'{pid}: 위젯 JSON 없음: {wid}')
            return render_widget_html(widgets[wid])
        expanded[pid] = SLOT_RE.sub(repl, text)
    if len(referenced) != len(set(referenced)):
        raise ExplainError('중복 위젯 슬롯 ID가 있어요')
    unused = sorted(set(widgets) - set(referenced))
    if unused:
        raise ExplainError('사용하지 않는 위젯 JSON: ' + ', '.join(unused))
    return expanded
