from mpe_review_policy import POLICY_VERSION
"""Structural checks do not claim mathematical or visual correctness."""
import hashlib
import json
import math
from collections import Counter
from urllib.parse import urlsplit
from mpe_shared import Node, parse, math_delimiter_errors, prose_text

KEYS = ('understand', 'recall', 'start', 'solve', 'verify', 'pitfall', 'retry')
SVG_STROKE_CLASSES = frozenset({'fig-accent', 'fig-danger', 'fig-ink'})
SVG_TEXT_CLASSES = frozenset({'fig-text', 'fig-muted', 'fig-text-accent', 'fig-text-danger'})
TIER_REQUIRED = {
    '1': ('trigger', 'solve'),
    '2': ('trigger', 'solve'),
    '3': ('trigger', 'start', 'solve'),
}
TIER_OPTIONAL = ('pitfall',)

def payload_hash(pack, fragments, widgets=None):
    payload = {'source_sha256': pack.sha256, 'fragments': fragments}
    if widgets:
        payload['widgets'] = widgets
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True,
                                    separators=(',', ':')).encode('utf-8')).hexdigest()

def markup_errors(root, allow_summary=False):
    errors = []
    for node in root.find_all(lambda n: True):
        summary = allow_summary and node.parent is root and node.tag == 'div' and 'sum' in node.classes
        widget_static = (allow_summary and node.tag == 'div' and 'widget-static' in node.classes
                         and node.parent is not None and 'widget' in node.parent.classes)
        if node.tag in ('details', 'script', 'style', 'iframe', 'object', 'embed', 'form', 'input', 'link', 'meta', 'base'):
            errors.append(f'허용하지 않는 태그: {node.tag}')
        if 'hidden' in node.attrs and not (summary or widget_static):
            errors.append('본문 숨김 금지')
        for key, value in node.attrs.items():
            if key.startswith('on') or key in ('style', 'srcdoc'):
                errors.append(f'허용하지 않는 속성: {key}')
            if key in ('href', 'src', 'xlink:href'):
                scheme = urlsplit(''.join(value.split())).scheme.lower()
                if scheme and scheme not in ('http', 'https'):
                    errors.append(f'허용하지 않는 URL: {key}')
        if node.tag in ('text', 'tspan'):
            bad_cls = sorted(node.classes & SVG_STROKE_CLASSES)
            if bad_cls:
                errors.append(f'SVG <{node.tag}>에 선용 클래스 금지: {", ".join(bad_cls)}')
            stroke = (node.attrs.get('stroke') or '').strip().lower()
            if stroke and stroke != 'none':
                errors.append(f'SVG <{node.tag}>에 stroke 속성 금지: {stroke}')
            elif not stroke and not (node.classes & SVG_TEXT_CLASSES):
                anc = node.parent
                while anc is not None and anc.tag != 'svg':
                    anc_stroke = (anc.attrs.get('stroke') or '').strip().lower()
                    if (anc_stroke and anc_stroke != 'none') or (anc.classes & SVG_STROKE_CLASSES):
                        errors.append(f'SVG <{node.tag}>가 상위 <{anc.tag}>의 stroke를 상속함 (텍스트 전용 클래스 또는 stroke="none" 필요)')
                        break
                    anc = anc.parent
    return errors

def _body_text(node):
    """Exclude headings even when authors wrap them in layout containers."""
    if isinstance(node, str):
        return node
    if node.tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
        return ''
    return ''.join(_body_text(child) for child in node.children)

