import tempfile
from pathlib import Path
from _util import REPO
from review_source import review_paths
from pdf_cards import read_pack,to_payload
from pdf_types import PageSlice
from pdf_render import load_template

def payload(date,pid,mode,tmp):
 pack=read_pack(review_paths(REPO/'복습노트'/date)[0])
 c=next(c for c in pack.cards if c.id==pid)
 return to_payload(pack,mode,(PageSlice(c.id,c.id,1,c.problem,c.solution,True,True),),Path(tmp))['problems'][0]

def test_mock_tables_only_in_problem_workspace(tmp_path):
    from dataclasses import replace
    pack = read_pack(review_paths(REPO/'기말고사대비/v5')[0])
    pages = tuple(PageSlice(c.id, c.id, 1, c.problem, c.solution, True, True) for c in pack.cards)
    for slug in (pack.slug, 'FinalMockV99'):
        data = to_payload(replace(pack, slug=slug), 'problems', pages, tmp_path)
        sheets = {p['id']: p['workspace_html'] for p in data['problems'] if p['workspace_html']}
        assert set(sheets) == {'p3', 'p4', 'p5', 'p9', 'p10'}
        for p in data['problems']:
            panel = ''.join(p['html'].values())
            assert '<table' not in panel and '칸 6개짜리 표' not in panel
        assert sheets['p3'].count('<table') == 2 and 'distance' in sheets['p3']
        assert sheets['p4'].count('<td></td>') == 7 * 6
        assert sheets['p5'].count('<td></td>') == 11
        assert sheets['p9'].count('<td></td>') == 2
        assert sheets['p10'].count('<td></td>') == 6 * 10
    answers = to_payload(pack, 'answers', pages, tmp_path)['problems']
    assert all(not p['workspace_html'] for p in answers)
    assert answers[2]['html']['ask'].count('<table') == 2


def test_code_has_own_section_preserving_lines():
 with tempfile.TemporaryDirectory() as tmp:
  p=payload('1005','p4','problems',tmp)
  assert '<pre>' in p['html']['code']
  assert '<pre>' not in p['html']['ask']
  pack=read_pack(review_paths(REPO/'복습노트/1005')[0])
  assert p['html']['code'] == ''.join(b.html for b in pack.cards[3].problem if b.kind=='code')

def test_fill_tables_use_center_only_on_questions():
 with tempfile.TemporaryDirectory() as tmp:
  from dataclasses import replace
  pack=read_pack(review_paths(REPO/'복습노트/1012')[0])
  original=next(c for c in pack.cards if c.source=='2018-mid-c024-q9')
  for source in ('2018-mid-c024-q9','2017-mid-c050-q6'):
   c=replace(original,id='p99',source=source)
   reordered=replace(pack,cards=(c,))
   page=(PageSlice(c.id,c.id,1,c.problem,c.solution,True,True),)
   q=to_payload(reordered,'problems',page,Path(tmp))['problems'][0]
   a=to_payload(reordered,'answers',page,Path(tmp))['problems'][0]
   assert '<table>' in q['workspace_html'] and '<table>' not in q['html']['ask']
   assert '<table>' in a['html']['ask'] and not a['workspace_html']
  c=replace(original,id='p2',source='unrelated-source')
  unrelated=replace(pack,cards=(c,))
  q=to_payload(unrelated,'problems',(PageSlice(c.id,c.id,1,c.problem,c.solution,True,True),),Path(tmp))['problems'][0]
  assert not q['workspace_html'] and '<table>' in q['html']['ask']


def test_extension_before_fit_and_empty_conditions_guard():
 for mode in ('problems','answers'):
  t=load_template(mode)
  assert 'if (p.html.conditions' in t
  assert "block('코드'" in t
  assert 'p.workspace_html' in t if mode=='problems' else True

