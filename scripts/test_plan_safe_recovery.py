import unittest
from plan_safe_recovery import candidate, evaluate_recovery, validate_candidate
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

    def test_even_confirmed_rollback_cannot_reintroduce_duplicates(self):
        before,after=xml(A,A,B),xml(A,B)
        self.assertEqual(evaluate_recovery(before,after,after,"confirmed_repair_regression"),(None,"blocked_recovery_health"))
    def test_invalid_or_empty_recovery_rejected(self):
        for raw in (b'<html>error</html>',xml(),b'\xff'):
            self.assertEqual(validate_candidate(raw),"blocked_recovery_health")
    def test_valid_candidate_still_requires_full_audit(self):
        self.assertEqual(validate_candidate(xml(A,B)),"candidate_requires_full_health_audit")
    def test_unconfirmed_and_later_changes_still_block(self):
        self.assertEqual(evaluate_recovery(xml(A,A),xml(A),xml(A),"unconfirmed")[1],"blocked_unconfirmed_cause")
        self.assertEqual(evaluate_recovery(xml(A,A),xml(A),xml(A,B),"confirmed_repair_regression")[1],"blocked_later_change")