def _validate_tiered_sections(problem, root, sections):
    errors = []
    tier_nodes = [n for n in sections if 'data-tier' in n.attrs]
    if len(tier_nodes) != 1 or tier_nodes[0].attrs['data-explanation'] != 'solve' or tier_nodes[0].attrs['data-tier'] not in TIER_REQUIRED:
        return ['유효한 data-tier(1, 2, 3)를 solve 구역에 한 번 지정하세요']
    tier = tier_nodes[0].attrs['data-tier']
    required = TIER_REQUIRED[tier]
    allowed_order = required + TIER_OPTIONAL
    names = tuple(n.attrs['data-explanation'] for n in sections)
    if any(k not in allowed_order for k in names) or len(names) != len(set(names)):
        errors.append(f"Tier {tier} 허용 설명 구역({', '.join(allowed_order)})만 각각 한 번 작성하세요")
    if any(k not in names for k in required):
        errors.append(f"Tier {tier} 필수 설명 구역({', '.join(required)})을 작성하세요")
    if [k for k in allowed_order if k in names] != list(names):
        errors.append(f"Tier {tier} 설명 구역 순서는 {'/'.join(allowed_order)}여야 해요")
    for node in sections:
        kind = node.attrs['data-explanation']
        if node.parent is not root or 'layer' not in node.classes or not node.text().strip():
            errors.append('설명 구역은 내용이 있는 직계 layer여야 해요')
        if kind == 'trigger' and not _body_text(node).strip():
            errors.append('trigger: 제목 외에 단서·도구 연결이 필요해요')
        if kind == 'solve':
            items = list(node.find_all(lambda n: 'data-subpart' in n.attrs))
            if Counter(n.attrs['data-subpart'] for n in items) != Counter(problem.subparts) or any(not n.text().strip() for n in items):
                errors.append('solve: 모든 소문항 풀이를 각각 한 번 작성하세요')
        if kind == 'pitfall':
            if 'warn' not in node.classes or not _body_text(node).strip():
                errors.append('pitfall: 내용이 있는 warn layer여야 해요')
    if not all(any(layer in node.classes for node in sections) for layer in ('eli5', 'formal')):
        errors.append('eli5/formal 설명 층 필요')
    return errors

def validate_fragment(problem, fragment):
    root = parse(fragment)
    errors = markup_errors(root, allow_summary=True)
    sections = list(root.find_all(lambda n: 'data-explanation' in n.attrs))
    if any('data-tier' in n.attrs for n in sections):
        errors.extend(_validate_tiered_sections(problem, root, sections))
    else:
        counts = Counter(n.attrs['data-explanation'] for n in sections)
        if counts != Counter(KEYS):
            errors.append('일곱 설명 구역(understand/recall/start/solve/verify/pitfall/retry)을 각각 한 번 작성하세요')
        if tuple(n.attrs['data-explanation'] for n in sections) != KEYS:
            errors.append('설명 구역 순서는 understand/recall/start/solve/verify/pitfall/retry여야 해요')
        for node in sections:
            if node.attrs['data-explanation'] == 'recall':
                body = _body_text(node)
                if not body.strip():
                    errors.append('recall: 제목 외에 단서·개념·공식·적용 조건 설명이 필요해요')
            if node.parent is not root or 'layer' not in node.classes or not node.text().strip():
                errors.append('설명 구역은 내용이 있는 직계 layer여야 해요')
            if node.attrs['data-explanation'] in ('solve', 'verify'):
                items = list(node.find_all(lambda n: 'data-subpart' in n.attrs))
                if Counter(n.attrs['data-subpart'] for n in items) != Counter(problem.subparts) or any(not n.text().strip() for n in items):
                    errors.append(f"{node.attrs['data-explanation']}: 모든 소문항 풀이·검산을 각각 한 번 작성하세요")
            if node.attrs['data-explanation'] == 'retry':
                items = list(node.find_all(lambda n: n.tag == 'li'))
                if not 1 <= len(items) <= 3 or any(not n.text().strip() for n in items):
                    errors.append('retry: 비어 있지 않은 재풀이 항목 1~3개 필요')
        if not all(any(layer in node.classes for node in sections) for layer in ('eli5', 'formal', 'warn')):
            errors.append('eli5/formal/warn 설명 층 필요')
    summaries = list(root.find_all(lambda n: 'sum' in n.classes))
    if len(summaries) != 1 or summaries[0].parent is not root or 'hidden' not in summaries[0].attrs or not summaries[0].text().strip():
        errors.append('직계 sum[hidden] 요약 하나 필요')
    errors.extend(math_delimiter_errors(prose_text(root)))
    return [f'{problem.id}: {e}' for e in errors]

