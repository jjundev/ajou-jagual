"""Historical text hashes tolerate a checkout EOL change only."""
import hashlib
import unittest
from pathlib import Path

from _util import SCRIPTS
from historical_delivery import matches_recorded_digest


class RecordedDigestTests(unittest.TestCase):
    def test_uniform_text_checkouts_match_each_other(self):
        lf = b'first\nsecond\n'
        crlf = b'first\r\nsecond\r\n'
        for data, recorded in [(lf, crlf), (crlf, lf)]:
            with self.subTest(data=data):
                self.assertTrue(matches_recorded_digest(
                    data, hashlib.sha256(recorded).hexdigest(), Path('independent.json')
                ))

    def test_changed_content_mixed_eols_and_binary_bytes_fail(self):
        expected = hashlib.sha256(b'first\r\nsecond\r\n').hexdigest()
        for data, name in [(b'first\nchanged\n', 'proof.txt'),
                           (b'first\r\nsecond\n', 'proof.txt'),
                           (b'first\nsecond\n', 'original.pdf')]:
            with self.subTest(data=data, name=name):
                self.assertFalse(matches_recorded_digest(data, expected, Path(name)))
