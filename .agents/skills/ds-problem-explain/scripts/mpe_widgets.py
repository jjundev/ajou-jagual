"""Declarative interactive widgets for problem explanations (v1).

Supported kinds:
- heap-trace: binary heap tree + 1-based array (+ optional output row)
- huffman-trace: priority queue pool + merging Huffman tree with 0/1 edges
- graph-trace: graph (undirected/directed, weighted) + state table + aux row
- sort-trace: array bars/cells + pointers + active range + optional aux array
- radix-trace: list row + 0..9 digit buckets (queue/stack)
- hash-trace: bucket/slot table (open addressing / multi-slot / chaining)
- bst-trace: input key queue + binary search tree comparison path & insertion
"""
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
SUPPORTED_KINDS = frozenset({
    'heap-trace',
    'huffman-trace',
    'graph-trace',
    'sort-trace',
    'radix-trace',
    'hash-trace',
    'bst-trace',
})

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


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _step_label(spec: dict, k: int) -> str:
    steps = spec['steps']
    tag = steps[k]['tag']
    return tag if k == 0 else f'{k}/{len(steps) - 1} · {tag}'


def _arrow_poly(x1: float, y1: float, x2: float, y2: float, cls: str, size: float = 7.0) -> str:
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy) or 1.0
    ux, uy = dx / dist, dy / dist
    bx, by = x2 - ux * size, y2 - uy * size
    px, py = -uy * (size * 0.45), ux * (size * 0.45)
    pts = f'{_num(x2)},{_num(y2)} {_num(bx + px)},{_num(by + py)} {_num(bx - px)},{_num(by - py)}'
    return f'<polygon class="{cls}" points="{pts}" fill="currentColor" stroke="none"/>'


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_widget(spec: dict, expected_id: str | None = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(spec, dict):
        return ['위젯 JSON은 객체여야 해요']
    if spec.get('version') != 1:
        errors.append('위젯 version은 1이어야 해요')
    kind = spec.get('kind')
    if kind not in SUPPORTED_KINDS:
        errors.append(f'지원하지 않는 위젯 kind: {kind}')
    wid = spec.get('id')
    if not isinstance(wid, str) or not WIDGET_ID_RE.fullmatch(wid):
        errors.append('위젯 id는 소문자·숫자·하이픈 형식이어야 해요')
    elif expected_id is not None and wid != expected_id:
        errors.append(f'파일명({expected_id})과 위젯 id({wid}) 불일치')
    for field in ('title', 'help'):
        if not isinstance(spec.get(field), str) or not spec[field].strip():
            errors.append(f'위젯 {field} 필요')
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

    if kind == 'heap-trace':
        _validate_heap(spec, errors)
    elif kind == 'huffman-trace':
        _validate_huffman(spec, errors)
    elif kind == 'graph-trace':
        _validate_graph(spec, errors)
    elif kind == 'sort-trace':
        _validate_sort(spec, errors)
    elif kind == 'radix-trace':
        _validate_radix(spec, errors)
    elif kind == 'hash-trace':
        _validate_hash(spec, errors)
    elif kind == 'bst-trace':
        _validate_bst(spec, errors)
    return errors


def _validate_heap(spec: dict, errors: list[str]) -> None:
    max_slots = spec.get('maxSlots')
    if not _is_int(max_slots) or not 1 <= max_slots <= 15:
        errors.append('maxSlots는 1~15 정수여야 해요')
    for idx, step in enumerate(spec['steps']):
        if not isinstance(step, dict):
            continue
        arr = step.get('arr')
        if not isinstance(arr, list) or (_is_int(max_slots) and len(arr) > max_slots):
            errors.append(f'step[{idx}].arr 길이 오류')
        active = step.get('activeSize')
        if active is not None:
            if not _is_int(active) or not 0 <= active <= len(arr or []):
                errors.append(f'step[{idx}].activeSize 범위 오류')
        for key in ('hi', 'danger'):
            vals = step.get(key, [])
            if not isinstance(vals, list) or any(not _is_int(v) or v < 1 for v in vals):
                errors.append(f'step[{idx}].{key}는 1-based 정수 배열이어야 해요')
        moving = step.get('moving')
        if moving is not None and (not _is_int(moving) or moving < 1):
            errors.append(f'step[{idx}].moving은 1-based 정수 또는 null이어야 해요')
        out = step.get('out')
        if out is not None and not isinstance(out, list):
            errors.append(f'step[{idx}].out은 배열이어야 해요')


def _validate_huffman(spec: dict, errors: list[str]) -> None:
    for idx, step in enumerate(spec['steps']):
        if not isinstance(step, dict):
            continue
        if 'pool' in step and not isinstance(step['pool'], list):
            errors.append(f'step[{idx}].pool은 배열이어야 해요')
        nodes = step.get('nodes')
        if not isinstance(nodes, list):
            errors.append(f'step[{idx}].nodes는 배열이어야 해요')
            continue
        nids = set()
        for n in nodes:
            if not isinstance(n, dict) or 'id' not in n or 'x' not in n or 'y' not in n:
                errors.append(f'step[{idx}].nodes 항목에 id/x/y 필요')
            else:
                nids.add(str(n['id']))
        edges = step.get('edges', [])
        if not isinstance(edges, list):
            errors.append(f'step[{idx}].edges는 배열이어야 해요')
        else:
            for e in edges:
                if not isinstance(e, dict) or str(e.get('from')) not in nids or str(e.get('to')) not in nids:
                    errors.append(f'step[{idx}].edges의 from/to가 nodes에 없어요')


def _validate_graph(spec: dict, errors: list[str]) -> None:
    nodes = spec.get('nodes')
    if not isinstance(nodes, list) or not nodes:
        errors.append('graph-trace에는 비어 있지 않은 nodes 배열이 필요해요')
        return
    nids = set()
    for n in nodes:
        if not isinstance(n, dict) or 'id' not in n or 'x' not in n or 'y' not in n:
            errors.append('nodes 항목에 id/x/y 필요')
        else:
            nids.add(str(n['id']))
    edges = spec.get('edges', [])
    if not isinstance(edges, list):
        errors.append('edges는 배열이어야 해요')
    else:
        for e in edges:
            if not isinstance(e, dict) or str(e.get('u')) not in nids or str(e.get('v')) not in nids:
                errors.append('edges의 u/v가 nodes에 없어요')
    for idx, step in enumerate(spec['steps']):
        if not isinstance(step, dict):
            continue
        if 'rows' in step and not isinstance(step['rows'], list):
            errors.append(f'step[{idx}].rows는 2차원 배열이어야 해요')


def _validate_sort(spec: dict, errors: list[str]) -> None:
    for idx, step in enumerate(spec['steps']):
        if not isinstance(step, dict):
            continue
        arr = step.get('arr')
        if not isinstance(arr, list) or not arr:
            errors.append(f'step[{idx}].arr는 비어 있지 않은 배열이어야 해요')
            continue
        for key in ('hi', 'done', 'danger'):
            vals = step.get(key, [])
            if not isinstance(vals, list) or any(not _is_int(v) or not 0 <= v < len(arr) for v in vals):
                errors.append(f'step[{idx}].{key}는 0-based 인덱스 배열이어야 해요')


def _validate_radix(spec: dict, errors: list[str]) -> None:
    for idx, step in enumerate(spec['steps']):
        if not isinstance(step, dict):
            continue
        if not isinstance(step.get('arr'), list):
            errors.append(f'step[{idx}].arr는 배열이어야 해요')
        buckets = step.get('buckets')
        if not isinstance(buckets, list) or len(buckets) != 10 or any(not isinstance(b, list) for b in buckets):
            errors.append(f'step[{idx}].buckets는 길이 10의 2차원 배열이어야 해요')


def _validate_hash(spec: dict, errors: list[str]) -> None:
    size = spec.get('size')
    if not _is_int(size) or not 2 <= size <= 20:
        errors.append('hash-trace의 size는 2~20 정수여야 해요')
        return
    spb = spec.get('slotsPerBucket', 1)
    if not _is_int(spb) or not 1 <= spb <= 4:
        errors.append('slotsPerBucket은 1~4 정수여야 해요')
    for idx, step in enumerate(spec['steps']):
        if not isinstance(step, dict):
            continue
        tbl = step.get('table')
        if not isinstance(tbl, list) or len(tbl) != size:
            errors.append(f'step[{idx}].table 길이는 size({size})와 같아야 해요')


def _validate_bst(spec: dict, errors: list[str]) -> None:
    queue = spec.get('queue')
    if queue is not None and not isinstance(queue, list):
        errors.append('bst-trace의 queue는 배열이어야 해요')
    for idx, step in enumerate(spec['steps']):
        if not isinstance(step, dict):
            continue
        nodes = step.get('nodes')
        if not isinstance(nodes, list):
            errors.append(f'step[{idx}].nodes는 배열이어야 해요')
            continue
        nids = set()
        for n in nodes:
            if not isinstance(n, dict) or 'id' not in n or 'x' not in n or 'y' not in n:
                errors.append(f'step[{idx}].nodes 항목에 id/x/y 필요')
            else:
                nids.add(str(n['id']))
        edges = step.get('edges', [])
        if not isinstance(edges, list):
            errors.append(f'step[{idx}].edges는 배열이어야 해요')
        else:
            for e in edges:
                if not isinstance(e, dict) or str(e.get('from')) not in nids or str(e.get('to')) not in nids:
                    errors.append(f'step[{idx}].edges의 from/to가 nodes에 없어요')
        qdone = step.get('queueDone')
        if qdone is not None and (not _is_int(qdone) or qdone < 0):
            errors.append(f'step[{idx}].queueDone은 0 이상 정수여야 해요')
        qcur = step.get('queueCur')
        if qcur is not None and (not _is_int(qcur) or qcur < 0):
            errors.append(f'step[{idx}].queueCur는 0 이상 정수 또는 null이어야 해요')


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


# ---------------------------------------------------------------------------
# Kind 1: heap-trace
# ---------------------------------------------------------------------------

def _heap_metrics(spec: dict) -> tuple[int, int, int, bool]:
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


def _heap_edge(a: int, b: int) -> str:
    px, py = TREE_POS[a]
    cx, cy = TREE_POS[b]
    dx, dy = cx - px, cy - py
    dist = math.hypot(dx, dy) or 1.0
    ux, uy = dx / dist, dy / dist
    return (
        f'<line class="fig-ink" x1="{_num(px + ux * RAD)}" y1="{_num(py + uy * RAD)}" '
        f'x2="{_num(cx - ux * RAD)}" y2="{_num(cy - uy * RAD)}"/>'
    )


def render_heap_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    arr_y, out_y, total_h, has_out = _heap_metrics(spec)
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
            parts.append(_heap_edge(i >> 1, i))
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


# ---------------------------------------------------------------------------
# Kind 2: huffman-trace
# ---------------------------------------------------------------------------

def render_huffman_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    step = spec['steps'][k]
    height = int(spec.get('height') or 290)
    parts = [f'<text class="fig-muted" x="12" y="20">{_esc(_step_label(spec, k))}</text>']
    if step.get('vars'):
        parts.append(f'<text class="fig-muted" x="588" y="20" text-anchor="end">{_esc(step["vars"])}</text>')

    pool = step.get('pool') or []
    pool_hi = set(step.get('poolHi') or [])
    pool_danger = set(step.get('poolDanger') or [])
    if pool:
        parts.append('<text class="fig-muted" x="12" y="48">최소 힙</text>')
        avail = 516
        gap = 5
        bw = min(64, (avail - max(0, len(pool) - 1) * gap) / max(1, len(pool)))
        sx = 70.0
        for i, item in enumerate(pool):
            x = sx + i * (bw + gap)
            cls = 'fig-danger' if i in pool_danger else ('fig-accent' if i in pool_hi else 'fig-ink')
            parts.append(f'<rect class="{cls}" x="{_num(x)}" y="31" width="{_num(bw)}" height="24" rx="4"/>')
            parts.append(f'<text class="fig-text" x="{_num(x + bw / 2)}" y="47" text-anchor="middle" font-size="11">{_esc(item)}</text>')

    nodes = step.get('nodes') or []
    nmap = {str(n['id']): n for n in nodes}
    r = 15.0
    for e in step.get('edges') or []:
        nf = nmap[str(e['from'])]
        nt = nmap[str(e['to'])]
        x1, y1 = float(nf['x']), float(nf['y'])
        x2, y2 = float(nt['x']), float(nt['y'])
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        cls = 'fig-danger' if e.get('danger') else ('fig-accent' if e.get('hi') else 'fig-ink')
        sw = ' stroke-width="2.4"' if e.get('hi') else ''
        parts.append(
            f'<line class="{cls}"{sw} x1="{_num(x1 + ux * r)}" y1="{_num(y1 + uy * r)}" '
            f'x2="{_num(x2 - ux * r)}" y2="{_num(y2 - uy * r)}"/>'
        )
        bit = e.get('bit')
        if bit is not None and str(bit) != '':
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ox = -9 if x2 < x1 else 9
            parts.append(f'<text class="fig-muted" x="{_num(mx + ox)}" y="{_num(my - 2)}" text-anchor="middle" font-size="11">{_esc(bit)}</text>')

    for n in nodes:
        x, y = float(n['x']), float(n['y'])
        cls = 'fig-danger' if n.get('danger') else ('fig-accent' if n.get('hi') else 'fig-ink')
        lbl = str(n.get('label', n['id']))
        if n.get('leaf'):
            w = max(34, min(58, len(lbl) * 7.5 + 12))
            parts.append(f'<rect class="{cls}" x="{_num(x - w / 2)}" y="{_num(y - 13)}" width="{_num(w)}" height="26" rx="5"/>')
        else:
            parts.append(f'<circle class="{cls}" cx="{_num(x)}" cy="{_num(y)}" r="{_num(r)}"/>')
        parts.append(f'<text class="fig-text" x="{_num(x)}" y="{_num(y + 4.5)}" text-anchor="middle" font-size="11.5">{_esc(lbl)}</text>')

    aria = f'{spec["title"]} {_step_label(spec, k)} 단계. {step["msg"]}'
    attr = ' data-widget-svg=""' if interactive else ''
    return f'<svg id="{_esc(svg_id)}"{attr} viewBox="0 0 600 {height}" role="img" aria-label="{_esc(aria)}">{"".join(parts)}</svg>'


# ---------------------------------------------------------------------------
# Kind 3: graph-trace
# ---------------------------------------------------------------------------

def _graph_edge_key(e: dict) -> str:
    return str(e.get('id') or f'{e["u"]}-{e["v"]}')


def _graph_metrics(spec: dict) -> tuple[int, int, int, int, bool]:
    gh = int(spec.get('graphHeight') or 230)
    trows = spec.get('tableRows') or []
    has_aux = any(s.get('aux') is not None for s in spec['steps'])
    table_y = gh + 10
    row_h = 26
    table_h = (20 + len(trows) * row_h) if trows else 0
    aux_y = table_y + table_h + (10 if trows else 0)
    total_h = (aux_y + 38) if has_aux else (table_y + table_h + 10)
    return gh, table_y, aux_y, total_h, has_aux


def render_graph_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    gh, table_y, aux_y, total_h, has_aux = _graph_metrics(spec)
    step = spec['steps'][k]
    directed = bool(spec.get('directed'))
    nodes = spec['nodes']
    nmap = {str(n['id']): n for n in nodes}
    active_n = set(str(x) for x in (step.get('activeNodes') or []))
    done_n = set(str(x) for x in (step.get('doneNodes') or []))
    danger_n = set(str(x) for x in (step.get('dangerNodes') or []))
    active_e = set(str(x) for x in (step.get('activeEdges') or []))
    done_e = set(str(x) for x in (step.get('doneEdges') or []))
    danger_e = set(str(x) for x in (step.get('dangerEdges') or []))
    node_sub = step.get('nodeSub') or {}

    parts = [f'<text class="fig-muted" x="12" y="19">{_esc(_step_label(spec, k))}</text>']
    if step.get('vars'):
        parts.append(f'<text class="fig-muted" x="588" y="19" text-anchor="end">{_esc(step["vars"])}</text>')

    r = float(spec.get('nodeRadius') or 15)
    for e in spec.get('edges') or []:
        ek = _graph_edge_key(e)
        ek_rev = f'{e["v"]}-{e["u"]}'
        u_id, v_id = str(e['u']), str(e['v'])
        nu, nv = nmap[u_id], nmap[v_id]
        x1, y1 = float(nu['x']), float(nu['y'])
        x2, y2 = float(nv['x']), float(nv['y'])
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        sx, sy = x1 + ux * r, y1 + uy * r
        ex, ey = x2 - ux * (r + (2 if directed else 0)), y2 - uy * (r + (2 if directed else 0))

        is_danger = ek in danger_e or (not directed and ek_rev in danger_e)
        is_active = ek in active_e or (not directed and ek_rev in active_e)
        is_done = ek in done_e or (not directed and ek_rev in done_e)
        if is_danger:
            cls, extra = 'fig-danger', ' stroke-dasharray="4 3" stroke-width="2.2"'
        elif is_active:
            cls, extra = 'fig-accent', ' stroke-width="2.8"'
        elif is_done:
            cls, extra = 'fig-accent', ' stroke-width="2.2"'
        else:
            cls, extra = 'fig-ink', ' opacity="0.55"'
        parts.append(f'<line class="{cls}"{extra} x1="{_num(sx)}" y1="{_num(sy)}" x2="{_num(ex)}" y2="{_num(ey)}"/>')
        if directed:
            parts.append(_arrow_poly(sx, sy, ex, ey, cls, 7.0))
        w = e.get('w')
        if w is not None and str(w) != '':
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            nx, ny = -uy * 9, ux * 9
            wcls = 'fig-text-danger' if is_danger else ('fig-text-accent' if (is_active or is_done) else 'fig-muted')
            parts.append(f'<text class="{wcls}" x="{_num(mx + nx)}" y="{_num(my + ny + 3)}" text-anchor="middle" font-size="11">{_esc(w)}</text>')

    for n in nodes:
        nid = str(n['id'])
        x, y = float(n['x']), float(n['y'])
        lbl = str(n.get('label', nid))
        if nid in danger_n:
            cls = 'fig-danger'
        elif nid in active_n or nid in done_n:
            cls = 'fig-accent'
        else:
            cls = 'fig-ink'
        parts.append(f'<circle class="{cls}" cx="{_num(x)}" cy="{_num(y)}" r="{_num(r)}"/>')
        if nid in active_n:
            parts.append(f'<circle class="{cls}" cx="{_num(x)}" cy="{_num(y)}" r="{_num(r + 4.5)}"/>')
        parts.append(f'<text class="fig-text" x="{_num(x)}" y="{_num(y + 4)}" text-anchor="middle" font-size="11.5">{_esc(lbl)}</text>')
        sub = node_sub.get(nid)
        if sub is not None and str(sub) != '':
            parts.append(f'<text class="fig-muted" x="{_num(x)}" y="{_num(y + r + 13)}" text-anchor="middle" font-size="10.5">{_esc(sub)}</text>')

    # Optional state table
    tcols = spec.get('tableCols') or []
    trows = spec.get('tableRows') or []
    rows_data = step.get('rows') or []
    row_hi = step.get('rowHi') or []
    if tcols and trows:
        start_x = 76.0
        avail = 512.0
        cw = avail / len(tcols)
        for ci, cname in enumerate(tcols):
            cx = start_x + ci * cw + cw / 2
            parts.append(f'<text class="fig-muted" x="{_num(cx)}" y="{table_y + 13}" text-anchor="middle" font-size="11">{_esc(cname)}</text>')
        for ri, rname in enumerate(trows):
            ry = table_y + 19 + ri * 26
            parts.append(f'<text class="fig-muted" x="12" y="{ry + 16}" font-size="11">{_esc(rname)}</text>')
            vals = rows_data[ri] if ri < len(rows_data) else []
            hi_set = set(row_hi[ri]) if ri < len(row_hi) else set()
            for ci in range(len(tcols)):
                x = start_x + ci * cw + 1.5
                cls = 'fig-accent' if ci in hi_set else 'fig-ink'
                parts.append(f'<rect class="{cls}" x="{_num(x)}" y="{ry}" width="{_num(cw - 3)}" height="23" rx="3"/>')
                val = vals[ci] if ci < len(vals) else ''
                parts.append(f'<text class="fig-text" x="{_num(x + (cw - 3) / 2)}" y="{ry + 15.5}" text-anchor="middle" font-size="11">{_esc(val)}</text>')

    if has_aux:
        aux_vals = step.get('aux') or []
        aux_lbl = step.get('auxLabel') or spec.get('auxLabel') or '순서'
        parts.append(f'<text class="fig-muted" x="12" y="{aux_y + 18}" font-size="11">{_esc(aux_lbl)}</text>')
        if not aux_vals:
            parts.append(f'<text class="fig-muted" x="76" y="{aux_y + 18}" font-size="11">(비어 있음)</text>')
        else:
            avail = 512.0
            gap = 4
            bw = min(48, (avail - max(0, len(aux_vals) - 1) * gap) / len(aux_vals))
            for i, val in enumerate(aux_vals):
                x = 76.0 + i * (bw + gap)
                parts.append(f'<rect class="fig-accent" x="{_num(x)}" y="{aux_y + 2}" width="{_num(bw)}" height="24" rx="4"/>')
                parts.append(f'<text class="fig-text" x="{_num(x + bw / 2)}" y="{aux_y + 18}" text-anchor="middle" font-size="11">{_esc(val)}</text>')

    aria = f'{spec["title"]} {_step_label(spec, k)} 단계. {step["msg"]}'
    attr = ' data-widget-svg=""' if interactive else ''
    return f'<svg id="{_esc(svg_id)}"{attr} viewBox="0 0 600 {total_h}" role="img" aria-label="{_esc(aria)}">{"".join(parts)}</svg>'


# ---------------------------------------------------------------------------
# Kind 4: sort-trace
# ---------------------------------------------------------------------------

def _sort_metrics(spec: dict) -> tuple[int, int, int, bool]:
    has_ptrs = any(s.get('pointers') for s in spec['steps'])
    has_aux = any(s.get('aux') is not None for s in spec['steps'])
    has_groups = any(s.get('groups') for s in spec['steps'])
    arr_y = 66 if has_ptrs else 46
    aux_y = arr_y + (76 if has_groups else 62)
    total_h = (aux_y + 54) if has_aux else (arr_y + (80 if has_groups else 62))
    return arr_y, aux_y, total_h, has_aux


def render_sort_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    arr_y, aux_y, total_h, has_aux = _sort_metrics(spec)
    step = spec['steps'][k]
    arr = step['arr']
    n = len(arr)
    idx_base = int(spec.get('indexBase') or 0)
    hi = set(step.get('hi') or [])
    done = set(step.get('done') or [])
    danger = set(step.get('danger') or [])

    parts = [f'<text class="fig-muted" x="12" y="20">{_esc(_step_label(spec, k))}</text>']
    if step.get('vars'):
        parts.append(f'<text class="fig-muted" x="588" y="20" text-anchor="end">{_esc(step["vars"])}</text>')

    avail = 524.0
    gap = 4.0
    cw = min(50.0, (avail - max(0, n - 1) * gap) / max(1, n))
    total_w = n * cw + max(0, n - 1) * gap
    start_x = 64.0 + max(0.0, (avail - total_w) / 2)

    # Optional active range bracket
    rng = step.get('range')
    if isinstance(rng, list) and len(rng) == 2:
        rx1 = start_x + rng[0] * (cw + gap)
        rx2 = start_x + rng[1] * (cw + gap) + cw
        ry = arr_y - 8
        parts.append(
            f'<path class="fig-accent" d="M{_num(rx1)},{_num(ry + 5)} L{_num(rx1)},{_num(ry)} '
            f'L{_num(rx2)},{_num(ry)} L{_num(rx2)},{_num(ry + 5)}"/>'
        )

    # Optional pointers above cells
    ptrs = step.get('pointers') or []
    if isinstance(ptrs, dict):
        ptrs = [{'idx': int(ik), 'label': iv} for ik, iv in ptrs.items()]
    ptr_by_idx: dict[int, list[str]] = {}
    for p in ptrs:
        ptr_by_idx.setdefault(int(p['idx']), []).append(str(p['label']))
    for pidx, labels in ptr_by_idx.items():
        if 0 <= pidx < n:
            cx = start_x + pidx * (cw + gap) + cw / 2
            pcls = 'fig-text-danger' if pidx in danger else 'fig-text-accent'
            parts.append(f'<text class="{pcls}" x="{_num(cx)}" y="{arr_y - 14}" text-anchor="middle" font-size="11">{_esc("/".join(labels))}</text>')

    parts.append(f'<text class="fig-muted" x="12" y="{arr_y + 22}">배열</text>')
    for i, val in enumerate(arr):
        x = start_x + i * (cw + gap)
        if i in danger:
            cls = 'fig-danger'
        elif i in hi or i in done:
            cls = 'fig-accent'
        else:
            cls = 'fig-ink'
        extra = ' stroke-width="2.4"' if i in hi or i in danger else ''
        dash = ' stroke-dasharray="4 2"' if (i in done and i not in hi and i not in danger) else ''
        parts.append(f'<rect class="{cls}"{extra}{dash} x="{_num(x)}" y="{arr_y}" width="{_num(cw)}" height="34" rx="4"/>')
        parts.append(f'<text class="fig-text" x="{_num(x + cw / 2)}" y="{arr_y + 22}" text-anchor="middle">{_esc(val)}</text>')
        parts.append(f'<text class="fig-muted" x="{_num(x + cw / 2)}" y="{arr_y + 49}" text-anchor="middle" font-size="11">{i + idx_base}</text>')

    # Optional shell-sort gap group arcs
    for g in step.get('groups') or []:
        if len(g) >= 2:
            for a, b in zip(g, g[1:]):
                x1 = start_x + a * (cw + gap) + cw / 2
                x2 = start_x + b * (cw + gap) + cw / 2
                ym = arr_y + 66
                parts.append(
                    f'<path class="fig-accent" d="M{_num(x1)},{_num(arr_y + 53)} Q{_num((x1 + x2) / 2)},{_num(ym)} {_num(x2)},{_num(arr_y + 53)}"/>'
                )

    if has_aux:
        aux = step.get('aux') or []
        aux_hi = set(step.get('auxHi') or [])
        aux_lbl = step.get('auxLabel') or spec.get('auxLabel') or '임시'
        parts.append(f'<text class="fig-muted" x="12" y="{aux_y + 22}">{_esc(aux_lbl)}</text>')
        m = max(len(aux), n, 1)
        aw = min(50.0, (avail - max(0, m - 1) * gap) / m)
        ax0 = 64.0 + max(0.0, (avail - (m * aw + max(0, m - 1) * gap)) / 2)
        for i in range(m):
            x = ax0 + i * (aw + gap)
            filled = i < len(aux) and aux[i] is not None and aux[i] != ''
            cls = 'fig-accent' if (i in aux_hi or filled) else 'fig-ink'
            parts.append(f'<rect class="{cls}" x="{_num(x)}" y="{aux_y}" width="{_num(aw)}" height="32" rx="4"/>')
            if filled:
                parts.append(f'<text class="fig-text" x="{_num(x + aw / 2)}" y="{aux_y + 21}" text-anchor="middle">{_esc(aux[i])}</text>')

    arr_desc = '[' + ', '.join(str(v) for v in arr) + ']'
    aria = f'{spec["title"]} {_step_label(spec, k)} 단계. 배열: {arr_desc}. {step["msg"]}'
    attr = ' data-widget-svg=""' if interactive else ''
    return f'<svg id="{_esc(svg_id)}"{attr} viewBox="0 0 600 {total_h}" role="img" aria-label="{_esc(aria)}">{"".join(parts)}</svg>'


# ---------------------------------------------------------------------------
# Kind 5: radix-trace
# ---------------------------------------------------------------------------

def render_radix_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    step = spec['steps'][k]
    arr = step['arr']
    arr_hi = set(step.get('arrHi') or [])
    buckets = step['buckets']
    b_hi = set(step.get('bucketHi') or [])
    b_danger = set(step.get('bucketDanger') or [])
    max_depth = max([len(b) for s in spec['steps'] for b in s['buckets']] + [3])
    slot_h = 22
    b_top = 98
    b_h = max_depth * slot_h + 10
    total_h = b_top + b_h + 28

    parts = [f'<text class="fig-muted" x="12" y="20">{_esc(_step_label(spec, k))}</text>']
    right_lbl = step.get('vars') or step.get('activeDigit') or ''
    if right_lbl:
        parts.append(f'<text class="fig-muted" x="588" y="20" text-anchor="end">{_esc(right_lbl)}</text>')

    parts.append('<text class="fig-muted" x="12" y="57">리스트</text>')
    n = max(len(arr), 1)
    avail = 520.0
    gap = 4.0
    cw = min(48.0, (avail - (n - 1) * gap) / n)
    for i, val in enumerate(arr):
        x = 68.0 + i * (cw + gap)
        cls = 'fig-accent' if i in arr_hi else 'fig-ink'
        parts.append(f'<rect class="{cls}" x="{_num(x)}" y="36" width="{_num(cw)}" height="30" rx="4"/>')
        parts.append(f'<text class="fig-text" x="{_num(x + cw / 2)}" y="56" text-anchor="middle" font-size="11.5">{_esc(val)}</text>')

    parts.append(f'<text class="fig-muted" x="12" y="{b_top + 18}">버킷</text>')
    bw = 48.0
    bgap = 4.0
    bx0 = 68.0
    for bi in range(10):
        x = bx0 + bi * (bw + bgap)
        cls = 'fig-danger' if bi in b_danger else ('fig-accent' if bi in b_hi else 'fig-ink')
        parts.append(f'<rect class="{cls}" x="{_num(x)}" y="{b_top}" width="{_num(bw)}" height="{b_h}" rx="4"/>')
        for di, val in enumerate(buckets[bi]):
            iy = b_top + 5 + di * slot_h
            parts.append(f'<rect class="{cls}" x="{_num(x + 4)}" y="{iy}" width="{_num(bw - 8)}" height="{slot_h - 3}" rx="3"/>')
            parts.append(f'<text class="fig-text" x="{_num(x + bw / 2)}" y="{iy + 14}" text-anchor="middle" font-size="11">{_esc(val)}</text>')
        parts.append(f'<text class="fig-muted" x="{_num(x + bw / 2)}" y="{b_top + b_h + 16}" text-anchor="middle" font-size="11">{bi}</text>')

    aria = f'{spec["title"]} {_step_label(spec, k)} 단계. {step["msg"]}'
    attr = ' data-widget-svg=""' if interactive else ''
    return f'<svg id="{_esc(svg_id)}"{attr} viewBox="0 0 600 {total_h}" role="img" aria-label="{_esc(aria)}">{"".join(parts)}</svg>'


# ---------------------------------------------------------------------------
# Kind 6: hash-trace
# ---------------------------------------------------------------------------

def render_hash_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    step = spec['steps'][k]
    size = spec['size']
    spb = int(spec.get('slotsPerBucket') or 1)
    mode = spec.get('mode') or 'open'
    tbl = step['table']
    hi = set(step.get('hi') or [])
    probe = set(step.get('probe') or [])

    parts = [f'<text class="fig-muted" x="12" y="20">{_esc(_step_label(spec, k))}</text>']
    if step.get('vars'):
        parts.append(f'<text class="fig-muted" x="588" y="20" text-anchor="end">{_esc(step["vars"])}</text>')
    top_y = 34
    if step.get('curKey'):
        parts.append(f'<text class="fig-text-accent" x="12" y="40" font-size="12">{_esc(step["curKey"])}</text>')
        top_y = 54

    if mode == 'chain':
        max_chain = max([len(c) if isinstance(c, list) else (1 if c not in (None, '') else 0)
                         for s in spec['steps'] for c in s['table']] + [2])
        row_h = 26
        total_h = top_y + size * row_h + 14
        for bi in range(size):
            ry = top_y + bi * row_h
            bcls = 'fig-accent' if bi in hi else ('fig-danger' if bi in probe else 'fig-ink')
            parts.append(f'<rect class="{bcls}" x="16" y="{ry}" width="36" height="22" rx="3"/>')
            parts.append(f'<text class="fig-muted" x="34" y="{ry + 15}" text-anchor="middle" font-size="11">{bi}</text>')
            items = tbl[bi] if isinstance(tbl[bi], list) else ([] if tbl[bi] in (None, '') else [tbl[bi]])
            if not items:
                parts.append(f'<text class="fig-muted" x="64" y="{ry + 15}" font-size="11">NULL</text>')
            else:
                nw = min(68, (500 - max_chain * 14) / max(1, max_chain))
                for ci, val in enumerate(items):
                    nx = 68 + ci * (nw + 16)
                    parts.append(f'<line class="{bcls}" x1="{_num(nx - 14)}" y1="{ry + 11}" x2="{_num(nx)}" y2="{ry + 11}"/>')
                    parts.append(f'<rect class="{bcls}" x="{_num(nx)}" y="{ry}" width="{_num(nw)}" height="22" rx="3"/>')
                    parts.append(f'<text class="fig-text" x="{_num(nx + nw / 2)}" y="{ry + 15}" text-anchor="middle" font-size="11">{_esc(val)}</text>')
    else:
        avail = 568.0
        gap = 3.5
        cw = min(48.0, (avail - (size - 1) * gap) / size)
        start_x = 16.0 + max(0.0, (avail - (size * cw + (size - 1) * gap)) / 2)
        slot_h = 30
        total_h = top_y + spb * (slot_h + 3) + 28
        for bi in range(size):
            x = start_x + bi * (cw + gap)
            is_hi = bi in hi
            is_probe = bi in probe
            cell = tbl[bi]
            vals = cell if isinstance(cell, list) else ([cell] if cell not in (None, '') else [])
            for si in range(spb):
                sy = top_y + si * (slot_h + 3)
                cls = 'fig-accent' if is_hi else ('fig-danger' if is_probe else 'fig-ink')
                dash = ' stroke-dasharray="4 2"' if (is_probe and not is_hi) else ''
                parts.append(f'<rect class="{cls}"{dash} x="{_num(x)}" y="{sy}" width="{_num(cw)}" height="{slot_h}" rx="4"/>')
                if si < len(vals) and vals[si] not in (None, ''):
                    fs = '10' if len(str(vals[si])) >= 5 else '11.5'
                    parts.append(f'<text class="fig-text" x="{_num(x + cw / 2)}" y="{sy + 19}" text-anchor="middle" font-size="{fs}">{_esc(vals[si])}</text>')
            parts.append(f'<text class="fig-muted" x="{_num(x + cw / 2)}" y="{top_y + spb * (slot_h + 3) + 15}" text-anchor="middle" font-size="11">{bi}</text>')

    aria = f'{spec["title"]} {_step_label(spec, k)} 단계. {step["msg"]}'
    attr = ' data-widget-svg=""' if interactive else ''
    return f'<svg id="{_esc(svg_id)}"{attr} viewBox="0 0 600 {total_h}" role="img" aria-label="{_esc(aria)}">{"".join(parts)}</svg>'


# ---------------------------------------------------------------------------
# Kind 7: bst-trace
# ---------------------------------------------------------------------------

def render_bst_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    step = spec['steps'][k]
    height = int(spec.get('height') or 300)
    r = float(spec.get('nodeRadius') or 16)
    parts = [f'<text class="fig-muted" x="12" y="20">{_esc(_step_label(spec, k))}</text>']
    if step.get('vars'):
        parts.append(f'<text class="fig-muted" x="588" y="20" text-anchor="end">{_esc(step["vars"])}</text>')

    queue = spec.get('queue') or []
    if queue:
        qdone = int(step.get('queueDone') or 0)
        qcur = step.get('queueCur')
        parts.append('<text class="fig-muted" x="12" y="49">입력</text>')
        n_q = len(queue)
        avail = 532.0
        gap = 6.0
        bw = min(44.0, (avail - max(0, n_q - 1) * gap) / max(1, n_q))
        sx = 56.0
        for i, item in enumerate(queue):
            x = sx + i * (bw + gap)
            is_cur = (qcur is not None and i == qcur)
            is_done = (i < qdone and not is_cur)
            if is_cur:
                rcls = 'fig-accent'
                extra = ' stroke-width="2.4"'
                tcls = 'fig-text-accent'
            elif is_done:
                rcls = 'fig-ink'
                extra = ' stroke-dasharray="3 2"'
                tcls = 'fig-muted'
            else:
                rcls = 'fig-ink'
                extra = ''
                tcls = 'fig-text'
            parts.append(f'<rect class="{rcls}"{extra} x="{_num(x)}" y="32" width="{_num(bw)}" height="24" rx="4"/>')
            parts.append(f'<text class="{tcls}" x="{_num(x + bw / 2)}" y="48.5" text-anchor="middle" font-size="12">{_esc(item)}</text>')

    nodes = step.get('nodes') or []
    nmap = {str(n['id']): n for n in nodes}
    for e in step.get('edges') or []:
        nf = nmap[str(e['from'])]
        nt = nmap[str(e['to'])]
        x1, y1 = float(nf['x']), float(nf['y'])
        x2, y2 = float(nt['x']), float(nt['y'])
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        is_hi = bool(e.get('hi'))
        is_dashed = bool(e.get('dashed'))
        is_danger = bool(e.get('danger'))
        cls = 'fig-danger' if is_danger else ('fig-accent' if (is_hi or is_dashed) else 'fig-ink')
        sw = ' stroke-width="2.6"' if is_hi else ''
        dash = ' stroke-dasharray="5 3"' if is_dashed else ''
        sx = x1 + ux * r
        sy = y1 + uy * r
        ex = x2 - ux * (r + (2.0 if (is_hi or is_dashed) else 0.0))
        ey = y2 - uy * (r + (2.0 if (is_hi or is_dashed) else 0.0))
        parts.append(f'<line class="{cls}"{sw}{dash} x1="{_num(sx)}" y1="{_num(sy)}" x2="{_num(ex)}" y2="{_num(ey)}"/>')
        if is_hi or is_dashed:
            parts.append(_arrow_poly(sx, sy, ex, ey, cls, 7.0))
        cmp_lbl = e.get('cmp')
        if cmp_lbl is not None and str(cmp_lbl) != '':
            mx = (x1 + x2) / 2.0 + (-16.0 if x2 < x1 else 16.0)
            my = (y1 + y2) / 2.0 - 2.0
            ccls = 'fig-text-danger' if is_danger else ('fig-text-accent' if (is_hi or is_dashed) else 'fig-muted')
            parts.append(f'<text class="{ccls}" x="{_num(mx)}" y="{_num(my)}" text-anchor="middle" font-size="11.5">{_esc(cmp_lbl)}</text>')

    for n in nodes:
        nx, ny = float(n['x']), float(n['y'])
        lbl = str(n.get('label', n['id']))
        is_ghost = bool(n.get('ghost'))
        is_inserted = bool(n.get('inserted'))
        is_hi = bool(n.get('hi'))
        is_danger = bool(n.get('danger'))
        if is_ghost:
            parts.append(f'<circle class="fig-accent" stroke-dasharray="4 3" cx="{_num(nx)}" cy="{_num(ny)}" r="{_num(r)}"/>')
            parts.append(f'<text class="fig-text-accent" x="{_num(nx)}" y="{_num(ny + 4.5)}" text-anchor="middle" font-size="12.5">{_esc(lbl)}</text>')
        else:
            cls = 'fig-danger' if is_danger else ('fig-accent' if (is_hi or is_inserted) else 'fig-ink')
            parts.append(f'<circle class="{cls}" cx="{_num(nx)}" cy="{_num(ny)}" r="{_num(r)}"/>')
            if is_inserted:
                parts.append(f'<circle class="{cls}" cx="{_num(nx)}" cy="{_num(ny)}" r="{_num(r + 4.5)}"/>')
            parts.append(f'<text class="fig-text" x="{_num(nx)}" y="{_num(ny + 4.5)}" text-anchor="middle" font-size="12.5">{_esc(lbl)}</text>')
        sub = n.get('sub')
        if sub is not None and str(sub) != '':
            scls = 'fig-text-danger' if is_danger else ('fig-text-accent' if (is_hi or is_inserted) else 'fig-muted')
            parts.append(f'<text class="{scls}" x="{_num(nx)}" y="{_num(ny - r - 4)}" text-anchor="middle" font-size="10.5">{_esc(sub)}</text>')

    aria = f'{spec["title"]} {_step_label(spec, k)} 단계. {step["msg"]}'
    attr = ' data-widget-svg=""' if interactive else ''
    return f'<svg id="{_esc(svg_id)}"{attr} viewBox="0 0 600 {height}" role="img" aria-label="{_esc(aria)}">{"".join(parts)}</svg>'


# ---------------------------------------------------------------------------
# Dispatcher + Common HTML Wrapper
# ---------------------------------------------------------------------------

def render_step_svg(spec: dict, k: int, svg_id: str, *, interactive: bool = False) -> str:
    kind = spec['kind']
    if kind == 'heap-trace':
        return render_heap_step_svg(spec, k, svg_id, interactive=interactive)
    if kind == 'huffman-trace':
        return render_huffman_step_svg(spec, k, svg_id, interactive=interactive)
    if kind == 'graph-trace':
        return render_graph_step_svg(spec, k, svg_id, interactive=interactive)
    if kind == 'sort-trace':
        return render_sort_step_svg(spec, k, svg_id, interactive=interactive)
    if kind == 'radix-trace':
        return render_radix_step_svg(spec, k, svg_id, interactive=interactive)
    if kind == 'hash-trace':
        return render_hash_step_svg(spec, k, svg_id, interactive=interactive)
    if kind == 'bst-trace':
        return render_bst_step_svg(spec, k, svg_id, interactive=interactive)
    raise ExplainError(f'지원하지 않는 위젯 kind: {kind}')


def _step_summary_text(spec: dict, st: dict) -> str:
    if st.get('summary'):
        return str(st['summary'])
    kind = spec['kind']
    if kind == 'heap-trace':
        active = st.get('activeSize', len(st['arr']))
        return '[' + ', '.join(str(v) for v in st['arr'][:active]) + ']'
    if kind == 'sort-trace':
        return '[' + ', '.join(str(v) for v in st['arr']) + ']'
    if kind == 'radix-trace':
        return '[' + ', '.join(str(v) for v in st['arr']) + ']'
    if kind == 'huffman-trace':
        return ', '.join(str(v) for v in (st.get('pool') or [])) or '(완료)'
    if kind == 'graph-trace':
        if st.get('aux') is not None:
            return '[' + ', '.join(str(v) for v in st['aux']) + ']'
        if st.get('doneNodes'):
            return '확정: ' + ', '.join(str(v) for v in st['doneNodes'])
        return st.get('vars') or '-'
    if kind == 'hash-trace':
        filled = []
        for i, v in enumerate(st['table']):
            if isinstance(v, list):
                if v:
                    filled.append(f'{i}:{"/".join(str(x) for x in v)}')
            elif v not in (None, ''):
                filled.append(f'{i}:{v}')
        return ', '.join(filled) if filled else '(비어 있음)'
    if kind == 'bst-trace':
        real = [str(n.get('label', n['id'])) for n in (st.get('nodes') or []) if not n.get('ghost')]
        return '노드: ' + ', '.join(real) if real else '(빈 트리)'
    return '-'


def _state_col_header(kind: str) -> str:
    return {
        'heap-trace': '힙 배열(1번부터)',
        'huffman-trace': '남은 최소 힙',
        'graph-trace': '상태 요약',
        'sort-trace': '배열 상태',
        'radix-trace': '리스트 상태',
        'hash-trace': '테이블 상태',
        'bst-trace': 'BST 노드 상태',
    }.get(kind, '상태')


def _default_legend(kind: str) -> list[dict]:
    if kind == 'heap-trace':
        return [
            {'cls': 'fit', 'text': '강조색 테두리 원·칸: 이번 단계에서 비교·교환한 값'},
            {'cls': 'fit', 'text': '한 겹 더 두른 원: 지금 이동 중인 값'},
        ]
    if kind == 'huffman-trace':
        return [
            {'cls': 'fit', 'text': '강조색 박스·노드: 이번 단계에서 꺼내 합친 노드와 새 부모'},
        ]
    if kind == 'graph-trace':
        return [
            {'cls': 'fit', 'text': '강조색 정점·간선: 현재 탐색·선택·갱신된 대상'},
            {'cls': 'danger', 'text': '붉은색 점선·원: 사이클·거절·제외된 대상'},
        ]
    if kind == 'sort-trace':
        return [
            {'cls': 'fit', 'text': '강조색 칸·브래킷: 이번 단계의 비교·교환·활성 구간'},
            {'cls': 'danger', 'text': '붉은색 칸·라벨: 피벗 또는 기준 키'},
        ]
    if kind == 'radix-trace':
        return [
            {'cls': 'fit', 'text': '강조색 칸·버킷: 이번 단계에서 분배·수집한 값'},
        ]
    if kind == 'hash-trace':
        return [
            {'cls': 'fit', 'text': '강조색 버킷: 이번 키가 저장된 위치'},
            {'cls': 'danger', 'text': '붉은색 점선 버킷: 충돌이 일어나 지나간 조사 경로'},
        ]
    if kind == 'bst-trace':
        return [
            {'cls': 'fit', 'text': '강조색 경로·화살표: 현재 키의 대소 비교 이동 경로'},
            {'cls': 'fit', 'text': '점선 원 / 이중 원: 배치 예정 빈 자리 / 방금 삽입된 노드'},
        ]
    return []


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
    kind = spec['kind']
    steps = spec['steps']
    s0 = steps[0]
    s0_sum = _step_summary_text(spec, s0)
    readout0 = f'{s0["msg"]} 배열 {s0_sum}' if kind == 'heap-trace' else f'{s0["msg"]} ({s0_sum})'
    legend_items = spec.get('legend') or _default_legend(kind)
    legend_html = ''.join(
        f'<span><span class="sw {_esc(item.get("cls", "fit"))}"></span>{_esc(item["text"])}</span>'
        for item in legend_items
    )

    static_figs = []
    for n, idx in enumerate(_key_indices(spec), 1):
        svg = render_step_svg(spec, idx, f'widget-{wid}-static-{n}', interactive=False)
        static_figs.append(
            f'<figure class="figure">{svg}'
            f'<figcaption>{_esc(_step_label(spec, idx))} — {_esc(steps[idx]["msg"])}</figcaption></figure>'
        )

    rows = []
    for idx, st in enumerate(steps):
        rows.append(
            f'<tr><td>{_esc(_step_label(spec, idx))}</td>'
            f'<td>{_esc(st["msg"])}</td>'
            f'<td><code>{_esc(_step_summary_text(spec, st))}</code></td></tr>'
        )

    init_svg = render_step_svg(spec, 0, f'widget-{wid}-plot', interactive=True)
    return (
        f'<div class="widget" id="widget-{_esc(wid)}" data-widget="{_esc(kind)}" data-widget-id="{_esc(wid)}">'
        f'<h4>직접 해 보기: {_esc(spec["title"])}</h4>'
        f'<p class="widget-help">{_esc(spec["help"])}</p>'
        f'<div class="controls widget-controls">'
        f'<button class="btn btn-ghost widget-btn" type="button" data-widget-reset="" disabled>처음부터</button>'
        f'<button class="btn btn-ghost widget-btn" type="button" data-widget-prev="" disabled>이전</button>'
        f'<button class="btn btn-primary widget-btn" type="button" data-widget-next="">다음</button>'
        f'<span class="widget-step-count" data-widget-count="">0/{len(steps) - 1}</span>'
        f'</div>'
        f'{init_svg}'
        f'<p class="readout">지금 상태: <b data-widget-out="">{_esc(readout0)}</b></p>'
        f'<p class="legend">{legend_html}</p>'
        f'<div class="widget-static" hidden>'
        f'{"".join(static_figs)}'
        f'<div class="table-wrap"><table><thead><tr><th>단계</th><th>동작</th><th>{_esc(_state_col_header(kind))}</th></tr></thead>'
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
