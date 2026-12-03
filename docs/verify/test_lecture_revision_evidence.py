from pathlib import Path

import pytest

from lecture_revision_evidence import verify_lecture_revisions


def test_historical_ledger_allows_additions_and_detects_removal(monkeypatch):
    repo = Path(__file__).resolve().parents[2]
    monkeypatch.syspath_prepend(str(repo / '.agents/skills/ds-review-pack/scripts'))
    from review_inventory import collect_reviews

    rows = collect_reviews(repo)
    row = next(r for r in rows if r['range'] == '0907')
    reviewed = verify_lecture_revisions(repo, rows)
    original = next(c for c in row['cards'] if (row['range'], c['id']) in reviewed)
    row['cards'].append({**original, 'id': 'p_new', 'source': 'new-lecture-question'})
    assert verify_lecture_revisions(repo, rows) == reviewed

    row['cards'].remove(original)
    with pytest.raises(ValueError, match='lecture-card revision set changed'):
        verify_lecture_revisions(repo, rows)
