import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/ds-final-exam-forecast/scripts"
sys.path.insert(0, str(SCRIPTS))
import past_exam
import forecast_helper


def selection(no_hash=False):
    short = ["2017-mid-c050-q5", "2015-ljw-q1#14,16", "2019-final-q1",
             "2015-ljw-q1#10-11", "2019-final-q4", "2019-final-q3"]
    rest = ["2017-final2-q1", "2017-final-kdh-q3", "2017-final2-q2",
            "2016-final-ljw-q5", "2016-final-ljw-q7", "2017-final-kdh-q6"]
    if no_hash:
        short[4] = "2019-final-q5"
        rest.pop(3)
    return {"p1": short, **{f"p{i}": ref for i, ref in enumerate(rest, 2)}}


def sample_archive(folder, no_hash=False, refs=None, scores=None):
    refs = refs or selection(no_hash)
    fields = past_exam.card_fields(ROOT, refs, no_hash)
    if scores is None:
        scores = [18, 17, 17, 16, 16, 16] if no_hash else [18, 14, 14, 14, 12, 14, 14]
    cards = []
    for (pid, entry), score in zip(fields.items(), scores):
        cards.append(
            f'<article class="card" id="{pid}" data-source="{entry["source"]}" data-source-kind="past-exam">'
            f'<h3>{pid.upper()}. 기출문제 ({score}점)</h3>{entry["problem"]}{entry["original"]}'
            '<details class="hint"><summary>힌트 보기</summary><p>테스트 힌트</p></details>'
            '<details class="solution"><summary>풀이 보기</summary><ul class="steps"><li>테스트 풀이</li></ul>'
            '<div class="answer">테스트 답안</div></details></article>')
    name = "복습문제_1029-1210_FinalMockV1"
    archive = folder / "v1/.pack/자료_복습팩" / (name + ".json")
    archive.parent.mkdir(parents=True)
    data = {"version": 1, "name": name + ".html", "scripts": [], "html_sha256": "",
            "past_sources": refs, "sections": ['<section id="partA">' + "".join(cards) + "</section>"]}
    archive.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return archive


