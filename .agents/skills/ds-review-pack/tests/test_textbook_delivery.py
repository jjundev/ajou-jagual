"""Check published cards and their independently recorded textbook and lecture evidence."""
import hashlib
from html import unescape
import json
import os
from pathlib import Path
import re
import subprocess
import unittest

from _util import REPO
from check_html import parse_html
from explanation_delivery_checks import check_preserved
from historical_delivery import blob, matches_recorded_digest, snapshot_matches
from lecture_sources import validate_lecture_source
from pack_layout import current_path, current_digest
from review_audit import POLICY_VERSION
from review_inventory import card_content
from review_source import read_review, review_paths
from textbook import TextbookCatalog
from textbook_blocks import render_question
from update_review import extract_cards

ROOT = Path(os.environ.get('DS_REVIEW_DELIVERY_ROOT', REPO))
DATES = ('0907', '0914', '0917', '0921', '0928', '1001', '1005', '1008', '1012', '1015')
RETROFIT_REVISION = '1be9339869f2702089459b52fa10e3beee423f68'
SCOPE_PAGES = {'ch05-q01':14, 'ch01-q09':28, 'ch03-q08':11, 'ch03-q09':11,
               'ch03-q10':12, 'ch03-q11':12, 'ch06-q03':21, 'ch06-q04':29,
               'ch06-q07':29, 'ch06-q10':29, 'ch04-q01':11, 'ch04-q11':21}
# The three 1015 cards name their lesson concept in prose rather than quoting its heading.
AUTHORED_TOPICS = {'ch05-q08': 'front·rear', 'ch05-q09': 'FIFO', 'ch05-q11': '덱'}
COMPLETE_PROGRAMS = {'textbook-ch03-q04', 'textbook-ch03-q12', 'textbook-ch06-q10'}


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


class DeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deliveries = []
        for date in DATES:
            root = ROOT / '복습노트' / date
            pack = root / '.pack/자료_복습팩'
            selection, manifest, validation = (load(pack / (key + '.json'))
                                               for key in ('selection', 'manifest', 'validation'))
            source, = review_paths(root)
            cards = extract_cards(read_review(source))
            cls.deliveries.append((date, selection, manifest, validation, cards))
        package = REPO / '교과서'
        chapters = [load(p) for p in package.glob('*.json')]
        cls.catalog = TextbookCatalog(package, **{
            key: {entry['id']: entry for chapter in chapters for entry in chapter.get(key, [])}
            for key in ('questions', 'chapters', 'sources', 'assets')
        })

    def test_selection_contract_and_evidence(self):
        used = set()
        for date, selection, manifest, validation, cards in self.deliveries:
            with self.subTest(date=date):
                if selection['mode'] == 'retrofit':
                    self.check_retrofit(date, selection, manifest, validation, cards, used)
                    continue
                self.assertEqual(selection['mode'], 'revision')
                self.assertEqual(selection['policy_version'], POLICY_VERSION)
                self.assertTrue(selection['coverage'])
                self.assertTrue(selection['replacements'])
                self.assertEqual(validation['counts']['total'], len(cards))
                self.assertEqual([q['id'] for q in selection['selected']], [c['id'] for c in cards])
                root = ROOT / '복습노트' / date
                note, = root.glob('정리노트*.html')
                anchors = parse_html(note.read_text(encoding='utf-8')).containers
                sources = {q['source'] for q in selection['selected']}
                for q in selection['selected']:
                    self.assertIn(q['anchor'], anchors)
                    self.assertTrue(q['answer'])
                    self.assertEqual(q['verification']['result'], 'pass')
                    self.assertTrue(q['verification']['evidence'])
                    self.assertTrue(q['evidence'])
                    self.assertLessEqual(set(q['prerequisites']), sources)
                    for ev in q['evidence']:
                        path = ROOT / ev['path']
                        self.assertTrue(matches_recorded_digest(path.read_bytes(), ev['sha256'], path), path)
                    if q.get('source_kind') == 'lecture-code':
                        self.assertEqual(validate_lecture_source(ROOT, q, manifest['sessions']), [])

    def test_current_card_order_sources_and_textbook_answers(self):
        seen = set()
        for date, selection, manifest, _, cards in self.deliveries:
            with self.subTest(date=date):
                expected = [(q['id'], q['source']) for q in manifest['problems']]
                self.assertEqual([(c['id'], c['source']) for c in cards], expected)
                self.assertEqual(len({c['id'] for c in cards}), len(cards))
                by_id = {c['id']: c for c in cards}
                topics = {t['id']: t['title'] for sec in manifest['sections'] for t in sec['topics']}
                anchors = {p['id']: p['anchor'] for p in manifest['problems']}
                for q in selection['selected']:
                    card = by_id[q['id']]
                    self.assertEqual(q['source'], card['source'])
                    if not q['source'].startswith('textbook-'):
                        continue
                    self.assertNotIn(q['source'], seen)
                    seen.add(q['source'])
                    qid = q['source'].removeprefix('textbook-')
                    self.assertIsNone(self.catalog.questions[qid]['answer'])
                    _, original = card_content(card['raw'])
                    self.assertIn(render_question(self.catalog, qid, prefix=q['id'], normalize_labels=False), original)
                    answer = re.search(r'<p class="answer">(.*?)</p>', card['raw'], re.S)
                    self.assertIsNotNone(answer)
                    self.assertIn(q['answer'], unescape(re.sub(r'<[^>]*>', '', answer[1])))
                    connection = re.search(r'<li>(수업과의 연결:.*?)</li>', card['raw'], re.S)
                    self.assertIsNotNone(connection)
                    topic = AUTHORED_TOPICS.get(qid, topics[anchors[q['id']]])
                    self.assertIn(date, unescape(connection[1]))
                    self.assertIn(topic, unescape(connection[1]))
        self.assertTrue(seen)

    def test_displayed_complete_c_programs_compile(self):
        compiled = set()
        for date, _, _, _, cards in self.deliveries:
            for card in cards:
                if card['source'] not in COMPLETE_PROGRAMS:
                    continue
                with self.subTest(date=date, source=card['source']):
                    solution = card['raw'].split('<details class="solution">', 1)[1]
                    code, = re.findall(r'<pre><code[^>]*>(.*?)</code></pre>', solution, re.S)
                    result = subprocess.run(
                        ['cc', '-std=c11', '-Wall', '-Wextra', '-Werror', '-x', 'c', '-fsyntax-only', '-'],
                        input=unescape(code), text=True, capture_output=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    compiled.add(card['source'])
        self.assertEqual(compiled, COMPLETE_PROGRAMS)

    def test_original_retrofit_delivery(self):
        # The first release contains nine retrofit packs. 1015 was authored later.
        used = set()
        for date in DATES[:-1]:
            with self.subTest(date=date):
                root = f'복습노트/{date}'
                selection, manifest, validation = (
                    json.loads(blob(REPO, RETROFIT_REVISION, f'{root}/자료_복습팩/{name}.json'))
                    for name in ('selection', 'manifest', 'validation')
                )
                html = blob(REPO, RETROFIT_REVISION, f'{root}/복습문제_{date}_{manifest["slug"]}.html')
                cards = extract_cards(html.decode('utf-8').replace('\r\n', '\n'))
                self.check_retrofit(date, selection, manifest, validation, cards, used,
                                    revision=RETROFIT_REVISION)

    def check_retrofit(self, date, selection, manifest, validation, cards, used, revision=None):
        self.assertEqual(selection['mode'], 'retrofit')
        selected = selection['selected']
        counts = validation['counts']
        self.assertTrue(4 <= len(selected) <= 8 or validation['unresolved'])
        self.assertEqual(counts['added'], len(selected))
        self.assertEqual(counts['existing'] + counts['added'], counts['total'])
        self.assertEqual(counts['total'], len(cards))
        self.assertEqual([c['id'] for c in cards], [p['id'] for p in manifest['problems']])
        by_id = {c['id']: c for c in cards}
        problems = {q['id']: q for q in manifest['problems']}
        titles = {t['id']: t['title'] for section in manifest['sections'] for t in section['topics']}
        sources = {q['source'] for q in selected}
        for q in selected:
            source = q['source']
            self.assertNotIn(source, used)
            used.add(source)
            card = by_id[q['id']]
            original = self.catalog.questions[q['original_id']]
            self.assertEqual(source, 'textbook-' + original['id'])
            self.assertEqual(card['source'], source)
            self.assertTrue(q['answer'])
            self.assertIsNone(original['answer'])
            self.assertEqual(q['verification']['result'], 'pass')
            self.assertLessEqual(set(q['prerequisites']), sources)
            self.assertEqual(q['provenance']['payload_sha256'], original['review']['payload_sha256'])
            self.assertEqual(q['provenance']['source_refs'], original['source_refs'])
            self.assertTrue(q['evidence'])
            for ev in q['evidence']:
                path = REPO / ev['path']
                if revision:
                    self.assertTrue(snapshot_matches(REPO, revision, ev['path'], ev['sha256']), path)
                else:
                    self.assertTrue(matches_recorded_digest(current_path(path).read_bytes(),
                                                            current_digest(path, ev['sha256']), path), path)
            if original['id'] in SCOPE_PAGES:
                pdf, = (ev for ev in q['evidence'] if ev['path'].endswith('.pdf'))
                self.assertEqual(pdf['locator'], f"PDF page {SCOPE_PAGES[original['id']]}")
            connection = re.search(r'<li>(수업과의 연결:.*?)</li>', card['raw'], re.S)
            self.assertIsNotNone(connection)
            self.assertIn(titles[problems[q['id']]['anchor']], unescape(connection[1]))
        for old in validation['preserved']['cards']:
            self.assertEqual(hashlib.sha256(by_id[old['id']]['raw'].encode()).hexdigest(), old['sha256'])
        for name, digest in validation['preserved']['files'].items():
            if revision:
                self.assertTrue(snapshot_matches(REPO, revision, name, digest), name)
            else:
                report = ROOT / 'docs/verify/2026-10-13-ds-code-blocks.json'
                self.assertEqual(check_preserved(ROOT, name, digest, load(report) if report.exists() else None), [])
