import json

import pytest

import blind
import build
import check
import interaction
import tree
from concept_util import mutated_fixture, playwright_available


def test_digit_pass_with_ties_and_missing_digits():
    values = [732, 31, 409, 5, 31]
    spec = {"op": "radix_digit_pass", "arg": {"values": values, "place": 10}}
    assert tree.compute(spec, None) == "409, 5, 732, 31, 31"
    assert tree.steps(spec, None) == 5
    assert values == [732, 31, 409, 5, 31]


@pytest.mark.parametrize("values,place", [
    ([], 1), ([True], 1), ([-1], 1), ([1.5], 1), ([1], 2), ([1], 0), ([1], True),
])
def test_invalid_radix_arguments(values, place):
    with pytest.raises(ValueError):
        tree.compute({"op": "radix_digit_pass", "arg": {"values": values, "place": place}}, None)


@pytest.fixture
def radix_src(tmp_path):
    def replace(doc):
        doc["items"][2].update(
            title="한 번 분배한 배열", stem_html="<p>한 번 안정 분배한 결과를 써 보세요.</p>",
            tree=None, compute={"op": "radix_digit_pass", "arg": {"values": [31, 12, 21, 5], "place": 1}},
            hint="각 수의 일의 자리를 왼쪽부터 읽어 보세요.",
            answer={"canonical": "31, 21, 12, 5", "accepted": []},
            solution=["끝자리가 1인 두 수는 31, 21 순서를 유지해요."])
    return mutated_fixture(tmp_path, replace)


def test_radix_short_from_source_to_grading(tmp_path, radix_src):
    src = radix_src
    assert check.check(src) == []
    page = build.build(src).read_text(encoding="utf-8")
    given = "입력 배열 [31, 12, 21, 5] · 검사할 자릿값 1"
    assert given in page
    result = interaction.build_model(page, "test")["cards"]["q3"]["answer"]
    assert result["canonical"] == "31, 21, 12, 5"
    assert "31→21→12→5" in result["accepted"] and "3121125" not in result["accepted"]

    copy = tmp_path / "blind.md"
    blind.make(src, copy, {"q3"})
    card = copy.read_text(encoding="utf-8")
    assert given in card and result["canonical"] not in card
    ledger = tmp_path / "ledger.json"
    table = tmp_path / "answers.md"
    table.write_text("| q3 | 31→21→12→5 | | |", encoding="utf-8")
    blind.record(src, table, ledger, 1)
    assert not any(line.startswith("q3:") for line in blind.status(src, ledger))
    items = src / "items.json"
    doc = json.loads(items.read_text(encoding="utf-8"))
    item = doc["items"][2]
    item["answer"]["canonical"] = "5, 12, 21, 31"
    items.write_text(json.dumps(doc), encoding="utf-8")
    assert any(line.startswith("[compute] q3") for line in check.check(src))
    item["compute"]["arg"]["values"] = list(range(8))
    item["answer"]["canonical"] = ", ".join(map(str, range(8)))
    items.write_text(json.dumps(doc), encoding="utf-8")
    assert any(line.startswith("[steps] q3") for line in check.check(src))

@pytest.mark.skipif(not playwright_available(), reason="playwright·chromium 없음")
def test_radix_variant_in_browser(tmp_path, radix_src):
    import browser_check

    page = build.build(radix_src)
    result = browser_check.check(page, tmp_path / "browser.json", None, src=radix_src,
                                 serve_root=tmp_path, viewports=[(375, 812)], themes=["dark"])
    assert result["failures"] == []
