"""Select saved sources without guessing, then preserve their raw questions."""
import hashlib
import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from mpe_choices import with_choices
from mpe_types import ExplainError, Problem, SourcePack
from mpe_shared import HOMEWORK, REVIEW, Node, ReviewPdfError, read_cards, normalize_cards, outer, parse

from review_input import pack_folders, read_review, review_path, review_paths, source_digest, source_file


def nfc(value):
    return unicodedata.normalize('NFC', str(value))

def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def inside(path: Path, repo: Path) -> Path:
    path, repo = Path(path).absolute(), Path(repo).absolute()
    # Normalize unresolved spellings only; two existing NFC/NFD sibling directories are distinct.
    if not repo.exists():
        repo = existing_path(repo)
    try:
        path.resolve().relative_to(repo.resolve())
    except ValueError:
        try:
            if not path.exists():
                path = existing_path(path)
            path.resolve().relative_to(repo.resolve())
        except (ValueError, OSError) as exc:
            raise ExplainError(f'저장소 밖 경로: {path}') from exc
    current = path
    while current != repo and current != current.parent:
        if current.is_symlink():
            raise ExplainError(f'심볼릭 링크 입력 금지: {current}')
        current = current.parent
    return path

def existing_path(path: Path) -> Path:
    """Resolve encoded/Unicode-normalized paths component by component."""
    path = path.absolute()
    current = Path(path.anchor)
    for part in path.parts[1:]:
        candidate = current / part
        if candidate.exists():
            current = candidate
        elif current.is_dir():
            matches = [p for p in current.iterdir() if nfc(p.name) == nfc(part)]
            if len(matches) != 1:
                raise ExplainError(f'경로 없음 또는 모호함: {path}')
            current = matches[0]
        else:
            raise ExplainError(f'경로 없음: {path}')
    return current

def date_key(value):
    try:
        datetime.strptime('2000' + value, '%Y%m%d')
    except ValueError as exc:
        raise ExplainError(f'잘못된 날짜: {value}') from exc
    return value

def resolve_sources(repo: Path, target: str | None) -> tuple[Path, ...]:
    repo = repo.resolve()
    if target and target.lower().endswith(('.html', '.json')):
        path = Path(target)
        path = path if path.is_absolute() else repo / path
        path = inside(path, repo)
        path = review_path(path)
        if not inside(source_file(path), repo).is_file():
            try:
                path = inside(existing_path(path), repo)
            except ExplainError as exc:
                raise ExplainError(f'대상 없음: {path}') from exc
        return (path,)
    candidates = []
    for root in pack_folders(repo):
        for path in review_paths(root):
            match = re.fullmatch(REVIEW.filename_re, nfc(path.name))
            if match:
                candidates.append(('review', match[1], path))
    if target == 'all':
        found = [path for kind, _, path in candidates if kind == 'review']
    elif target and re.fullmatch(r'(?:과제|hw)\s*[1-9]\d*', target, re.I):
        raise ExplainError('과제 입력 미지원: 복습문제 팩을 선택하세요.')
    else:
        reviews = [(value, path) for kind, value, path in candidates if kind == 'review']
        if target is None:
            latest = max((value.split('-')[-1] for value, _ in reviews), default='')
            latest_candidates = [(value, path) for value, path in reviews if value.split('-')[-1] == latest]
            ranges = {value for value, _ in latest_candidates}
            if len(ranges) > 1:
                raise ExplainError('여러 후보 (최신 날짜의 통합/개별):\n' + '\n'.join(str(p) for _, p in latest_candidates))
            target = next(iter(ranges), '')
        if not re.fullmatch(r'\d{4}(?:-\d{4})?', target):
            raise ExplainError('대상 없음 또는 잘못된 대상: ' + target)
        bounds = target.split('-')
        for date in bounds:
            date_key(date)
        if len(bounds) == 2 and bounds[0] > bounds[1]:
            raise ExplainError('날짜 범위 순서 오류')
        found = [path for value, path in reviews if value == target]
        if len(bounds) == 2:
            individual = [path for value, path in reviews if '-' not in value and bounds[0] <= value <= bounds[1]]
            if found and individual:
                raise ExplainError('여러 후보 (통합/개별):\n' + '\n'.join(map(str, found + individual)))
            if not found:
                found = individual
    if not found:
        raise ExplainError('대상 없음: ' + str(target))
    by_range = {}
    for path in found:
        match = re.fullmatch((HOMEWORK if nfc(path.name).startswith('과제') else REVIEW).filename_re, nfc(path.name))
        by_range.setdefault(match[1], []).append(path)
    if any(len(group) > 1 for group in by_range.values()):
        raise ExplainError('여러 후보: 복습문제 원고 경로를 명시하세요.\n' + '\n'.join(map(str, found)))
    if target == 'all':
        found.sort(key=lambda p: (re.fullmatch(REVIEW.filename_re,nfc(p.name))[1].split('-')[-1],nfc(p.name)),reverse=True)
        return tuple(inside(path,repo) for path in found)
    return tuple(inside(path, repo) for path in sorted(found, key=lambda p: nfc(p.name)))