def test_browser_table_placement_and_condition_visibility():
 from pdf_render import probe
 with tempfile.TemporaryDirectory() as tmp:
  for mode in ('problems','answers'):
   p=payload('1012','p2',mode,tmp)
   data={'meta':{'mode':mode,'title':'Test','chapter':'DS'},'problems':[p]}
   result=probe(data,mode,'video-16x9',Path(tmp)/mode)
   assert not result.errors and not result.overflow
   g=result.geometry['p2'];panel=next(r for r in g['regions'] if r['cls']=='panel')
   table=next(r for r in g['regions'] if r['tag']=='TABLE')
   assert table['x'] > panel['x']+panel['w'] if mode=='problems' else table['x'] < panel['x']+panel['w']
   assert '조건' not in g['labels']
   p['html']['conditions']='<p>n = 3</p>'
   result=probe(data,mode,'video-16x9',Path(tmp)/(mode+'-conditions'))
   assert '조건' in result.geometry['p2']['labels']

def test_layout_extension_hash_gate():
 import pytest
 from pdf_ds_layout import extension_hash,check_extension
 from pdf_types import PdfError
 check_extension({'layout_extension_sha256':extension_hash()})
 with pytest.raises(PdfError,match='extension changed'):
  check_extension({'layout_extension_sha256':'old'})

def test_ds_labeled_li_has_zero_left_padding():
 for mode in ('problems','answers'):
  t=load_template(mode)
  assert '.prose .ds-labeled > li { padding-left: 0; }' in t

def test_panel_table_spacing_alignment_and_blank_nowrap():
 for mode in ('problems','answers'):
  t=load_template(mode)
  assert '.panel table { margin: 2.5mm 0; }' in t
  assert '.panel th, .panel td { border: 1px solid #888; padding: 1.4mm 2mm; height: auto; text-align: center; }' in t
  assert '.ask-box p + p { margin-top: 1.8mm; }' in t
  assert '.ds-blank { white-space: nowrap; }' in t

def test_check_stage_rejects_duplicate_indexing_and_circled_numbers(tmp_path):
 import json
 from review_pdf import build_pack, check_stage
 # 1) Duplicate indexing on any build (e.g., manual "1. (A)" inside paragraph)
 dup_src=tmp_path/'dup'/'복습문제_1029_Dup.html'
 dup_src.parent.mkdir()
 dup_src.write_text(
  '<article class="card" id="p1"><h3>P1. Dup</h3>'
  '<div class="problem"><p>1. (A) 중복 번호 항목</p></div>'
  '<details class="solution"><summary>S</summary><p class="answer">A</p></details></article>',
  encoding='utf-8',
 )
 dup_run=tmp_path/'dup_run'
 build_pack(dup_src,dup_run)
 dup_errors=check_stage(dup_run)
 assert any('duplicate indexing' in e for e in dup_errors), dup_errors

 # 2) Circled numbers rejected for range >= 1029
 circ_src=tmp_path/'circ'/'복습문제_1029_Circ.html'
 circ_src.parent.mkdir()
 circ_src.write_text(
  '<article class="card" id="p1"><h3>P1. Circ</h3>'
  '<div class="problem"><p>① 원문자 항목</p></div>'
  '<details class="solution"><summary>S</summary><p class="answer">A</p></details></article>',
  encoding='utf-8',
 )
 circ_run=tmp_path/'circ_run'
 build_pack(circ_src,circ_run)
 circ_errors=check_stage(circ_run)
 assert any('circled number' in e for e in circ_errors), circ_errors

 # 3) Legacy range < 1029 with circled numbers is still allowed
 leg_src=tmp_path/'leg'/'복습문제_0907_Legacy.html'
 leg_src.parent.mkdir()
 leg_src.write_text(
  '<article class="card" id="p1"><h3>P1. Legacy</h3>'
  '<div class="problem"><p>① 레거시 항목</p></div>'
  '<details class="solution"><summary>S</summary><p class="answer">A</p></details></article>',
  encoding='utf-8',
 )
 leg_run=tmp_path/'leg_run'
 build_pack(leg_src,leg_run)
 assert check_stage(leg_run) == []
