import copy
import json
import re
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

from _util import FIXTURES, SCRIPTS

import trace_figs


def write_tmp(trace: dict, directory: str) -> Path:
    """trace 를 directory 아래 JSON 파일로 쓰고 경로를 돌려준다."""
    path = Path(directory) / "trace.json"
    path.write_text(json.dumps(trace, ensure_ascii=False), encoding="utf-8")
    return path


class TestLint(unittest.TestCase):
    def setUp(self):
        self.t = trace_figs.load(FIXTURES / "trace" / "inorder-1105.json")

    def test_fixture_is_clean(self):
        self.assertEqual(trace_figs.lint(self.t), [])

    def test_lint_codes(self):
        cases = {
            "missing-node": lambda t: t["structures"][0]["nodes"]["7"].update(l="99"),
            "key-count": lambda t: [s.pop("key", None) for s in t["steps"]],
            "too-many-steps": lambda t: t["steps"].extend([t["steps"][0]] * 27),
            "unknown-structure": lambda t: t["steps"][0]["state"].update(zz=[]),
            "dollar": lambda t: t["steps"][0].update(text="$x$"),
            "version": lambda t: t.update(version=2),
            "id": lambda t: t.update(id="Bad Id"),
            "no-steps": lambda t: t.update(steps=[]),
            "unknown-kind": lambda t: t["structures"][1].update(kind="heap"),
            "too-many-nodes": lambda t: t["structures"][0]["nodes"].update(
                {f"n{i}": {} for i in range(25)}),
            "too-many-cells": lambda t: t["structures"][2].update(size=21),
        }
        for code, mutate in cases.items():
            with self.subTest(code=code):
                t = copy.deepcopy(self.t)
                mutate(t)
                self.assertIn(code, trace_figs.lint(t))

    def test_lint_rejects_dollar(self):
        t = copy.deepcopy(self.t)
        t["steps"][3]["text"] = "비용은 $O(n)$"
        self.assertEqual(trace_figs.lint(t), ["dollar"])
        with tempfile.TemporaryDirectory() as tmp:
            path = write_tmp(t, tmp)
            with self.assertRaises(trace_figs.TraceError) as ctx:
                trace_figs.load(path)
        self.assertEqual(ctx.exception.code, "dollar")

    def test_sha_is_stable_under_key_order(self):
        a = trace_figs.trace_sha(self.t)
        b = trace_figs.trace_sha(json.loads(json.dumps(self.t, sort_keys=False)))
        self.assertEqual(a, b)
        self.assertEqual(len(a), 12)


def full_tree(n: int) -> dict:
    """완전 이진 트리. 키 "1".."n"."""
    nodes = {}
    for i in range(1, n + 1):
        child = {}
        if 2 * i <= n:
            child["l"] = str(2 * i)
        if 2 * i + 1 <= n:
            child["r"] = str(2 * i + 1)
        nodes[str(i)] = child
    return {"id": "t", "kind": "bintree", "root": "1", "nodes": nodes}


def single_step_trace(struct: dict) -> dict:
    return {"version": 1, "id": "one", "structures": [struct],
            "steps": [{"text": "한 단계예요.", "state": {struct["id"]: {"cur": "1", "done": [], "null_at": None, "changed": []}}}]}


def viewbox_width(svg: str) -> float:
    return float(re.search(r'viewBox="0 0 ([\d.]+) ', svg).group(1))