def ancestors(node, root):
    node = node.parent
    while node is not root and node is not None:
        yield node
        node = node.parent

def operation_item(text):
    return bool(re.fullmatch(r'\s*\((?:[a-z]|[1-9]\d*)\)\s*(?:push|pop|enqueue|dequeue|insert|delete|append|remove)\s*\([^)]*\)\s*[;.]?\s*', text, re.I))

def choice_container(node, root):
    return bool({'choices','options'} & set(node.classes)) or any({'choices','options'} & set(a.classes) for a in ancestors(node,root))

def subparts(ask: str, original: str) -> tuple[str, ...]:
    # Explicit question labels are authoritative; unlabelled operation lists are not questions.
    if ask and original:
        actual = subparts(ask, '')
        original_parts = subparts(original, '')
        if original_parts != ('main',) and original_parts != actual:
            same_count_num_to_alpha = (
                len(original_parts) == len(actual)
                and all(p.isdigit() for p in original_parts)
                and all(p.isalpha() for p in actual)
            )
            if not same_count_num_to_alpha:
                raise ExplainError('질문·원문 소문항 표지 불일치')
        return actual
    root = parse(ask or original)
    label_pattern = r'\s*\(([A-Za-z]|[1-9]\d*)\)'
    marked = [n for n in root.find_all(lambda n: 'part' in n.classes or (n.tag == 'p' and re.match(label_pattern, n.text())))
              if not choice_container(n,root) and not any('part' in a.classes or a.tag in ('li', 'pre', 'code') for a in ancestors(n, root))]
    labels = []
    for node in marked:
        # Transcribed originals can preserve several labelled lines in one paragraph.
        matches = [m.lower() for m in re.findall(r'(?m)^' + label_pattern, node.text())]
        if not matches: raise ExplainError('소문항 표지 모호함')
        labels.extend(matches)
    lists = [n for n in root.find_all(lambda n: n.tag in ('ol','ul'))
             if not choice_container(n,root) and not any(a.tag in ('li','ol','ul') for a in ancestors(n,root))]
    for node in lists:
        items = [c for c in node.children if isinstance(c,Node) and c.tag=='li']
        matches = [re.match(label_pattern, c.text()) for c in items]
        if any(matches):
            if not all(matches): raise ExplainError('소문항 표지 누락 또는 모호함')
            operations = [operation_item(c.text()) for c in items]
            if all(operations): continue
            if any(operations): raise ExplainError('질문과 연산 소문항 경계 모호함')
            found = [m[1].lower() for m in matches]
            if labels and labels != found: raise ExplainError('소문항 표지 불일치')
            if not labels: labels = found
        elif len(items)>1 and any(re.search(r'구하|설명하|증명하|계산하|\?\s*$',c.text()) for c in items):
            raise ExplainError('소문항 질문 경계 모호함: (a)/(b) 표지를 확인하세요')
    if labels and len(labels)!=len(set(labels)): raise ExplainError('중복 소문항 표지')
    return tuple(labels) or ('main',)

def split_lecture_statement(statement_html: str, source: str) -> tuple[str, str]:
    if not source.startswith('lecture-'):
        return statement_html, ''
    root = parse(statement_html)
    blocks = [c for c in root.children if isinstance(c, Node)]
    if len(blocks) >= 2 and blocks[-1].tag in ('ol', 'ul') and not choice_container(blocks[-1], root):
        return ''.join(outer(b) for b in blocks[:-1]), outer(blocks[-1])
    return statement_html, ''

def load_source(path: Path, repo: Path) -> SourcePack:
    path = inside(review_path(Path(path)), Path(repo))
    actual = inside(source_file(path), Path(repo))
    if not actual.is_file():
        raise ExplainError('복습문제 원고 없음: '+str(path))
    try:
        text = read_review(path)
        pack = read_cards(path, REVIEW, text=text)
        problems = tuple(
            Problem(c.id, int(c.id[1:]), c.title, c.source, c.original_html,
                    *split_lecture_statement(c.statement_html, c.source), (), c.steps, c.answer_html,
                    subparts(c.statement_html, c.original_html))
            for c in pack.cards
        )
        return SourcePack('review',pack.range,pack.slug,path,source_digest(path),with_choices(text,problems))
    except (ReviewPdfError,OSError) as exc:
        if 'no review cards' in str(exc):
            candidates=[]
            for root in pack_folders(repo):
                for p in review_paths(root):
                    if p == path:
                        continue
                    try: read_cards(p, REVIEW, text=read_review(p)); candidates.append(str(source_file(p).relative_to(repo)))
                    except (ReviewPdfError, OSError): pass
            raise ExplainError('문항 없음: '+str(path)+'\n비어 있지 않은 후보(자동 이동 없음):\n'+'\n'.join(sorted(candidates))) from exc
        raise ExplainError(str(exc)) from exc
