"""Verify checkout-independent evidence against the revision that published it."""
import hashlib
import subprocess
from functools import lru_cache
from pathlib import Path

# October exam restoration and the last reviewed changes to its protected files.
RESTORE_REVISION = '318b5c9cd21d70914a3c222d37985d3f90762406'
PROTECTED_REVISION = '3166e46a4a4952b3fcb950d141c6dd176d1a0d72'
TEXT_SUFFIXES = {'.c', '.css', '.html', '.js', '.json', '.md', '.py', '.svg', '.txt'}


def matches_recorded_digest(data: bytes, expected: str, path: Path) -> bool:
    if hashlib.sha256(data).hexdigest() == expected:
        return True
    if Path(path).suffix.lower() not in TEXT_SUFFIXES or b'\0' in data:
        return False
    # Git can check out an LF blob with uniform CRLF line endings. Preserve
    # mixed endings and standalone carriage returns as recorded evidence.
    lf = data.replace(b'\r\n', b'\n')
    if b'\r' in lf or (lf != data and b'\n' in data.replace(b'\r\n', b'')):
        return False
    other = lf if lf != data else lf.replace(b'\n', b'\r\n')
    return hashlib.sha256(other).hexdigest() == expected


def blob(repo, revision, relative):
    return subprocess.check_output(['git', 'cat-file', 'blob', f'{revision}:{relative}'], cwd=repo)


@lru_cache(maxsize=1024)
def snapshot_matches(repo: Path, commit: str, relative: str, expected: str) -> bool:
    return matches_recorded_digest(blob(repo, commit, relative), expected, Path(relative))


@lru_cache(maxsize=4)
def changed_paths(repo):
    output = subprocess.check_output(
        ['git', 'diff', '--no-renames', '--name-status', '-z', RESTORE_REVISION, PROTECTED_REVISION],
        cwd=repo,
    ).decode().split('\0')[:-1]
    return dict(zip(output[1::2], output[::2], strict=True))


def protected_file_matches(root, history_repo, relative, expected):
    """Check unchanged worktree files directly, and verify both ends of reviewed changes."""
    path = root / relative
    status = changed_paths(history_repo).get(relative)
    if status is None:
        return path.is_file() and matches_recorded_digest(path.read_bytes(), expected, path)
    if not snapshot_matches(history_repo, RESTORE_REVISION, relative, expected):
        return False
    if status == 'D':
        return not path.exists()
    reviewed = hashlib.sha256(blob(history_repo, PROTECTED_REVISION, relative)).hexdigest()
    return path.is_file() and matches_recorded_digest(path.read_bytes(), reviewed, path)


def historical_cards(repo, revision, report_name):
    """Recover the exact per-pack card order and markup certified by a dated report."""
    import json
    from update_review import extract_cards

    path = repo / 'docs/verify' / report_name
    recorded = blob(repo, revision, path.relative_to(repo).as_posix())
    if not matches_recorded_digest(path.read_bytes(), hashlib.sha256(recorded).hexdigest(), path):
        raise ValueError(f'historical report changed: {report_name}')
    report = json.loads(recorded)
    cards = {}
    for pack in report['packs']:
        data = blob(repo, revision, pack['source'])
        if not matches_recorded_digest(data, pack['source_sha256'], Path(pack['source'])):
            raise ValueError(f"historical source differs: {pack['range']}")
        parsed = extract_cards(data.decode('utf-8').replace('\r\n', '\n'))
        if [c['id'] for c in parsed] != pack['problem_ids']:
            raise ValueError(f"historical IDs differ: {pack['range']}")
        cards.update({(pack['range'], c['id']): c for c in parsed})
    return report, cards
