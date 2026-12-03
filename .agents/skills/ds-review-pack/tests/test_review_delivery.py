import json
from pathlib import Path

from _util import REPO
from lecture_sources import validate_lecture_source
from review_audit import POLICY_VERSION, audit_reviews
from review_inventory import collect_reviews


def original_mappings():
    path = REPO / "docs/verify/2026-10-17-review-question-overhaul.json"
    report = json.loads(path.read_text(encoding="utf-8"))
    return {pack["date"]: pack["old_card_mapping"] for pack in report["packs"]}


def test_all_packs_current_revision_and_complete_coverage():
    rows = collect_reviews(REPO)
    revised = original_mappings()
    assert revised.keys() <= {row["range"] for row in rows}
    for row in rows:
        path = Path(row["manifest_path"])
        manifest = json.loads(path.read_text(encoding="utf-8"))
        selection = json.loads(path.with_name("selection.json").read_text(encoding="utf-8"))
        selected = selection["selected"]
        assert [(q["id"], q["source"]) for q in selected] == [
            (q["id"], q["source"]) for q in manifest["problems"]
        ], row["range"]
        assert all(q["verification"]["result"] == "pass" for q in selected)
        if row["range"] in revised:
            assert selection["mode"] == "revision"
        if selection["mode"] == "revision":
            assert selection["policy_version"] == POLICY_VERSION
            assert selection["coverage"]
        for problem in manifest["problems"]:
            if problem.get("source_kind") == "lecture-code":
                assert validate_lecture_source(REPO, problem, manifest["sessions"]) == [], (
                    row["range"], problem["id"]
                )
    assert audit_reviews(REPO)["status"] == "pass"


def test_every_changed_card_has_mapping_and_verification():
    historical = original_mappings()
    for row in collect_reviews(REPO):
        path = Path(row["manifest_path"]).with_name("selection.json")
        selection = json.loads(path.read_text(encoding="utf-8"))
        if selection["mode"] != "revision":
            continue
        mappings = selection["replacements"]
        assert mappings and all(r["reason"] and r["old_content_sha256"] for r in mappings)
        assert all(q["verification"].get("evidence") for q in selection["selected"])
        if row["range"] in historical:
            fields = ("old_id", "old_source", "old_content_sha256")
            assert [tuple(r[k] for k in fields) for r in mappings] == [
                tuple(r[k] for k in fields) for r in historical[row["range"]]
            ], row["range"]
