from dataclasses import replace
from pathlib import PureWindowsPath

import pytest

from mpe_render import build_explanation
from mpe_rerender import verified_references
from mpe_source import sha256
from mpe_types import ExplainError
from test_sync import synthetic


def test_verify_reference_from_windows_checkout(tmp_path):
    current = tmp_path / "source.txt"
    current.write_text("original")
    old = PureWindowsPath("C:/Course/Repository")
    ref = {"path": str(old / current.name), "sha256": sha256(current)}
    assert verified_references([ref], str(old), tmp_path) == (
        [{**ref, "path": str(current)}], True)
    current.write_text("changed")
    assert not verified_references([ref], str(old), tmp_path)[1]


@pytest.mark.parametrize("scope", ["conditions_html", "original_html", "authored"])
def test_array_table_styles_stay_scoped(tmp_path, scope):
    repo, pack, fragments = synthetic(tmp_path)
    cell = 'style="white-space:nowrap;min-width:2.65rem"'
    table = (f'<div class="table-wrap" style="max-width:100%;overflow:auto">'
             f'<table><tr><th {cell}>i</th><td {cell}>0</td></tr></table></div>')
    if scope == "authored":
        with pytest.raises(ExplainError, match="style"):
            build_explanation(pack, {"p1": fragments["p1"] + table}, tmp_path/"stage", repo)
    else:
        p = replace(pack.problems[0], **{scope: table})
        out = build_explanation(replace(pack, problems=(p,)), fragments, tmp_path/"stage", repo)
        assert out.html.read_text().count(cell) == 2
        p = replace(p, **{scope: table.replace("2.65rem", "2.65rem;color:red")})
        with pytest.raises(ExplainError, match="style"):
            build_explanation(replace(pack, problems=(p,)), fragments, tmp_path/"bad", repo)