class TestRender(unittest.TestCase):
    def setUp(self):
        self.t = trace_figs.load(FIXTURES / "trace" / "inorder-1105.json")

    def test_layout_x_follows_inorder(self):
        pos = trace_figs.tree_layout(self.t["structures"][0])
        self.assertEqual(sorted(pos, key=lambda k: pos[k][0]), ["3", "7", "12", "18", "26", "27", "31"])
        self.assertEqual(pos["27"][1], pos["18"][1] + 3 * 56)

    def test_layout_uses_structure_not_key_order(self):
        s = {"id": "t", "kind": "bintree", "root": "+", "nodes": {
            "+": {"l": "*", "r": "/"}, "*": {"l": "a", "r": "b"}, "/": {"l": "c", "r": "d"},
            "a": {}, "b": {}, "c": {}, "d": {}}}
        pos = trace_figs.tree_layout(s)
        self.assertEqual(sorted(pos, key=lambda k: pos[k][0]), ["a", "*", "b", "+", "c", "/", "d"])

    def test_wide_tree_fits_width(self):
        svg = trace_figs.step_svg(single_step_trace(full_tree(31)), 0, "x")
        self.assertLessEqual(viewbox_width(svg), 720)

    def test_step_svg_contract(self):
        svg = trace_figs.step_svg(self.t, 0, "trace-inorder-1105-s1")
        self.assertNotIn("style=", svg)
        self.assertEqual(set(re.findall(r'class="([^"]+)"', svg)) - {"fig-ink", "fig-accent", "fig-dot", "fig-text", "fig-muted"}, set())
        self.assertIn('aria-label="18에서는 왼쪽을 먼저 처리해요.', svg)
        self.assertIn(">미뤄 둔 노드<", svg)
        # 스택 칸은 글자 18 바로 앞에 rect 가 있고, 트리 노드는 circle 뒤에 18 이 온다
        self.assertRegex(svg, r'<rect class="fig-ink"[^>]*/><text class="fig-text"[^>]*>18</text>')

    def test_null_marker(self):
        i = next(n for n, s in enumerate(self.t["steps"]) if s["state"]["t"].get("null_at"))
        self.assertIn(">NULL<", trace_figs.step_svg(self.t, i, "x"))

    def test_shadow_order(self):
        svg = trace_figs.shadow_svg(self.t, "t", "fig-inorder-shadow")
        self.assertIn("3, 7, 12, 18, 26, 27, 31", svg)

    def test_deterministic_and_stable_viewbox(self):
        a = [trace_figs.step_svg(self.t, i, "x") for i in range(len(self.t["steps"]))]
        b = [trace_figs.step_svg(self.t, i, "x") for i in range(len(self.t["steps"]))]
        self.assertEqual(a, b)
        self.assertEqual(len({re.search(r'viewBox="[^"]+"', s).group(0) for s in a}), 1)

    def test_text_is_escaped(self):
        t = copy.deepcopy(self.t)
        t["steps"][0]["text"] = 'a < b & "c"'
        svg = trace_figs.step_svg(t, 0, "x", hidden=True)
        self.assertIn('aria-label="a &lt; b &amp; &quot;c&quot;"', svg)
        self.assertIn(" hidden>", svg)

    def test_list_structure(self):
        t = {"version": 1, "id": "l", "structures": [{"id": "ls", "kind": "list", "label": "연결"}],
             "steps": [{"text": "이어요.", "state": {"ls": {"order": ["a", "b", "c"], "ptr": {"p": "b"}, "edge_changed": [["a", "b"]]}}}]}
        svg = trace_figs.step_svg(t, 0, "x")
        self.assertIn(">p<", svg)
        self.assertIn('class="fig-accent" d="M', svg)
        self.assertNotIn("style=", svg)

    def test_stack_and_wide_content_fit_width(self):
        t = single_step_trace(full_tree(31))
        t["structures"].append({"id": "st", "kind": "stack", "label": "미뤄 둔 노드"})
        t["steps"][0]["state"]["st"] = ["1", "2", "4"]
        self.assertLessEqual(viewbox_width(trace_figs.step_svg(t, 0, "x")), 720)

    def test_20_cell_array_fits_width(self):
        vals = [str(i) for i in range(20)]
        t = {"version": 1, "id": "a", "structures": [{"id": "a", "kind": "array", "size": 20}],
             "steps": [{"text": "배열이에요.", "state": {"a": {"values": vals, "hi": [3], "ptr": {"i": 3}}}}]}
        self.assertLessEqual(viewbox_width(trace_figs.step_svg(t, 0, "x")), 720)

    def test_20_node_list_fits_width(self):
        order = [f"n{i}" for i in range(20)]
        t = {"version": 1, "id": "l", "structures": [{"id": "l", "kind": "list"}],
             "steps": [{"text": "목록이에요.", "state": {"l": {"order": order, "ptr": {}, "edge_changed": [["n0", "n1"]]}}}]}
        self.assertLessEqual(viewbox_width(trace_figs.step_svg(t, 0, "x")), 720)

    def test_shadow_structure(self):
        svg = trace_figs.shadow_svg(self.t, "t", "x")
        self.assertEqual(svg.count('stroke-dasharray="4 3"'), 7)
        self.assertEqual(len(re.findall(r'<text class="fig-text"', svg)), 14)  # 노드 안 7 + 아래 값 7
        self.assertIn('class="fig-accent" d="M', svg)

    def test_shadow_unknown_structure(self):
        with self.assertRaises(ValueError):
            trace_figs.shadow_svg(self.t, "nope", "x")


