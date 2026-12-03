"""Check the published lecture-card revisions against the recorded review of both versions."""
import hashlib
import json
from pathlib import Path

LEDGER = Path("docs/verify/lecture-card-revisions.json")


def text_digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def verify_lecture_revisions(repo, rows):
    from review_input import read_review
    from update_review import extract_cards

    ledger = json.loads((repo / LEDGER).read_text(encoding="utf-8"))
    reviewed = set()
    expected = {(date, card_id) for date, pack in ledger["packs"].items()
                for card_id in pack["cards"]}
    for row in rows:
        date = row["range"]
        if date not in ledger["packs"]:
            continue
        pack = ledger["packs"][date]
        solver = {}
        if "blind_solver" in pack:
            reference = pack["blind_solver"]
            text = (repo / reference["path"]).read_text(encoding="utf-8")
            if text_digest(text) != reference["sha256_lf"]:
                raise ValueError(f"{date}: historical blind-solver evidence changed")
            solver = json.loads(text)
        selection = Path(row["manifest_path"]).with_name("selection.json")
        selected = {q["id"]: q for q in json.loads(selection.read_text(encoding="utf-8"))["selected"]}
        published = {c["id"]: c for c in extract_cards(read_review(Path(row["review_path"])))}
        for c in row["cards"]:
            if c["id"] not in pack["cards"]:
                continue
            key = c["id"]
            record = pack["cards"][key]
            prior = selected.get(key, {})
            if (c["source_kind"] != "lecture-code" or not record["review_check"]
                    or prior.get("source") != c["source"] or c["source"] != record["source"]
                    or prior.get("verification", {}).get("result") != "pass"
                    or prior["verification"]["content_sha256"] != record["selection_content_sha256"]
                    or c["content_sha256"] != record["current_content_sha256"]
                    or text_digest(published[key]["raw"]) != record["current_card_sha256"]
                    or ("blind_solver" in pack and not solver.get(key, {}).get("answer"))):
                raise ValueError(f"{date}/{key}: reviewed lecture question, answer or evidence changed")
            reviewed.add((date, key))
    if reviewed != expected:
        raise ValueError(f"lecture-card revision set changed: {sorted(expected ^ reviewed)}")
    return reviewed