class ForecastTests(unittest.TestCase):
    def cli(self, *args, success=True):
        run = subprocess.run([sys.executable, "-B", "-X", "utf8", SCRIPTS / "forecast_helper.py", *args],
                             cwd=ROOT, capture_output=True, encoding="utf-8")
        self.assertEqual(run.returncode == 0, success, run.stderr)
        return run.stdout

    def test_pool(self):
        pool = past_exam.candidates(ROOT)
        self.assertTrue({"2015-ljw-q1", "2017-mid-c050-q5", "unk-final-ltk-q3"} <= pool.keys())
        self.assertFalse(any(key.startswith("2021-mock1") for key in pool))
        self.assertFalse({"2017-final2-q3", "2019-final-q8", "2015-ljw-q3", "2017-final-kdh-q7",
                          "unk-final-ltk-q2"} & pool.keys())

    def test_default_and_reuse(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            archive = sample_archive(Path(tmp))
            args = ("next-version", "--root", tmp)
            default = json.loads(self.cli(*args))
            self.assertNotIn("past_candidates", default)
            self.assertNotIn("past_sources", default["previous_versions"][0])
            result = json.loads(self.cli(*args, "--past-only"))
            self.assertEqual(result["version"], "v2")
            self.assertEqual(result["previous_versions"][0]["past_sources"], selection())
            rows = result["past_candidates"]
            self.assertFalse(rows[0]["used"])
            self.assertEqual(next(r["used"] for r in rows if r["id"] == "2015-ljw-q1"),
                             ["2015-ljw-q1#14,16", "2015-ljw-q1#10-11"])
            self.assertIn("PASS", self.cli("check-past", "--archive", archive))

    def test_distribution(self):
        profiles = {p["source"]: p for p in past_exam.final_profiles(ROOT)}
        self.assertEqual(profiles["2019-final"]["raw_count"], 11)
        self.assertEqual(profiles["2019-final"]["grouped_count"], 7)
        self.assertNotIn("2017-mid-c050", profiles)
        self.assertFalse(any(i["type"] == "code-write" for p in profiles.values() for i in p["items"]))

    def test_variable_layout(self):
        for count in (5, 8, 10):
            with self.subTest(count=count), tempfile.TemporaryDirectory() as tmp:
                refs = selection(True)
                refs["p2"], refs["p6"] = refs["p6"], refs["p2"]
                refs.update(p7="2016-final-ljw-q6", p8="2016-final-ljw-q8",
                            p9="2016-final-ljw-q4", p10="2019-final-q9")
                refs = dict(list(refs.items())[:count])
                archive = sample_archive(Path(tmp), True, refs, [18] + [9] * (count - 1))
                data = json.loads(archive.read_text(encoding="utf-8"))
                chapters = [12, 10, 9, 12, 8, 10, 10, 8, 7]
                data["exam_plan"] = [{"minutes": 6}] + [
                    {"minutes": 6, "chapter": c} for c in chapters[:count - 1]]
                archive.write_text(json.dumps(data), encoding="utf-8")
                self.assertEqual(past_exam.check_archive(ROOT, archive, True), count)
                self.assertIn(f"{18 + 9 * (count - 1)}점", self.cli(
                    "check-plan", "--archive", archive, "--no-hash"))

    def test_plan_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = sample_archive(Path(tmp))
            data = json.loads(archive.read_text(encoding="utf-8"))
            del data["past_sources"]
            data["exam_plan"] = [{"minutes": 6}] + [
                {"minutes": 9, "chapter": c} for c in [8, 10, 9, 11, 12, 12]]
            archive.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("60분", forecast_helper.check_plan(ROOT, archive))
            with self.assertRaisesRegex(ValueError, "해싱"):
                forecast_helper.check_plan(ROOT, archive, True)
            raw = archive.read_text(encoding="utf-8")
            for old, new in [('(18', '(17'), ('"minutes": 6', '"minutes": 6.5'),
                             ('"chapter": 9', '"chapter": 12'), ('AVL', 'BST'),
                             ('"minutes": 6', '"minutes": -1')]:
                with self.subTest(old=old), self.assertRaises(ValueError):
                    archive.write_text(raw.replace(old, new), encoding="utf-8")
                    forecast_helper.check_plan(ROOT, archive)

    def test_selection_guards(self):
        for pid in ("p6", "p7", "p3"):
            refs = selection()
            if pid == "p6":
                refs[pid] = "2016-final-ljw-q6"
            else:
                del refs[pid]
            with self.assertRaises(ValueError):
                past_exam.card_fields(ROOT, refs)
        refs = selection()
        refs["p8"] = "unk-final-ltk-q7"
        with self.assertRaisesRegex(ValueError, "2개"):
            past_exam.card_fields(ROOT, refs)

    def test_no_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = sample_archive(Path(tmp), True)
            self.assertEqual(past_exam.check_archive(ROOT, archive, True), 6)
            refs = selection(True)
            refs["p1"][4] = "2015-ljw-q1#14-15"
            with self.assertRaisesRegex(ValueError, "해싱"):
                past_exam.card_fields(ROOT, refs, True)

    def test_invalid_sources(self):
        for ref in ["missing", "2021-mock1-q1", "2019-final-q8", "2015-ljw-q1#99",
                    "2015-ljw-q1#3", "2015-ljw-q1#4-2", "2017-mid-c050-q5", "2015-ljw-q1"]:
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                refs = selection()
                refs["p1"][1] = ref
                past_exam.card_fields(ROOT, refs)

    def test_supplemental_diagram_preserves_transcription(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = sample_archive(Path(tmp))
            raw = archive.read_text(encoding="utf-8")
            raw = raw.replace("<p>[그림:", "<figure><svg><text>0</text></svg></figure><p>[그림:", 1)
            archive.write_text(raw, encoding="utf-8")
            self.assertEqual(past_exam.check_archive(ROOT, archive), 7)
            archive.write_text(raw.replace("0 → (1)", "0 → (3)", 1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "p3"):
                past_exam.check_archive(ROOT, archive)

    def test_stale_archive_cannot_pass_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            archive = sample_archive(run)
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            source = archive.parents[2] / archive.with_suffix(".html").name
            (run / "report.json").write_text(json.dumps({"source": str(source), "source_sha256": digest}))
            (run / "run.json").write_text(json.dumps({"targets": ["."]}))
            (run / "source.json").write_text(json.dumps({"sha256": digest}))
            review = run / "review.json"
            review.write_text("{}")
            archive.write_bytes(archive.read_bytes() + b"\n")
            self.cli("write-pdf-review", "--pdf-run", run, "--past-only", "--evidence", "test", success=False)
            self.cli("write-explain-review", "--run", run, "--past-only", "--archive", archive, success=False)
            self.assertEqual(review.read_text(), "{}")

    def test_card_generation_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "selection.json"
            path.write_text(json.dumps(selection()), encoding="utf-8")
            fields = json.loads(self.cli("past-cards", "--selection", path))
            self.assertIn("max heap", fields["p1"]["problem"])
            self.assertNotIn("해싱의 최악", fields["p1"]["problem"])
            self.assertIn("<li>(b) interpolation search", fields["p6"]["problem"])
            archive = sample_archive(folder)
            raw = archive.read_text(encoding="utf-8")
            for old, new in [("target value=19", "target value=18"), ("최대값", "최소값"),
                             ("past-exam", "lecture-code"), ("</ul></div>", "<li>창작</li></ul></div>")]:
                with self.subTest(old=old), self.assertRaises(ValueError):
                    archive.write_text(raw.replace(old, new, 1), encoding="utf-8")
                    past_exam.check_archive(ROOT, archive)


if __name__ == "__main__":
    unittest.main()
