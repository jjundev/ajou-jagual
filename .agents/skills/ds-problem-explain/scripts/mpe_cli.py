"""Extract → agent-authored fragments → build/check → reviewed publication."""
import argparse
from dataclasses import asdict, replace
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid
from mpe_contract import initial_reviews, payload_hash, validate_fragment
from mpe_source import inside, load_source, resolve_sources, sha256
from mpe_render import PACK_DIR, build_explanation, check_artifacts, artifact_hashes, dump, names
from mpe_publish import publish_explanation
from mpe_types import Artifacts, ExplainError
from mpe_widgets import load_widgets_dir

def serialized(pack):
    value = asdict(pack)
    value['path'] = str(pack.path)
    # JSON normalizes tuples to lists; compare canonical serialization on import.
    return json.loads(json.dumps(value, ensure_ascii=False))

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def extract(repo, target, run):
    repo = Path(repo).resolve()
    run = Path(run).absolute()
    if run.exists() and (run.is_symlink() or not run.is_dir() or any(run.iterdir())):
        raise ExplainError('RUN은 비어 있어야 해요')
    sources = resolve_sources(repo, target)
    run.mkdir(parents=True, exist_ok=True)
    buckets = []
    failed = False
    for source in sources:
        try:
            pack = load_source(source, repo)
            name = f'{pack.profile}-{pack.range}-{pack.slug}'
            folder = run / name
            folder.mkdir()
            (folder / 'explanations').mkdir()
            (folder / 'evidence').mkdir()
            dump(folder / 'source.json', serialized(pack))
            for problem in pack.problems:
                if getattr(problem,'choice',None) is None and re.search(r'class=[\"\'][^\"\']*\bchoices\b',problem.conditions_html+problem.ask_html):
                    print(f'{problem.id}: 보기 모델 없음/불일치 — 정적 표시',file=sys.stderr)
            buckets.append(name)
            print('extract:', folder / 'source.json')
        except ExplainError as exc:
            failed = True
            print(f'{source}: {exc}', file=sys.stderr)
    dump(run / 'run.json', {'version': 1, 'repo': str(repo), 'targets': buckets})
    return int(failed)

def load_run(run, errors=None):
    run = Path(run).absolute()
    if run.is_symlink():
        raise ExplainError('RUN 심볼릭 링크는 사용할 수 없어요')
    run = run.resolve()
    index = read_json(inside(run / 'run.json', run))
    repo = Path(index['repo'])
    if not repo.is_absolute() or not repo.is_dir():
        raise ExplainError('저장소 절대 경로 필요')
    items = []
    if not isinstance(index['targets'], list) or not index['targets']:
        raise ExplainError('추출 대상 없음')
    for name in index['targets']:
        try:
            folder = inside(run / name, run)
            value = read_json(inside(folder / 'source.json', run))
            source = Path(value['path'])
            if not source.is_absolute():
                raise ExplainError('추출 입력은 절대 경로여야 해요')
            pack = load_source(inside(source, repo), repo)
            if value != serialized(pack):
                raise ExplainError('추출 데이터 또는 원본 변경: extract부터 다시 실행하세요')
            items.append({'pack': pack, 'folder': folder, 'repo': repo, 'run': run})
        except (ExplainError, OSError, ValueError, KeyError, TypeError) as exc:
            if errors is None:
                raise
            errors.append(f'{name}: {exc}')
    return items

def load_fragments(item):
    folder = item['folder']
    actual = {p.stem for p in (folder / 'explanations').glob('*.html')}
    if actual != {p.id for p in item['pack'].problems}:
        raise ExplainError('모든 문항의 explanations/pN.html을 먼저 저작하세요')
    return {p.id: inside(folder / 'explanations' / f'{p.id}.html', item['run']).read_text(encoding='utf-8') for p in item['pack'].problems}

def load_widgets(item):
    widgets_dir = inside(item['folder'] / 'widgets', item['run'])
    return load_widgets_dir(widgets_dir) if widgets_dir.is_dir() else {}

def load_artifacts(item):
    value = read_json(inside(item['folder'] / 'stage.json', item['run']))
    stage = inside(item['folder'] / value['stage'], item['run'])
    paths = [inside(stage / value[key], stage) for key in ('html', 'md', 'manifest')]
    manifest = read_json(paths[2])
    files = tuple(inside(stage / name, stage) for name in manifest['files']) + (paths[2],)
    return Artifacts(*paths, files)

def trace_verifier():
    scripts = Path(__file__).resolve().parents[2] / 'ds-review-pack' / 'scripts'
    if not (scripts / 'trace_figs.py').is_file():
        raise ExplainError('trace 생성기(ds-review-pack/scripts/trace_figs.py)가 없어요')
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    from trace_figs import verify
    return verify

