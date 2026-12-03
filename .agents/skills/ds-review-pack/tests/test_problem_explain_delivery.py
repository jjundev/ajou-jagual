import hashlib,json
from pathlib import Path
import pytest
from _util import REPO
from explanation_delivery_checks import check_pack,check_preserved,latest_delivery_report
from pack_layout import current_path,current_digest

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
@pytest.fixture
def delivery(tmp_path):
 d=tmp_path/'복습노트/1012';d.mkdir(parents=True)
 src=d/'복습문제_1012_Queue.html';src.write_text(''.join(f'<article class="card" id="p{i}" data-source="test-{i}"><h3>Q{i}</h3><div class="problem">Question</div></article>' for i in range(1,13)))
 stem='문제설명_1012_Queue';html=d/(stem+'.html');md=d/(stem+'.md');html.write_text('new');md.write_text('new md')
 data=d/('자료_'+stem);data.mkdir();manifest=data/'manifest.json';validation=data/'validation.json'
 files={html.name:digest(html),md.name:digest(md)}
 m={'source':str(src),'source_sha256':digest(src),'problems':[{'id':f'p{i}','subparts':['main']} for i in range(1,13)],'files':files,'input_hash':'abc'}
 manifest.write_text(json.dumps(m));v={'input_hash':'abc','artifact_hashes':{**files,manifest.relative_to(d).as_posix():digest(manifest)}}
 for kind in ('source_visual','content','independent','browser'):
  v[kind]={'status':'pass','reviewer':'fixture','evidence':'fixture'}
  if kind in ('content','independent'):v[kind]['items']={f'p{i}:main':{'status':'pass','reviewer':'fixture','evidence':'fixture','method':'exact','conclusion':'fixture'} for i in range(1,13)}
 validation.write_text(json.dumps(v));item={'date':'1012','slug':'Queue','source':src.relative_to(tmp_path).as_posix(),'source_sha256':digest(src),'problem_ids':[f'p{i}' for i in range(1,13)],'status':'published','html':html.relative_to(tmp_path).as_posix(),'md':md.relative_to(tmp_path).as_posix(),'manifest':manifest.relative_to(tmp_path).as_posix(),'validation':validation.relative_to(tmp_path).as_posix(),'protected_files':{src.relative_to(tmp_path).as_posix():digest(src)},'replacements':{}}
 return tmp_path,item,m,v

def test_current_source_and_all_problem_ids_required(delivery):
 r,i,m,v=delivery;assert check_pack(r,i)==[]
 i['problem_ids']=i['problem_ids'][:8];assert check_pack(r,i)
 i['problem_ids']=[f'p{n}' for n in range(1,13)];i['source_sha256']='old';assert check_pack(r,i)
 m['problems']=m['problems'][:8];(r/i['manifest']).write_text(json.dumps(m));assert check_pack(r,i)

def test_republished_in_pack_layout_accepted(delivery):
 # A later publish writes manifest keys under .pack/; the report still names the pre-.pack paths.
 r,i,m,v=delivery;d=r/'복습노트/1012';pack=d/'.pack';pack.mkdir()
 (d/'문제설명_1012_Queue.md').rename(pack/'문제설명_1012_Queue.md');(d/'자료_문제설명_1012_Queue').rename(pack/'자료_문제설명_1012_Queue')
 manifest=pack/'자료_문제설명_1012_Queue/manifest.json'
 m['files']={'문제설명_1012_Queue.html':digest(d/'문제설명_1012_Queue.html'),'.pack/문제설명_1012_Queue.md':digest(pack/'문제설명_1012_Queue.md')}
 manifest.write_text(json.dumps(m));v['artifact_hashes']={**m['files'],'.pack/자료_문제설명_1012_Queue/manifest.json':digest(manifest)}
 (pack/'자료_문제설명_1012_Queue/validation.json').write_text(json.dumps(v))
 assert check_pack(r,i)==[]
 v['artifact_hashes']['.pack/문제설명_1012_Queue.md']='0'*64;(pack/'자료_문제설명_1012_Queue/validation.json').write_text(json.dumps(v))
 assert 'artifact hash set differs' in check_pack(r,i)

@pytest.mark.parametrize('status',['not_run','fail','disputed'])
def test_unreviewed_delivery_rejected(delivery,status):
 r,i,m,v=delivery;v['independent']['items']['p12:main']['status']=status;(r/i['validation']).write_text(json.dumps(v));assert check_pack(r,i)

def replacement(r,i,path,before,backup=True):
 backup_dir=r/'backups';backup_dir.mkdir(exist_ok=True);i['backup']=str(backup_dir)
 (backup_dir/('0-'+Path(path).name)).write_bytes(b'old')
 i['replacements'][path]={'before_sha256':before,'after_sha256':digest(r/path),'backup_sha256':before if backup else None}

