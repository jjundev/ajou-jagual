"""Verify the restored exams and every published derivative without fabricating review."""
from pathlib import Path
import argparse
import importlib.util
import json
import subprocess
import sys

def verify(repo):
    sys.path.insert(0, str(repo/'.agents/skills/ds-review-pack/scripts'))
    from historical_delivery import blob, historical_cards, RESTORE_REVISION
    from review_inventory import collect_reviews
    from update_review import extract_cards

    evidence = repo/'docs/verify/exam-restore-20261017'
    report, archived = historical_cards(repo, RESTORE_REVISION, '2026-10-17-exam-restore.json')
    required = json.loads((evidence/'required-exams.json').read_text(encoding='utf-8'))
    current = {(row['range'], c['id']): c for row in collect_reviews(repo) for c in row['cards']}
    assert len(report['packs']) == 10 and len(archived) == 71
    assert all(current[key]['source'] == old['source'] for key, old in archived.items())
    cohort = [current[key] for key in archived]
    assert sum(c['source_kind'] == 'lecture-code' for c in cohort) == 30
    assert sum(c['source_kind'] == 'textbook' for c in cohort) == 24
    assert len(required) == 17 and sorted(c['source'] for c in cohort if c['source'] in required) == sorted(required)

    preserved = 0
    for pack in report['packs']:
        previous = blob(repo, 'c3a1e8fd8b2a924654bc3f51cf4d2a7195edc15d', pack['source'])
        for old in extract_cards(previous.decode('utf-8').replace('\r\n', '\n')):
            restored = archived[pack['range'], old['id']]
            assert restored['source'] == old['source'] and restored['raw'] == old['raw']
            preserved += 1
    assert preserved == 62
    spec = importlib.util.spec_from_file_location('current_coverage', repo/'docs/verify/rerun-no-exam-coverage.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.verify(repo)
    subprocess.run([sys.executable, str(evidence/'verify_restored.py')], check=True)
    return dict(status='pass', pack_count=10, question_count=71, questions=71,
                input_location='published sources and fragments', exams=17, lecture=30, textbook=24,
                preserved_raw_cards=preserved, restored=9,
                scope='exam-restoration cohort, retained current identities and live artifact integrity')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument('--kind',default='integrity')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    try:
        result=verify(args.repo.resolve())
        if args.output:
            args.output.mkdir(parents=True,exist_ok=True)
            (args.output/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False))
    except (AssertionError,ValueError,OSError,KeyError) as exc:print(str(exc),file=sys.stderr);sys.exit(1)
