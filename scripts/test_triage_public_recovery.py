import hashlib
import unittest
from triage_public_recovery import decide
VALID=b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.org/a</loc></url></urlset>'
HASH=hashlib.sha256(VALID).hexdigest()
def obs(status="different_version",public="a"*64,expected=HASH):
    return {"status":status,"public_sha256":public,"expected_sha256":expected}
class RecoveryTriageTests(unittest.TestCase):
    def check(self,observations,decision,source=VALID):
        result=decide(source,observations)
        self.assertEqual(result["decision"],decision)
        self.assertFalse(result["automatic_rollback"])
        self.assertFalse(result["production_write"])
    def test_confirmed_mismatch(self):
        self.check([obs(),obs()],"hold_confirmed_public_mismatch")
    def test_changed_public(self):
        self.check([obs(),obs(public="b"*64)],"hold_unstable_publication")
    def test_recovered(self):
        self.check([obs(),obs("verified",HASH)],"recovered")
    def test_invalid_source(self):
        self.check([obs(),obs()],"hold_invalid_source",b'<html/>')
    def test_missing(self):
        self.check([obs(),None],"hold_missing_evidence")
    def test_stale(self):
        self.check([obs(),obs(expected="c"*64)],"hold_changed_or_unavailable_evidence")
    def test_bad_hash(self):
        self.check([obs(public=""),obs()],"hold_unavailable_observation")
    def test_unclassified(self):
        self.check([obs(),obs("invalid_xml")],"hold_unclassified")
