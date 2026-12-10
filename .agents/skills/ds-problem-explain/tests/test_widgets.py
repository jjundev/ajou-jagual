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


def test_all_five_new_widget_kinds():
    specs = [
        {
            'version': 1, 'kind': 'huffman-trace', 'id': 't-huff', 'title': '허프만', 'help': '안내',
            'steps': [
                {'tag': '시작', 'msg': '초기', 'pool': ['a:1', 'b:2'], 'poolHi': [0, 1],
                 'nodes': [{'id': 'a', 'label': 'a:1', 'x': 220, 'y': 160, 'leaf': True}], 'edges': []},
                {'tag': '합침', 'msg': '병합', 'pool': ['3'], 'poolHi': [0],
                 'nodes': [
                     {'id': 'r', 'label': '3', 'x': 300, 'y': 110, 'hi': True},
                     {'id': 'a', 'label': 'a:1', 'x': 220, 'y': 180, 'leaf': True},
                     {'id': 'b', 'label': 'b:2', 'x': 380, 'y': 180, 'leaf': True},
                 ],
                 'edges': [{'from': 'r', 'to': 'a', 'bit': '0', 'hi': True}, {'from': 'r', 'to': 'b', 'bit': '1', 'hi': True}]},
            ],
        },
        {
            'version': 1, 'kind': 'graph-trace', 'id': 't-graph', 'title': '그래프', 'help': '안내',
            'directed': True,
            'nodes': [{'id': '0', 'x': 150, 'y': 110}, {'id': '1', 'x': 450, 'y': 110}],
            'edges': [{'u': '0', 'v': '1', 'w': 5}],
            'tableCols': ['0', '1'], 'tableRows': ['dist'],
            'steps': [
                {'tag': '시작', 'msg': '0에서 시작', 'activeNodes': ['0'], 'rows': [['0', '∞']], 'rowHi': [[0]], 'aux': ['0']},
                {'tag': '갱신', 'msg': '0→1 완화', 'doneNodes': ['0'], 'activeNodes': ['1'], 'activeEdges': ['0-1'], 'rows': [['0', '5']], 'rowHi': [[1]], 'aux': ['0', '1']},
            ],
        },
        {
            'version': 1, 'kind': 'sort-trace', 'id': 't-sort', 'title': '정렬', 'help': '안내',
            'steps': [
                {'tag': '초기', 'msg': '시작', 'arr': [5, 2, 8], 'danger': [0], 'range': [0, 2], 'pointers': [{'idx': 0, 'label': 'pivot'}]},
                {'tag': '교환', 'msg': '교환', 'arr': [2, 5, 8], 'hi': [0, 1], 'done': [1], 'aux': [2, 5, 8]},
            ],
        },
        {
            'version': 1, 'kind': 'radix-trace', 'id': 't-radix', 'title': '기수', 'help': '안내',
            'steps': [
                {'tag': '시작', 'msg': '초기', 'arr': ['28', '13'], 'buckets': [[] for _ in range(10)]},
                {'tag': '1의 자리', 'msg': '분배', 'arr': ['28', '13'], 'arrHi': [0, 1],
                 'buckets': [[], [], [], ['13'], [], [], [], [], ['28'], []], 'bucketHi': [3, 8]},
            ],
        },
        {
            'version': 1, 'kind': 'hash-trace', 'id': 't-hash', 'title': '해시', 'help': '안내',
            'size': 5, 'slotsPerBucket': 1, 'mode': 'open',
            'steps': [
                {'tag': '시작', 'msg': '빈 테이블', 'table': ['', '', '', '', '']},
                {'tag': '삽입', 'msg': '7 삽입', 'curKey': '7 mod 5 = 2', 'table': ['', '', 7, '', ''], 'hi': [2], 'probe': [1]},
            ],
        },
        {
            'version': 1, 'kind': 'bst-trace', 'id': 't-bst', 'title': 'BST 삽입', 'help': '안내',
            'queue': [10, 20],
            'steps': [
                {'tag': '비교', 'msg': '20 > 10 오른쪽 이동', 'queueDone': 1, 'queueCur': 1,
                 'nodes': [
                     {'id': '10', 'label': '10', 'x': 130, 'y': 88, 'hi': True},
                     {'id': 'g20', 'label': '20', 'x': 235, 'y': 134, 'ghost': True},
                 ],
                 'edges': [{'from': '10', 'to': 'g20', 'cmp': '20 > 10', 'hi': True, 'dashed': True}]},
                {'tag': '배치', 'msg': '20을 10의 오른쪽에 삽입', 'queueDone': 2, 'queueCur': None, 'key': True,
                 'nodes': [
                     {'id': '10', 'label': '10', 'x': 130, 'y': 88},
                     {'id': '20', 'label': '20', 'x': 235, 'y': 134, 'inserted': True},
                 ],
                 'edges': [{'from': '10', 'to': '20', 'hi': True}]},
            ],
        },
    ]
    for spec in specs:
        assert validate_widget(spec, expected_id=spec['id']) == []
        rendered = render_widget_html(spec)
        assert f'data-widget="{spec["kind"]}"' in rendered
        assert 'class="widget-static" hidden' in rendered
        assert 'style="' not in rendered
        for bad in ('<text class="fig-accent"', '<text class="fig-danger"', '<text class="fig-ink"'):
            assert bad not in rendered, f'{spec["kind"]} emitted stroked text class {bad}'
    assert '<text class="fig-text-accent"' in render_widget_html(specs[1])
    assert '<text class="fig-text-danger"' in render_widget_html(specs[2])
    assert '<text class="fig-text-accent"' in render_widget_html(specs[4])
    assert '<text class="fig-text-accent"' in render_widget_html(specs[5])
    bad_bst = {**specs[5], 'steps': [{**specs[5]['steps'][0], 'edges': [{'from': '10', 'to': 'missing'}]}, specs[5]['steps'][1]]}
    assert validate_widget(bad_bst, expected_id='t-bst')