def test_exact_explanation_ownership_only(delivery):
 r,i,m,v=delivery;old=hashlib.sha256(b'old').hexdigest()
 for name in ('정리노트_1012_Queue.html','자료_복습팩/validation.json'):
  p=r/'복습노트/1012'/name;p.parent.mkdir(exist_ok=True);p.write_text('new');rel=p.relative_to(r).as_posix();replacement(r,i,rel,old);assert check_preserved(r,rel,old,{'packs':[i]})

def test_unrecorded_or_unbacked_change_rejected(delivery):
 r,i,m,v=delivery;old=hashlib.sha256(b'old').hexdigest();rel=i['html'];assert check_preserved(r,rel,old,{'packs':[i]})
 replacement(r,i,rel,old,False);assert check_preserved(r,rel,old,{'packs':[i]})
 replacement(r,i,rel,'wrong');assert check_preserved(r,rel,old,{'packs':[i]})

def test_historical_record_survives_valid_replacement(delivery):
 r,i,m,v=delivery;old=hashlib.sha256(b'old').hexdigest();history=r/'historical.json';history.write_text(json.dumps({i['html']:old}));before=history.read_bytes();replacement(r,i,i['html'],old)
 assert check_preserved(r,i['html'],old,{'packs':[i]})==[];assert history.read_bytes()==before
 assert check_preserved(r,i['source'],i['source_sha256'],None)==[]

def test_real_delivery():
 report=REPO/'docs/verify/2026-10-17-exam-restore.json'
 from historical_delivery import snapshot_matches, RESTORE_REVISION
 assert snapshot_matches(REPO, RESTORE_REVISION, report.relative_to(REPO).as_posix(), digest(report))
 history=json.loads(report.read_text())
 assert history['policy_version']=='review-questions-2026-10-17'
 assert len(history['packs'])==10 and sum(len(p['problem_ids']) for p in history['packs'])==71

def test_forged_backup_digest_does_not_replace_backup_bytes(delivery):
 r,i,m,v=delivery;old=hashlib.sha256(b'old').hexdigest();replacement(r,i,i['html'],old)
 (Path(i['backup'])/('0-'+Path(i['html']).name)).write_bytes(b'not old')
 assert check_preserved(r,i['html'],old,{'packs':[i]})

def test_summary_retry_render_code_characters_once():
 from html import unescape
 import re
 from update_review import Spans

 # Parse every current explanation. Both kinds of region must exercise real C
 # operators, while individual authors remain free to change examples or wording.
 operator_sections=set()
 for fragment in (REPO/'복습노트').glob('*/.pack/자료_문제설명_*/fragments/p*.html'):
  raw=fragment.read_text(encoding='utf-8')
  regions=set()
  for tag,attrs,start,end in Spans(raw).spans:
   if attrs.get('data-explanation')=='retry':
    section='retry'
   elif 'sum' in attrs.get('class','').split():
    section='sum'
   else:
    continue
   rendered=unescape(re.sub(r'<[^>]+>','',raw[start:end]))
   assert not re.search(r'&(?:lt|gt|#(?:60|62|x3[ce]));',rendered,re.I),(fragment,section)
   if re.search(r'\w+\s*->\s*\w+|[<>]=',rendered):
    operator_sections.add(section)
   regions.add(section)
  assert regions=={'retry','sum'},fragment
 assert operator_sections=={'retry','sum'}

def test_frozen_manifest_source_is_portable_with_repo_relative_identity(delivery):
 r,i,m,v=delivery
 m['repo']='/old/course-checkout';m['source']=str(Path(m['repo'])/i['source'])
 (r/i['manifest']).write_text(json.dumps(m))
 v['artifact_hashes'][i['manifest'].split('복습노트/1012/')[1]]=digest(r/i['manifest'])
 (r/i['validation']).write_text(json.dumps(v))
 assert check_pack(r,i)==[]

def test_latest_delivery_report_preferred(tmp_path):
 from explanation_delivery_checks import latest_delivery_report
 folder=tmp_path/'docs/verify';folder.mkdir(parents=True)
 old=folder/'2026-10-12-ds-review-pack-explain.json';new=folder/'2026-10-13-ds-review-pack-explain.json'
 old.write_text('{}');new.write_text('{}')
 assert latest_delivery_report(tmp_path)==new


def test_all_code_block_deliveries_current():
 from review_inventory import collect_reviews
 from explanation_delivery_checks import current_item
 items=[current_item(REPO,row) for row in collect_reviews(REPO)]
 assert {p['html'] for p in items}=={p.relative_to(REPO).as_posix() for p in (REPO/'복습노트').glob('*/문제설명_*.html')}
 for item in items:
  assert check_pack(REPO,item,allow_published_revision=True)==[],item['date']

