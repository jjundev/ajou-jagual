"""Recheck current artifacts and saved independent evidence; never invent a fresh review."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify(repo):
    notes=repo/'복습노트'
    if not notes.is_dir() or not (any(notes.glob('*/복습문제_*.html'))
                              or any(notes.glob('*/.pack/자료_복습팩/복습문제_*.json'))):
        raise ValueError('zero question inputs')
    sys.path.insert(0,str(repo/'.agents/skills/ds-review-pack/scripts'))
    from review_inventory import collect_reviews
    from review_audit import audit_reviews
    from explanation_delivery_checks import current_item, check_pack, published_bytes, published_note_blobs, safe, verify_selection_proofs
    from historical_delivery import matches_recorded_digest, protected_file_matches, snapshot_matches
    from lecture_revision_evidence import verify_lecture_revisions

    rows = collect_reviews(repo)
    audit = audit_reviews(repo)
    if audit['status'] != 'pass':
        raise ValueError('global review audit failed')
    report_path = 'docs/verify/2026-10-17-no-exam-coverage.json'
    coverage_revision = '2e1a32a19263faed6bccb2376b92588bafbce86b'
    if not snapshot_matches(repo, coverage_revision, report_path, sha(repo/report_path)):
        raise ValueError('historical coverage report changed')
    report = json.loads((repo/report_path).read_text(encoding='utf-8'))
    historical = {item['range']: item for item in report['packs']}
    current_ranges = {row['range'] for row in rows}
    published_ranges = {Path(name).parts[1] for name in published_note_blobs(repo)
                        if Path(name).match('*/.pack/자료_복습팩/manifest.json')}
    if not (historical.keys() | published_ranges) <= current_ranges:
        raise ValueError('missing published pack')
    reconciled = verify_lecture_revisions(repo, rows)
    for row in rows:
        item = current_item(repo, row)
        retained = set(historical.get(row['range'], {}).get('problem_ids', []))
        if not retained <= set(item['problem_ids']):
            raise ValueError('missing historical question: ' + row['range'])
        root = Path(row['review_path']).parent
        issues = check_pack(repo, item, allow_published_revision=True)
        if issues:
            raise ValueError(f"{row['range']}: {issues}")
        selection_path = Path(row['manifest_path']).with_name('selection.json')
        selection = json.loads(selection_path.read_text(encoding='utf-8'))
        selected = selection['selected']
        if [(q['id'], q['source']) for q in selected] != [(q['id'], q['source']) for q in row['cards']]:
            raise ValueError('selected questions changed: ' + row['range'])
        verify_selection_proofs(repo, selection_path, [q for q in selected
                                                      if q['id'] not in retained and not isinstance(q['evidence'], list)])
        for card, q in zip(row['cards'], selected):
            verification = q['verification']
            if verification['result'] != 'pass':
                raise ValueError('unapproved selection: ' + row['range'] + '/' + card['id'])
            if card['id'] in retained or isinstance(q['evidence'], list):
                if verification['content_sha256'] != card['content_sha256'] and (row['range'],card['id']) not in reconciled:
                    raise ValueError('independent verification changed: ' + row['range'] + '/' + card['id'])
                if not q['evidence'] or not all(verification.get(k) for k in ('method', 'independent_answer', 'reasoning')):
                    raise ValueError('independent evidence missing: ' + row['range'] + '/' + card['id'])
                for evidence in q['evidence']:
                    if not evidence.get('locator'):
                        raise ValueError('selection evidence locator missing: ' + card['id'])
                    path = safe(repo, evidence['path'])
                    if not matches_recorded_digest(path.read_bytes(), evidence['sha256'], path):
                        raise ValueError('independent evidence changed: ' + str(path))

        pdf_path = root/'.pack/자료_PDF/pdf-validation.json'
        pdf = json.loads(pdf_path.read_text(encoding='utf-8'))
        source = repo/item['source']
        if not matches_recorded_digest(source.read_bytes(), pdf['source_sha256'], source):
            if not (published_bytes(repo, pdf_path) and published_bytes(repo, source)):
                raise ValueError('PDF source changed: ' + row['range'])
        names = [Path(row['review_path']).stem + '-' + role + '.pdf' for role in ('문제', '답안')]
        if pdf['status'] != 'published' or pdf['logical_ids'] != item['problem_ids'] or pdf['pdfs'] != names:
            raise ValueError('PDF publication differs: ' + row['range'])
        for name in names:
            if sha(root/name) != pdf['artifact_hashes'][name]:
                raise ValueError('PDF artifact changed: ' + name)
    for name, digest in report['protected_files'].items():
        if not protected_file_matches(repo,repo,name,digest):
            raise ValueError('protected file changed: ' + name)
    return dict(status='pass',pack_count=len(rows),question_count=sum(len(r['cards']) for r in rows),
                historical_pack_count=len(historical),input_location='published sources and fragments',
                scope='current artifact integrity and saved independent verification; no fresh human review')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--kind',default='integrity');ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    try:result=verify(a.repo.resolve())
    except (OSError,ValueError,KeyError) as exc:print(str(exc));return 1
    if a.output:
        a.output.mkdir(parents=True,exist_ok=True)
        (a.output/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False));return 0

if __name__=='__main__':raise SystemExit(main())