class TestFragments(unittest.TestCase):
    def setUp(self):
        self.t = trace_figs.load(FIXTURES / "trace" / "inorder-1105.json")

    def test_note_fragment_parts(self):
        h = trace_figs.render(self.t, "note")
        self.assertEqual(h.count("<svg id=\"trace-inorder-1105-s"), 14)
        self.assertEqual(h.count(" hidden"), 13 + 2)  # 숨긴 단계 13 + widget-static + ol.steps
        self.assertIn('<ol class="steps" id="trace-inorder-1105-steps" data-trace="inorder-1105" hidden>', h)
        self.assertEqual(re.findall(r"<li>(.*?)</li>", h), [s["text"] for s in self.t["steps"]])
        self.assertIn('data-trace-sha="' + trace_figs.trace_sha(self.t) + '"', h)
        self.assertEqual(h.count('id="widget-trace-inorder-1105-static-'), 4)
        self.assertIn("<!-- /trace inorder-1105 -->", h)
        self.assertLess(h.index("<!-- /trace inorder-1105 -->"), h.index('<script id="widget-trace-inorder-1105-ui">'))

    def test_two_players_do_not_collide(self):
        t2 = copy.deepcopy(self.t)
        t2["id"] = "inorder-b"
        doc = trace_figs.render(self.t, "note") + trace_figs.render(t2, "note")
        ids = re.findall(r' id="([^"]+)"', doc)
        self.assertEqual(len(ids), len(set(ids)))

    def test_text_is_escaped(self):
        t = copy.deepcopy(self.t)
        t["steps"][0]["text"] = "a<b & c"
        self.assertIn("a&lt;b &amp; c", trace_figs.render(t, "note"))

    def test_cli_render_matches_function(self):
        path = str(FIXTURES / "trace" / "inorder-1105.json")
        for target in ("note", "explain"):
            out = subprocess.run([sys.executable, str(SCRIPTS / "trace_figs.py"), "render", path, "--target", target],
                                 capture_output=True, text=True, check=True).stdout
            self.assertEqual(out, trace_figs.render(self.t, target))

    def test_cli_lint_and_shadow(self):
        path = str(FIXTURES / "trace" / "inorder-1105.json")
        r = subprocess.run([sys.executable, str(SCRIPTS / "trace_figs.py"), "lint", path], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        sid = self.t["structures"][0]["id"]
        r = subprocess.run([sys.executable, str(SCRIPTS / "trace_figs.py"), "shadow", path, "--structure", sid, "--id", "sh-1"],
                           capture_output=True, text=True, check=True)
        self.assertIn('<svg id="sh-1"', r.stdout)
        with tempfile.TemporaryDirectory() as d:
            bad = copy.deepcopy(self.t)
            bad["steps"][0]["text"] = "비용 $x$"
            r = subprocess.run([sys.executable, str(SCRIPTS / "trace_figs.py"), "lint", str(write_tmp(bad, d))],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertTrue(r.stdout.strip())

    def test_render_rejects_bad_target(self):
        with self.assertRaises(ValueError):
            trace_figs.render(self.t, "pdf")


class TestVerify(unittest.TestCase):
    def setUp(self):
        self.t = trace_figs.load(FIXTURES / "trace" / "inorder-1105.json")
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, self.dir, True)

    def dump(self):
        (self.dir / "inorder-1105.json").write_text(json.dumps(self.t, ensure_ascii=False), encoding="utf-8")

    def test_stale_trace_fails(self):
        self.dump()
        h = trace_figs.render(self.t, "note")
        self.assertEqual(trace_figs.verify(h, self.dir), [])
        self.t["steps"][2]["text"] += "!"
        self.dump()
        self.assertEqual(trace_figs.verify(h, self.dir), [("trace-stale", "inorder-1105")])

    def test_missing_json(self):
        self.assertEqual(trace_figs.verify(trace_figs.render(self.t, "note"), self.dir),
                         [("trace-missing", "inorder-1105")])

    def test_broken_json_is_stale_not_crash(self):
        (self.dir / "inorder-1105.json").write_text("{", encoding="utf-8")
        self.assertEqual(trace_figs.verify(trace_figs.render(self.t, "note"), self.dir),
                         [("trace-stale", "inorder-1105")])

    def test_script_moved_before_body_end_is_fresh(self):
        self.dump()
        h = trace_figs.render(self.t, "note")
        i = h.index("<script")
        doc = f"<html><body>{h[:i]}<p>later</p>{h[i:]}</body></html>"
        self.assertEqual(trace_figs.verify(doc, self.dir), [])

    def test_missing_or_changed_script_is_stale(self):
        self.dump()
        h = trace_figs.render(self.t, "note")
        i = h.index("<script")
        self.assertEqual(trace_figs.verify(h[:i], self.dir), [("trace-stale", "inorder-1105")])
        self.assertEqual(trace_figs.verify(h.replace("function", "fun ction", 1), self.dir),
                         [("trace-stale", "inorder-1105")])

    def test_explain_fragment(self):
        self.dump()
        h = trace_figs.render(self.t, "explain")
        self.assertEqual(trace_figs.verify(h, self.dir), [])

    def test_cli_verify(self):
        self.dump()
        f = self.dir / "n.html"
        f.write_text(trace_figs.render(self.t, "note"), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPTS / "trace_figs.py"), "verify", str(f), "--traces", str(self.dir)],
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.t["steps"][0]["text"] += "!"
        self.dump()
        r = subprocess.run([sys.executable, str(SCRIPTS / "trace_figs.py"), "verify", str(f), "--traces", str(self.dir)],
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.strip()), (1, "trace-stale inorder-1105"))