def test_source_relocation_requires_matching_relative_path_and_digest(delivery):
 r,i,m,v=delivery
 m['source']='/previous/checkout/'+i['source']
 path=r/i['manifest'];path.write_text(json.dumps(m));v['artifact_hashes'][path.relative_to((r/i['source']).parent).as_posix()]=digest(path);(r/i['validation']).write_text(json.dumps(v))
 assert check_pack(r,i)==[]
 m['source']='/previous/checkout/another.html';path.write_text(json.dumps(m))
 assert check_pack(r,i)


def test_durable_backup_requires_real_bytes(delivery):
 r,i,m,v=delivery;rel=i['html'];old=hashlib.sha256(b'old').hexdigest()
 saved=r/'saved/0-previous.html';saved.parent.mkdir();saved.write_bytes(b'old')
 i['replacements'][rel]={'before_sha256':old,'after_sha256':digest(r/rel),'backup_sha256':old,'backup_file':saved.relative_to(r).as_posix()}
 assert check_preserved(r,rel,old,{'packs':[i]})==[]
 saved.write_bytes(b'forged');assert check_preserved(r,rel,old,{'packs':[i]})


def test_history_chain_requires_every_saved_predecessor(delivery):
 r,i,m,v=delivery;rel=i['html'];old=hashlib.sha256(b'old').hexdigest();middle=hashlib.sha256(b'middle').hexdigest()
 for name,data in [('old',b'old'),('middle',b'middle')]:
  (r/name).write_bytes(data)
 i['replacement_history']={rel:[{'before_sha256':old,'after_sha256':middle,'backup_sha256':old,'backup_file':'old'}]}
 i['replacements'][rel]={'before_sha256':middle,'after_sha256':digest(r/rel),'backup_sha256':middle,'backup_file':'middle'}
 assert check_preserved(r,rel,old,{'packs':[i]})==[]
 (r/'middle').unlink();assert check_preserved(r,rel,old,{'packs':[i]})


def test_replay_uses_published_inputs_without_original_run(tmp_path):
 import subprocess,sys
 runner=REPO/'docs/verify/rerun-review-overhaul.py' if (REPO/'docs/verify/2026-10-17-review-question-overhaul.json').exists() else REPO/'docs/verify/rerun-ds-code-blocks.py'
 assert runner.is_file()
 result=subprocess.run([sys.executable,str(runner),'--repo',str(REPO),'--kind','independent','--output',str(tmp_path/'replay')],text=True,capture_output=True)
 assert result.returncode==0,result.stdout+result.stderr
 summary=json.loads((tmp_path/'replay/summary.json').read_text())
 from review_inventory import collect_reviews
 rows=collect_reviews(REPO)
 assert summary['question_count']==sum(len(row['cards']) for row in rows)
 assert summary['pack_count']==len(rows)
 assert summary['input_location']=='published sources and fragments'


def test_saved_verification_rejects_zero_question_inputs(tmp_path):
 import subprocess,sys,shutil
 source=REPO/'docs/verify/rerun-review-overhaul.py' if (REPO/'docs/verify/2026-10-17-review-question-overhaul.json').exists() else REPO/'복습노트/0907/.pack/자료_문제설명_0907_Intro_DS_Algorithms/evidence/verify-code-blocks.py'
 copied=tmp_path/'verify-code-blocks.py';shutil.copy2(source,copied)
 result=subprocess.run([sys.executable,str(copied)],text=True,capture_output=True)
 assert result.returncode!=0
 assert 'zero question inputs' in result.stdout+result.stderr


def test_replay_rejects_empty_published_question_set(tmp_path):
 import subprocess,sys
 report=tmp_path/'repo/docs/verify/2026-10-13-ds-code-blocks.json'
 report.parent.mkdir(parents=True);report.write_text(json.dumps({'packs':[]}))
 result=subprocess.run([sys.executable,str(REPO/'docs/verify/rerun-ds-code-blocks.py'),'--repo',str(tmp_path/'repo'),'--kind','independent','--output',str(tmp_path/'output')],text=True,capture_output=True)
 assert result.returncode!=0
 assert 'zero question inputs' in result.stdout+result.stderr
 assert not (tmp_path/'output/summary.json').exists()


def test_archived_source_requires_its_actual_content_digest(delivery):
    from review_source import archive_review

    root, item, manifest, validation = delivery
    source = root / item["source"]
    archive = archive_review(source)
    source.unlink()
    item["source"] = archive.relative_to(root).as_posix()
    item["source_sha256"] = manifest["source_sha256"] = digest(archive)
    item["protected_files"] = {item["source"]: digest(archive)}
    manifest_path = root / item["manifest"]
    manifest_path.write_text(json.dumps(manifest))
    key = manifest_path.relative_to(source.parent).as_posix()
    validation["artifact_hashes"][key] = digest(manifest_path)
    (root / item["validation"]).write_text(json.dumps(validation))
    assert check_pack(root, item) == []

    # Retain every card ID and the archive's recorded historical HTML hash.
    data = json.loads(archive.read_text())
    data["sections"][0] = data["sections"][0].replace("Question", "Altered question")
    archive.write_text(json.dumps(data))
    assert "current source differs" in check_pack(root, item, allow_published_revision=True)


