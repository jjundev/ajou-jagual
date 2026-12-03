"""Read-only delivery checks; historical records remain immutable."""
import hashlib
import json
import re
from functools import lru_cache
import subprocess
from historical_delivery import blob, matches_recorded_digest, snapshot_matches, PROTECTED_REVISION, TEXT_SUFFIXES
from review_input import read_review, review_path, source_file, nfc
from pathlib import Path
from update_review import extract_cards
from pack_layout import PACK_DIR,current_path,current_digest

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def safe(root,name,locate=True):
 p=(root/name).resolve()
 if not p.is_relative_to(root.resolve()):raise ValueError('path outside repository')
 return current_path(p) if locate else p
def same(orig,d):
 # orig is the recorded (pre-.pack) location; the pack-layout migration may have moved or relinked it.
 path=current_path(orig)
 return path.is_file() and sha(path)==current_digest(orig,d)

# Last published review-pack tree before this replay repair. Some earlier reviews
# intentionally retain their original source, validation, and presentation hashes.
PUBLISHED_REVISION = PROTECTED_REVISION

@lru_cache(maxsize=2)
def published_note_blobs(root):
    result = subprocess.run(
        ['git', 'ls-tree', '-r', '-z', PUBLISHED_REVISION, '--', '복습노트'],
        cwd=root, capture_output=True, check=False)
    blobs = {}
    for record in result.stdout.split(b'\0'):
        if record:
            meta, name = record.split(b'\t', 1)
            blobs[nfc(name.decode())] = meta.split()[-1].decode()
    return blobs

def published_bytes(root, path):
    blob = published_note_blobs(root).get(nfc(path.relative_to(root).as_posix()))
    if not blob or not path.is_file():
        return False
    data = path.read_bytes()
    def matches(content):
        header = b'blob ' + str(len(content)).encode() + b'\0'
        return hashlib.sha1(header + content).hexdigest() == blob

    if matches(data):
        return True
    if path.suffix.lower() not in TEXT_SUFFIXES or b'\0' in data:
        return False
    lf = data.replace(b'\r\n', b'\n')
    if b'\r' in lf or (lf != data and b'\n' in data.replace(b'\r\n', b'')):
        return False
    return matches(lf if lf != data else lf.replace(b'\n', b'\r\n'))


def verify_selection_proofs(repo, selection_path, questions):
    """Check manifest-guide selection records and their published answer proof."""
    if not questions:
        return
    relative = nfc(selection_path.relative_to(repo).as_posix())
    published = published_note_blobs(repo)
    old = {}
    if relative in published:
        records = json.loads(blob(repo, PUBLISHED_REVISION, relative))
        old = {q['id']: q for q in records['selected']}
    answers = selection_path.with_name('answers.py')
    if not answers.is_file() or not answers.read_text(encoding='utf-8').strip():
        raise ValueError('missing selection answer proof: ' + str(answers))
    for question in questions:
        proof = question['verification']
        evidence = question['evidence']
        reference = proof.get('reference')
        if (proof.get('method') not in ('python', 'c-run', 'lecture-reference')
                or not isinstance(reference, str) or not reference.strip() or proof.get('result') != 'pass'
                or not question.get('answer') or not isinstance(evidence, dict)
                or not evidence.get('path') or not evidence.get('locator')):
            raise ValueError('incomplete selection proof: ' + question['id'])
        references = [safe(repo, selection_path.parent / name) for name in
                      re.findall(r'[\w./-]+\.(?:py|c|txt)\b', reference)]
        unchanged = question == old.get(question['id'])
        if unchanged:
            # Some work/ references were only present in the original run. Pin
            # each solver or output that actually accompanied this publication.
            for path in {answers, *references}:
                if nfc(path.relative_to(repo).as_posix()) in published and not published_bytes(repo, path):
                    raise ValueError('published selection proof changed: ' + str(path))
        elif proof['method'] in ('python', 'c-run') and not any(p.is_file() for p in references):
            raise ValueError('selection proof reference missing: ' + question['id'])
        path = safe(repo, evidence['path'])
        if path.is_file() and matches_recorded_digest(path.read_bytes(), evidence.get('sha256'), path):
            continue
        # Some frozen records cite an excerpt digest, a locator-only source, or
        # an original-run catalog. Preserve the recorded source if it was shipped.
        if unchanged:
            previous = subprocess.run(['git', 'cat-file', 'blob', PUBLISHED_REVISION + ':' + evidence['path']],
                                      cwd=repo, capture_output=True)
            if previous.returncode != 0 and not path.exists():
                continue
            if previous.returncode == 0 and path.is_file():
                if matches_recorded_digest(path.read_bytes(), hashlib.sha256(previous.stdout).hexdigest(), path):
                    continue
        raise ValueError('selection evidence changed: ' + question['id'])