class TestMalformed(unittest.TestCase):
    def setUp(self):
        self.t = trace_figs.load(FIXTURES / "trace" / "inorder-1105.json")

    def _codes(self, mutate):
        t = copy.deepcopy(self.t)
        mutate(t)
        return trace_figs.lint(t)

    def test_non_dict_values_never_raise(self):
        for value in (None, 1, "x", [], [1], True, 1.5):
            self.assertEqual(trace_figs.lint(value), ["not-object"])

    def test_step_text_missing_or_not_str(self):
        self.assertIn("text", self._codes(lambda t: t["steps"][0].pop("text")))
        self.assertIn("text", self._codes(lambda t: t["steps"][0].update(text=5)))

    def test_structure_id_must_be_unique_str(self):
        self.assertIn("structure-id", self._codes(lambda t: t["structures"][0].update(id=[1])))
        self.assertIn("structure-id", self._codes(lambda t: t["structures"].append(copy.deepcopy(t["structures"][0]))))
        self.assertIn("structure-id", self._codes(lambda t: t["structures"].append(5)))

    def test_unhashable_refs_do_not_raise(self):
        def root(t): t["structures"][0]["root"] = ["a"]
        def child(t): t["structures"][0]["nodes"][next(iter(t["structures"][0]["nodes"]))]["l"] = {"x": 1}
        def done(t):
            for s in t["steps"]:
                for v in s.get("state", {}).values():
                    if isinstance(v, dict):
                        v["done"] = [["a"]]
                        return
        def changed(t):
            for s in t["steps"]:
                for v in s.get("state", {}).values():
                    if isinstance(v, dict):
                        v["changed"] = [1]
                        return
        for m in (root, child, done, changed):
            self.assertIn("bad-ref", self._codes(m))

    def test_cyclic_tree_is_not_a_tree_and_does_not_hang(self):
        def cyc(t):
            nodes = t["structures"][0]["nodes"]
            root = t["structures"][0]["root"]
            nodes[root]["l"] = root
        self.assertIn("not-a-tree", self._codes(cyc))

    def test_shared_child_is_not_a_tree(self):
        def shared(t):
            nodes = t["structures"][0]["nodes"]
            root = t["structures"][0]["root"]
            nodes[root]["l"] = nodes[root]["r"] = next(k for k in nodes if k != root)
        self.assertIn("not-a-tree", self._codes(shared))

    def test_verify_on_malformed_json_is_stale(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(__import__("shutil").rmtree, d, True)
        h = trace_figs.render(self.t, "note")
        for payload in ("[]", "5", "null"):
            (d / "inorder-1105.json").write_text(payload, encoding="utf-8")
            self.assertEqual(trace_figs.verify(h, d), [("trace-stale", "inorder-1105")], payload)


class TestGraphAndIndices(unittest.TestCase):
    def _sample(self) -> dict:
        return {
            "version": 1,
            "id": "graph-demo",
            "title": "그래프+배열 테스트",
            "structures": [
                {
                    "id": "g",
                    "kind": "graph",
                    "label": "최단 경로 트리",
                    "nodes": {"0": [40, 40], "1": [160, 40], "2": [100, 120]},
                    "edges": [
                        {"u": "0", "v": "1", "w": "7", "lx": 100, "ly": 30},
                        {"u": "0", "v": "2", "w": "3"},
                        {"u": "2", "v": "1", "w": "2"},
                    ],
                },
                {"id": "dist", "kind": "array", "label": "distance[]", "size": 3, "indices": True},
            ],
            "steps": [
                {
                    "text": "초기화",
                    "key": True,
                    "state": {
                        "g": {"cur": "0", "done": ["0"], "changed": [], "tree_edges": [], "relax_edges": [["0", "1"], ["0", "2"]]},
                        "dist": {"values": ["0", "7", "3"], "hi": [0], "ptr": {"u": 0}},
                    },
                },
                {
                    "text": "정점 2 확정",
                    "key": True,
                    "state": {
                        "g": {"cur": "2", "done": ["0", "2"], "changed": ["1"], "tree_edges": [["0", "2"]], "relax_edges": [["2", "1"]]},
                        "dist": {"values": ["0", "5", "3"], "hi": [2, 1], "ptr": {"u": 2}},
                    },
                },
            ],
        }

    def test_graph_lint_clean_and_errors(self):
        t = self._sample()
        self.assertEqual(trace_figs.lint(t), [])
        bad_edge = copy.deepcopy(t)
        bad_edge["structures"][0]["edges"].append({"u": "0", "v": "9"})
        self.assertIn("missing-node", trace_figs.lint(bad_edge))
        bad_tree = copy.deepcopy(t)
        bad_tree["steps"][1]["state"]["g"]["tree_edges"] = [["0", "9"]]
        self.assertIn("missing-node", trace_figs.lint(bad_tree))
        bad_coord = copy.deepcopy(t)
        bad_coord["structures"][0]["nodes"]["0"] = [40]
        self.assertIn("bad-ref", trace_figs.lint(bad_coord))

    def test_graph_render_contract_and_verify(self):
        t = self._sample()
        svg0 = trace_figs.step_svg(t, 0, "g-s1")
        svg1 = trace_figs.step_svg(t, 1, "g-s2")
        for svg in (svg0, svg1):
            self.assertNotIn("style=", svg)
            self.assertEqual(set(re.findall(r'class="([^"]+)"', svg)) - {"fig-ink", "fig-accent", "fig-dot", "fig-text", "fig-muted"}, set())
            self.assertLessEqual(viewbox_width(svg), 720)
        # viewBox is identical across steps
        vb = lambda s: re.search(r'viewBox="([^"]+)"', s).group(1)
        self.assertEqual(vb(svg0), vb(svg1))
        # tree_edges uses stroke-width="3", relax_edges uses stroke-dasharray="5 3", array indices rendered
        self.assertIn('stroke-width="3"', svg1)
        self.assertIn('stroke-dasharray="5 3"', svg1)
        self.assertIn('font-size="11" text-anchor="middle">0</text>', svg1)
        # round-trip verify
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "graph-demo.json"
            p.write_text(json.dumps(t, ensure_ascii=False), encoding="utf-8")
            html = trace_figs.render(t, "note")
            self.assertEqual(trace_figs.verify(html, Path(tmp)), [])

    def test_graph_and_table_side_by_side_layout(self):
        t = self._sample()
        t["structures"][1] = {"id": "tbl", "kind": "table", "label": "상태 표", "cols": ["v", "dist", "prev", "S"], "widths": [34, 54, 52, 56]}
        t["steps"][0]["state"] = {
            "g": t["steps"][0]["state"]["g"],
            "tbl": {"rows": [["0", "0", "-", "확정"], ["1", "7", "0", "-"], ["2", "3", "0", "-"]], "hi_rows": [0], "hi_cells": [[1, 1], [2, 1]], "ptr": {"v": 0}},
        }
        t["steps"][1]["state"] = {
            "g": t["steps"][1]["state"]["g"],
            "tbl": {"rows": [["0", "0", "-", "확정"], ["1", "5", "2", "-"], ["2", "3", "0", "확정"]], "hi_rows": [2], "hi_cells": [[1, 1], [1, 2]], "ptr": {"u": 2}},
        }
        self.assertEqual(trace_figs.lint(t), [])
        svg = trace_figs.step_svg(t, 1, "gt-s2")
        m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
        w, h = float(m.group(1)), float(m.group(2))
        self.assertLessEqual(w, 720)
        self.assertGreater(w, h)  # landscape side-by-side layout
        self.assertNotIn("style=", svg)
        self.assertEqual(set(re.findall(r'class="([^"]+)"', svg)) - {"fig-ink", "fig-accent", "fig-dot", "fig-text", "fig-muted"}, set())
        bad_cols = copy.deepcopy(t)
        bad_cols["structures"][1]["widths"] = [30, 30]
        self.assertIn("bad-ref", trace_figs.lint(bad_cols))


if __name__ == "__main__":
    unittest.main()