def build(item, fragments):
    folder = item['folder']
    stage = folder / 'stage' / uuid.uuid4().hex
    traces = folder / 'traces'
    if traces.is_dir() or any('class="trace-block"' in text for text in fragments.values()):
        verify = trace_verifier()
        for pid, text in fragments.items():
            bad = verify(text, traces)
            if bad:
                raise ExplainError(f'{pid}: ' + ', '.join(f'{code} {tid}' for code, tid in bad))
    widgets = load_widgets(item)
    artifacts = build_explanation(item['pack'], fragments, stage, item['repo'], traces if traces.is_dir() else None, widgets or None)
    # Evidence is copied before binding the artifact hashes; review approval comes later.
    evidence = inside(folder / 'evidence', item['run'])
    if evidence.is_dir():
        for source in evidence.rglob('*'):
            inside(source, item['run'])
            if source.is_file():
                dest = artifacts.manifest.parent / 'evidence' / source.relative_to(evidence)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest)
    manifest = read_json(artifacts.manifest)
    files = tuple(sorted(p for p in stage.rglob('*') if p.is_file() and p != artifacts.manifest))
    manifest['files'] = {p.relative_to(stage).as_posix(): sha256(p) for p in files}
    dump(artifacts.manifest, manifest)
    artifacts = Artifacts(artifacts.html, artifacts.md, artifacts.manifest, files + (artifacts.manifest,))
    dump(folder / 'stage.json', {'stage': stage.relative_to(folder).as_posix(),
                               'html': artifacts.html.name, 'md': artifacts.md.relative_to(stage).as_posix(),
                               'manifest': artifacts.manifest.relative_to(stage).as_posix()})
    review = initial_reviews(item['pack'], fragments, widgets)
    review['artifact_hashes'] = artifact_hashes(artifacts)
    dump(folder / 'review.json', review)
    print('build:', artifacts.html)

from mpe_rerender import git_blob, same_problems

def rerender(repo,target,run):
    from mpe_rerender import rerender as rebuild
    return rebuild(repo,target,run)

def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    extraction = commands.add_parser('extract')
    extraction.add_argument('--repo', type=Path, required=True)
    extraction.add_argument('--target')
    extraction.add_argument('--run', type=Path, required=True)
    for name in ('build', 'check', 'publish'):
        commands.add_parser(name).add_argument('--run', type=Path, required=True)
    previewing = commands.add_parser('preview')
    previewing.add_argument('--run', type=Path, required=True)
    previewing.add_argument('--port', type=int, default=0)
    rerendering = commands.add_parser('rerender')
    rerendering.add_argument('--repo', type=Path, required=True)
    rerendering.add_argument('--target', required=True)
    rerendering.add_argument('--run', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'extract':
            return extract(args.repo, args.target, args.run)
        if args.command == 'rerender':
            return rerender(args.repo, args.target, args.run)
        load_errors = []
        items = load_run(args.run, errors=load_errors)
        if args.command == 'preview':
            from mpe_preview import preview_server
            if load_errors:
                raise ExplainError(' / '.join(load_errors))
            stages = [load_artifacts(item) for item in items]
            with preview_server(stages, args.port) as (server, pages):
                for page in pages:
                    print(f'http://127.0.0.1:{server.server_port}{page}', flush=True)
                try:
                    import threading
                    threading.Event().wait()
                except KeyboardInterrupt:
                    pass
            return 0
        failed = bool(load_errors)
        for error in load_errors:
            print(error, file=sys.stderr)
        for item in items:
            try:
                fragments = load_fragments(item)
                if args.command == 'build':
                    build(item, fragments)
                else:
                    artifacts = load_artifacts(item)
                    if args.command == 'check':
                        widgets = load_widgets(item)
                        errors = check_artifacts(item['pack'], artifacts)
                        errors += [e for p in item['pack'].problems for e in validate_fragment(p, fragments[p.id])]
                        if read_json(artifacts.manifest).get('input_hash') != payload_hash(item['pack'], fragments, widgets):
                            errors.append('설명 조각 변경: build부터 다시 실행하세요')
                        dump(item['folder'] / 'machine.json', {'status': 'fail' if errors else 'pass', 'errors': errors,
                                                              'artifact_hashes': artifact_hashes(artifacts)})
                        if errors:
                            raise ExplainError(' / '.join(errors))
                        if not widgets:
                            corpus = '\n'.join([*(p.title + ' ' + p.conditions_html + ' ' + p.ask_html for p in item['pack'].problems), *fragments.values()])
                            if re.search(r'(?i)\b(?:bst|avl|heap|huffman|kruskal|prim|dijkstra|floyd|radix|hash|quicksort|mergesort|heapsort)\b|이진\s*탐색\s*트리|최대\s*힙|최소\s*힙|허프만|다익스트라|위상\s*정렬|기수\s*정렬|해싱|해시\s*테이블|보간\s*탐색|이진\s*탐색|색인\s*순차', corpus):
                                print('[ADVISORY] widgets=0 — 추적형 문항 위젯 후보를 references/widgets.md 기준으로 확인하세요', artifacts.html)
                        print('check: machine PASS (수학·화면 검토는 별도)', artifacts.html)
                    else:
                        widgets = load_widgets(item)
                        review = read_json(inside(item['folder'] / 'review.json', item['run']))
                        published = publish_explanation(item['pack'], artifacts, fragments, review,
                                                        item['pack'].path.parent, item['folder'] / 'backups', widgets=widgets)
                        print('publish:', published[0], 'backup:', item['folder'] / 'backups')
            except (ExplainError, OSError, ValueError, KeyError, TypeError) as exc:
                failed = True
                print(f'{item["folder"].name}: {exc}', file=sys.stderr)
        return int(failed)
    except (ExplainError, OSError, ValueError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