def corrected_binding(root, item, revision):
    if not revision:
        return False
    record = json.loads(safe(root, revision['record']).read_text(encoding='utf-8'))
    if (record['range'] != item['date'] or record['problem'] != revision['id']
            or record['problem'] not in item['problem_ids']):
        raise ValueError('question revision identifies another problem')
    manifest = Path(item['manifest'])
    expected = revision['previous_manifest_sha256']
    if (expected != record['previous_manifest_sha256'] or
            not snapshot_matches(root, PUBLISHED_REVISION, manifest.as_posix(), expected)):
        raise ValueError('previous manifest differs')
    validation = safe(root, item['validation'])
    if (revision['historical_validation_sha256'] != record['historical_validation_sha256']
            or not matches_recorded_digest(validation.read_bytes(), record['historical_validation_sha256'], validation)):
        raise ValueError('historical validation changed')
    files = record['files']
    required = {item[key] for key in ('source', 'manifest', 'html', 'md')}
    required.add((manifest.parent / 'fragments' / (revision['id'] + '.html')).as_posix())
    anchor = review_path(root / item['source']).relative_to(root)
    required.add((anchor.parent / '.pack' / anchor.with_suffix('.md').name).as_posix())
    required.add((anchor.parent / '.pack/자료_PDF/pdf-validation.json').as_posix())
    required.update(anchor.with_name(anchor.stem + '-' + role + '.pdf').as_posix() for role in ('문제', '답안'))
    if not required <= files.keys() or files[item['source']] != revision['current_source_sha256']:
        raise ValueError('incomplete question correction record')
    for name, expected in files.items():
        path = safe(root, name)
        if not matches_recorded_digest(path.read_bytes(), expected, path):
            raise ValueError('question correction differs: ' + name)
    return True


def approved(entry):
    return (isinstance(entry, dict) and entry.get('status') == 'pass'
            and all(isinstance(entry.get(k), str) and entry[k].strip() for k in ('reviewer', 'evidence')))


def check_pack(root, item, *, allow_published_revision=False):
    errors = []
    try:
        if item['status'] != 'published':
            return ['delivery not published']
        anchor = review_path(safe(root, item['source']))
        src = source_file(anchor)
        ids = [c['id'] for c in extract_cards(read_review(anchor))]
        manifest = safe(root, item['manifest'])
        validation = safe(root, item['validation'])
        m = json.loads(manifest.read_text(encoding='utf-8'))
        v = json.loads(validation.read_text(encoding='utf-8'))
        dest = anchor.parent
        if not ids or ids != item['problem_ids'] or ids != [p['id'] for p in m['problems']]:
            errors.append('current problem IDs differ')
        recorded = tuple(map(nfc, Path(m['source'].replace(chr(92), '/')).parts))
        locations = [tuple(map(nfc, p.relative_to(root).parts)) for p in (anchor, src)]
        same_location = any(recorded[-len(relative):] == relative for relative in locations)
        corrected = allow_published_revision and corrected_binding(root, item, m.get('question_revision'))
        historical = (allow_published_revision and published_bytes(root, validation)
                      and (corrected or published_bytes(root, manifest)))
        data = src.read_bytes()
        if not same_location or not matches_recorded_digest(data, current_digest(anchor, item['source_sha256']), src):
            errors.append('current source differs')
        if not matches_recorded_digest(data, current_digest(anchor, m['source_sha256']), src):
            if not (historical and (corrected or published_bytes(root, src))):
                errors.append('explanation source binding differs')
        if v.get('input_hash') != m.get('input_hash') and not historical:
            errors.append('review input differs')

        expected = {f"{p['id']}:{part}" for p in m['problems'] for part in p['subparts']}
        for kind in ('source_visual', 'content', 'independent', 'browser'):
            entry = v.get(kind, {})
            if not approved(entry):
                errors.append('unapproved ' + kind)
            if kind in ('content', 'independent'):
                items = entry.get('items', {})
                if set(items) != expected or not all(approved(e) for e in items.values()):
                    errors.append('unapproved items ' + kind)
                methods = ('exact', 'symbolic', 'numerical', 'proof', 'qualitative')
                if kind == 'independent' and any(e.get('method') not in methods or not e.get('conclusion') for e in items.values()):
                    errors.append('independent conclusions missing')

        # Earlier publications used date-root names for files now under .pack/.
        mkey = safe(root, item['manifest'], False).relative_to(dest).as_posix()
        if mkey not in v.get('artifact_hashes', {}):
            mkey = manifest.relative_to(dest).as_posix()
        reviewed_manifest = v.get('artifact_hashes', {}).get(mkey)
        manifest_hash = sha(manifest)
        if matches_recorded_digest(manifest.read_bytes(), reviewed_manifest, manifest):
            manifest_hash = reviewed_manifest
        files = {**m['files'], mkey: manifest_hash}
        if files != v.get('artifact_hashes') and not historical:
            errors.append('artifact hash set differs')
        for name, digest in files.items():
            original = safe(dest, name, False)
            path = current_path(original)
            data = path.read_bytes()
            if matches_recorded_digest(data, digest, path):
                continue
            if matches_recorded_digest(data, current_digest(original, digest), path):
                continue
            if historical and path == safe(root, item['html']) and published_bytes(root, path):
                continue
            errors.append('changed artifact ' + name)
        for key in ('html', 'md'):
            path = safe(root, item[key])
            if path.parent not in (dest, dest/PACK_DIR) or not {path.name, path.relative_to(dest).as_posix()} & m['files'].keys():
                errors.append('missing ' + key)
        for name, digest in item.get('protected_files', {}).items():
            if not same(safe(root, name, False), digest):
                errors.append('protected file changed ' + name)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(str(exc))
    return errors