def code_block_errors(fragment: str) -> list[str]:
    """Validate authored blocks only; never restructure original problem code."""
    errors = []
    for pre in parse(fragment).find_all(lambda n: n.tag == 'pre'):
        children = [n for n in pre.children if not isinstance(n, str)]
        if (len(children) != 1 or children[0].tag != 'code' or
                any(isinstance(n, str) and n.strip() for n in pre.children)):
            errors.append('독립 코드·실행결과는 pre 안에 직계 code 하나로 작성하세요')
        elif not children[0].text().strip():
            errors.append('빈 코드 블록 금지')
        parent = pre.parent
        while parent is not None:
            if parent.tag == 'p':
                errors.append('코드 블록은 문단 밖에 작성하세요')
                break
            parent = parent.parent
    return errors

_validate_fragment_structure = validate_fragment

def validate_fragment(problem, fragment):
    return _validate_fragment_structure(problem, fragment) + [
        f'{problem.id}: {error}' for error in code_block_errors(fragment)]

def initial_reviews(pack, fragments, widgets=None):
    keys = [f'{p.id}:{s}' for p in pack.problems for s in p.subparts]
    pending = {'status': 'not_run', 'reviewer': '', 'evidence': ''}
    return {'review_policy_version': POLICY_VERSION, 'input_hash': payload_hash(pack, fragments, widgets), 'references': [],
            'source_visual': dict(pending), 'browser': dict(pending),
            'content': {**pending, 'items': {k: dict(pending) for k in keys}},
            'independent': {**pending, 'items': {k: {**pending, 'method': '', 'conclusion': ''} for k in keys}}}

def validate_reviews(pack, fragments, reviews, widgets=None):
    errors = []
    if not isinstance(reviews, dict):
        return ['검토 기록은 JSON 객체여야 해요']
    if reviews.get('review_policy_version') != POLICY_VERSION:
        errors.append('검토 기준 변경: 현재 기준으로 실제 검토가 필요해요')
    if reviews.get('input_hash') != payload_hash(pack, fragments, widgets):
        errors.append('입력·조각 hash가 검토와 달라요')
    expected = {f'{p.id}:{s}' for p in pack.problems for s in p.subparts}
    def check(entry, label):
        if not isinstance(entry, dict):
            errors.append(f'{label}: 검토 없음')
            return False
        if entry.get('status') != 'pass' or any(not isinstance(entry.get(k), str) or not entry[k].strip() for k in ('reviewer', 'evidence')):
            errors.append(f'{label}: 실제 검토 pass/reviewer/evidence 필요')
        return True
    for kind in ('source_visual', 'content', 'independent', 'browser'):
        entry = reviews.get(kind)
        if not check(entry, kind) or kind not in ('content', 'independent'):
            continue
        items = entry.get('items', {})
        if not isinstance(items, dict) or set(items) != expected:
            errors.append(f'{kind}: 모든 문항/소문항 검토 필요')
            continue
        for key, item in items.items():
            if not check(item, key) or kind != 'independent':
                continue
            if item.get('method') not in ('exact', 'symbolic', 'numerical', 'proof', 'qualitative') or not isinstance(item.get('conclusion'), str) or not item['conclusion'].strip():
                errors.append(f'{key}: 검증 방법·결론 필요')
            if item.get('method') == 'numerical':
                tolerance, residual = item.get('tolerance'), item.get('residual')
                if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in (tolerance, residual)) or not 0 <= residual <= tolerance or tolerance <= 0:
                    errors.append(f'{key}: 유한한 tolerance>0 및 0<=residual<=tolerance 필요')
    if set(fragments) != {p.id for p in pack.problems}:
        errors.append('문항별 설명 조각 집합 불일치')
    return errors
