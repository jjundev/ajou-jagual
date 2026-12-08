import json
import pytest
from helpers import fragment, pack, source_file
from mpe_contract import payload_hash, validate_fragment
from mpe_render import build_explanation, check_artifacts
from mpe_source import load_source
from mpe_types import ExplainError
from mpe_widgets import expand_widgets, render_widget_html, validate_widget


def sample_widget(wid='p1-upheap'):
    return {
        'version': 1,
        'kind': 'heap-trace',
        'id': wid,
        'title': '최대 힙 삽입',
        'help': '다음을 눌러 한 단계씩 확인해요.',
        'maxSlots': 4,
        'steps': [
            {'tag': '시작', 'arr': [], 'hi': [], 'moving': None, 'msg': '빈 힙에서 시작해요.', 'key': True},
            {'tag': '15 삽입', 'arr': [15], 'hi': [1], 'moving': 1, 'msg': '15를 [1]에 넣어요.'},
            {'tag': '20 삽입', 'arr': [20, 15], 'hi': [1, 2], 'moving': 1, 'msg': '20이 15보다 커서 교환해요.', 'key': True},
        ],
    }


def test_widget_validation_and_expansion():
    spec = sample_widget()
    assert validate_widget(spec, expected_id='p1-upheap') == []
    assert validate_widget({**spec, 'maxSlots': 0})
    assert validate_widget({**spec, 'steps': [spec['steps'][0]]})

    html_block = render_widget_html(spec)
    assert 'data-widget="heap-trace"' in html_block
    assert 'data-widget-id="p1-upheap"' in html_block
    assert 'class="widget-static" hidden' in html_block
    assert 'style="' not in html_block


def test_build_and_md_with_widgets(tmp_path):
    src = source_file(tmp_path / 'repo')
    pk = load_source(src, tmp_path / 'repo')
    folder = tmp_path / 'run' / 't'
    (folder / 'widgets').mkdir(parents=True)
    spec = sample_widget()
    (folder / 'widgets' / 'p1-upheap.json').write_text(json.dumps(spec, ensure_ascii=False), encoding='utf-8')
    sub = pk.problems[0].subparts[0]
    frag = fragment(pk.problems[0]).replace(
        f'<div data-subpart="{sub}">',
        f'<div data-subpart="{sub}"><div class="widget-slot" data-widget-id="p1-upheap"></div>',
        1,
    )
    assert validate_fragment(pk.problems[0], frag) == []

    artifacts = build_explanation(pk, {'p1': frag}, tmp_path / 'stage', tmp_path / 'repo', widgets=folder / 'widgets')
    assert check_artifacts(pk, artifacts) == []
    html_text = artifacts.html.read_text(encoding='utf-8')
    md_text = artifacts.md.read_text(encoding='utf-8')
    assert 'id="explain-widget-data"' in html_text
    assert 'id="widget-player"' in html_text
    assert 'data-widget-id="p1-upheap"' in html_text
    assert '정적 스냅샷' in md_text
    assert '20이 15보다 커서 교환해요.' in md_text
    manifest = json.loads(artifacts.manifest.read_text(encoding='utf-8'))
    assert any(k.endswith('widgets/p1-upheap.json') for k in manifest['files'])


def test_widget_hash_invalidation_and_errors(tmp_path):
    pk = pack(tmp_path / 'repo/복습노트/1109/복습문제_1109_Heap.html')
    frag = fragment(pk.problems[0])
    h0 = payload_hash(pk, {'p1': frag})
    h1 = payload_hash(pk, {'p1': frag}, {'p1-upheap': sample_widget()})
    assert h0 != h1
    assert payload_hash(pk, {'p1': frag}, {}) == h0

    with pytest.raises(ExplainError, match='위젯 JSON 없음'):
        expand_widgets({'p1': '<div class="widget-slot" data-widget-id="missing"></div>'}, {})
    with pytest.raises(ExplainError, match='사용하지 않는 위젯 JSON'):
        expand_widgets({'p1': '<p>no slot</p>'}, {'p1-upheap': sample_widget()})