def current_item(repo, row):
    anchor = Path(row['review_path'])
    root = anchor.parent
    pack = json.loads(Path(row['manifest_path']).read_text(encoding='utf-8'))
    stem = f"문제설명_{row['range']}_{pack['slug']}"
    data = root / '.pack' / ('자료_' + stem)
    paths = {'source': source_file(anchor), 'html': root / (stem + '.html'),
             'md': root / '.pack' / (stem + '.md'), 'manifest': data / 'manifest.json',
             'validation': data / 'validation.json'}
    return dict(date=row['range'], slug=pack['slug'], status='published',
                source_sha256=row['source_sha256'], problem_ids=[c['id'] for c in row['cards']],
                **{k: p.relative_to(repo).as_posix() for k, p in paths.items()})

def check_preserved(root,relative,digest,report):
 try:
  orig=safe(root,relative,False);path=current_path(orig)
  if same(orig,digest):return []
  for item in (report or {}).get('packs',[]):
   parent=Path(item['source']).parent;stem=f"문제설명_{item['date']}_{item['slug']}"
   rel=Path(relative)
   try:owned=rel.relative_to(parent)
   except ValueError:continue
   if owned.as_posix() not in (stem+'.html',stem+'.md') and (len(owned.parts)<2 or owned.parts[0] not in ('figures_'+stem,'자료_'+stem)):continue
   if check_pack(root,item):continue
   chain=list(item.get('replacement_history',{}).get(relative,[]))
   current=item.get('replacements',{}).get(relative)
   if current:chain.append(current)
   wanted=digest
   for replacement in chain:
    if replacement.get('before_sha256')!=wanted:continue
    if replacement.get('backup_sha256')!=wanted:break
    saved=replacement.get('backup_file')
    if saved:
     backup=safe(root,saved)
     if not backup.is_file() or sha(backup)!=wanted:break
    else:
     backup=Path(item.get('backup') or '')
     if not backup.is_absolute() or not backup.is_dir():break
     if not any(saved.is_file() and sha(saved)==wanted for saved in backup.rglob('*-'+path.name)):break
    wanted=replacement.get('after_sha256')
   if wanted!=digest and ((wanted is None and not path.exists()) or (wanted is not None and same(orig,wanted))):return []
 except (OSError,ValueError,KeyError,TypeError):pass
 return ['preserved digest mismatch: '+relative]


def latest_delivery_report(root):
 reports=sorted((Path(root)/'docs/verify').glob('*-ds-review-pack-explain.json'))
 return reports[-1] if reports else Path(root)/'docs/verify/2026-10-12-ds-review-pack-explain.json'
