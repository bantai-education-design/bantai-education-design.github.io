import unittest
from plan_safe_recovery import candidate
A=b'  <url><loc>https://example.org/a</loc></url>\n'
B=b'  <url><loc>https://example.org/b</loc></url>\n'
def xml(*rows):
    return b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+b''.join(rows)+b'</urlset>\n'
class RecoveryTests(unittest.TestCase):
    def test_known_repair_only(self):
        before,after=xml(A,A,B),xml(A,B)
        self.assertEqual(candidate(before,after,after,"confirmed_repair_regression"),(before,"candidate_ready"))
    def test_later_change_blocks(self):
        self.assertEqual(candidate(xml(A,A),xml(A),xml(A,B),"confirmed_repair_regression")[1],"blocked_later_change")
    def test_unproven_cause_blocks(self):
        self.assertEqual(candidate(xml(A,A),xml(A),xml(A),"different_version")[1],"blocked_unconfirmed_cause")
    def test_unrelated_change_blocks(self):
        self.assertEqual(candidate(xml(A,B),xml(A),xml(A),"confirmed_repair_regression")[1],"blocked_unrecognized_repair")