def test_question_revision_rejects_missing_or_tampered_derivative(tmp_path, monkeypatch):
    import shutil
    import explanation_delivery_checks as checks
    from review_inventory import collect_reviews

    item = checks.current_item(REPO, next(row for row in collect_reviews(REPO) if row["range"] == "1005"))
    manifest = json.loads((REPO / item["manifest"]).read_text())
    revision = manifest["question_revision"]
    record = json.loads((REPO / revision["record"]).read_text())
    for name in [*record["files"], item["validation"], revision["record"]]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / name, target)
    # Reuse the repository's immutable Git objects while editing only temporary artifacts.
    lookup = checks.snapshot_matches
    monkeypatch.setattr(checks, "snapshot_matches", lambda root, *args: lookup(REPO, *args))
    assert checks.corrected_binding(tmp_path, item, revision)
    pdf = next(name for name in record["files"] if name.endswith("-답안.pdf"))
    (tmp_path / pdf).write_bytes(b"changed")
    with pytest.raises(ValueError, match="question correction differs"):
        checks.corrected_binding(tmp_path, item, revision)
    del record["files"][pdf]
    (tmp_path / revision["record"]).write_text(json.dumps(record))
    with pytest.raises(ValueError, match="incomplete question correction"):
        checks.corrected_binding(tmp_path, item, revision)


def test_selection_proof_requires_a_reference_and_source_bytes(tmp_path):
    from explanation_delivery_checks import verify_selection_proofs

    selection = tmp_path / 'selection.json'
    evidence = tmp_path / 'statement.txt'
    evidence.write_text('fixture chapter')
    (tmp_path / 'answers.py').write_text('assert 2 + 2 == 4')
    question = {'id': 'p1', 'answer': '4',
                'verification': {'result': 'pass', 'method': 'python', 'reference': 'answers.py'},
                'evidence': {'path': evidence.name, 'locator': 'chapter 1', 'sha256': digest(evidence)}}
    verify_selection_proofs(tmp_path, selection, [question])
    del question['verification']['reference']
    with pytest.raises(ValueError, match='incomplete selection proof'):
        verify_selection_proofs(tmp_path, selection, [question])
    question['verification']['reference'] = 'answers.py'
    evidence.write_text('changed source')
    with pytest.raises(ValueError, match='selection evidence changed'):
        verify_selection_proofs(tmp_path, selection, [question])


def test_verified_question_can_extend_published_selection(tmp_path, monkeypatch):
    import subprocess
    import explanation_delivery_checks as checks

    folder = tmp_path / '복습노트/1210/.pack/자료_복습팩'
    folder.mkdir(parents=True)
    selection = folder / 'selection.json'
    solver = folder / 'answers.py'
    saved = folder / 'independent.py'
    source = tmp_path / 'prior.txt'
    source.write_text("prior evidence")
    solver.write_text("assert 2 + 2 == 4")
    saved.write_text("assert 3 + 3 == 6")
    old = {'id': 'p1', 'answer': '4', 'verification': {
        'result': 'pass', 'method': 'python', 'reference': 'answers.py + independent.py'},
        'evidence': {'path': source.name, 'locator': 'exercise 1'}}
    selection.write_text(json.dumps({'selected': [old]}))

    def git(*args):
        return subprocess.check_output(['git', '-c', 'user.name=test', '-c', 'user.email=test@localhost',
                                        *args], cwd=tmp_path, text=True).strip()

    git('init', '-q')
    git('add', '.')
    git('commit', '-qm', 'published')
    monkeypatch.setattr(checks, 'PUBLISHED_REVISION', git('rev-parse', 'HEAD'))
    new = {'id': 'p2', 'answer': '6', 'verification': {
        'result': 'pass', 'method': 'python', 'reference': 'p2.py'},
        'evidence': {'path': source.name, 'locator': 'exercise 2', 'sha256': digest(source)}}
    (folder / 'p2.py').write_text('assert 2 * 3 == 6')
    selection.write_text(json.dumps({'selected': [old, new]}))
    checks.verify_selection_proofs(tmp_path, selection, [old, new])
    saved.unlink()
    with pytest.raises(ValueError, match='published selection proof changed'):
        checks.verify_selection_proofs(tmp_path, selection, [old, new])
    git('restore', '.')
    source.unlink()
    with pytest.raises(ValueError, match='selection evidence changed'):
        checks.verify_selection_proofs(tmp_path, selection, [old])
