"""The restored corpus must keep distinct exams and all previously retained cards."""
from collections import Counter
import json
import os
from pathlib import Path
from _util import REPO
from review_source import read_review
from review_inventory import collect_reviews

def current_rows():
    overlay=os.environ.get('DS_REVIEW_TEST_OVERLAY')
    return collect_reviews(REPO,overlays=json.loads(Path(overlay).read_text(encoding='utf-8')) if overlay else None)

def test_all_distinct_exams_and_lecture_textbook_cards_retained():
    rows = current_rows()
    record = REPO / 'docs/verify/exam-restore-20261017'
    required = json.loads((record / 'required-exams.json').read_text(encoding='utf-8'))
    occurrences = Counter(q['source'] for row in rows for q in row['cards'])
    assert all(occurrences[source] == 1 for source in required)

    baseline = json.loads((record / 'baseline.json').read_text(encoding='utf-8'))
    by_date = {row['range']: {q['source']: q for q in row['cards']} for row in rows}
    restored = json.loads((record / 'restored.json').read_text(encoding='utf-8'))
    for original in restored:
        assert by_date[original['range']][original['source']]['id'] == original['id']
    for row in baseline:
        for original in row['cards']:
            current = by_date[row['range']][original['source']]
            assert current['id'] == original['id']
            assert current['source_kind'] == original['source_kind']
            # Lecture questions have since been revised and carry their own review evidence.
            if original['source_kind'] != 'lecture-code':
                assert current['content_sha256'] == original['content_sha256']


def test_restored_original_loop_has_consistent_count_examples():
    row=next(r for r in current_rows() if r['range']=='0914')
    from update_review import extract_cards
    card=next(c for c in extract_cards(read_review(Path(row['review_path']))) if c['source']=='unk-final-ltk-q1')
    raw=card['raw']
    assert '29 + 58 = 87' in raw
    assert 'i = 2 → 58번' in raw
    assert '바꾼 변형' not in raw
    assert 'k&lt;30' in raw and '29n(n-1)/2' in raw
