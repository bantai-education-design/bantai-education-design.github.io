"""Exercise the actual repair, publication, interlock and recovery functions together."""
import hashlib
import unittest
from execute_safe_repair import repair
from check_maintenance_interlock import check
from verify_public_sitemap import classify
from plan_safe_recovery import evaluate_recovery
from triage_public_recovery import decide

A=b'  <url><loc>https://example.org/a</loc></url>\n'
B=b'  <url><loc>https://example.org/b</loc></url>\n'
C=b'  <url><loc>https://example.org/c</loc></url>\n'
def xml(*rows):
    return b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+b''.join(rows)+b'</urlset>\n'
def observation(expected,actual):
    return {"status":classify(expected,actual),"expected_sha256":hashlib.sha256(expected).hexdigest(),"public_sha256":hashlib.sha256(actual).hexdigest()}
OK={"status":"completed","conclusion":"success"}
FAIL={"status":"completed","conclusion":"failure"}

class StageOneIntegration(unittest.TestCase):
    def test_repair_failure_stop_recovery(self):
        before=xml(A,A,B)
        self.assertEqual(check(before,before,OK),"ready")
        fixed,result=repair(before)
        self.assertEqual(result["status"],"patch_ready")
        self.assertEqual(fixed,xml(A,B))
        failed=observation(fixed,before)
        self.assertEqual(failed["status"],"public_duplicates")
        self.assertEqual(check(fixed,before,OK),"blocked_public_mismatch")
        self.assertEqual(check(fixed,before,FAIL),"blocked_previous_verification")
        self.assertEqual(evaluate_recovery(before,fixed,fixed,"confirmed_repair_regression"),(None,"blocked_recovery_health"))
        triage=decide(fixed,[failed,failed])
        self.assertEqual(triage["decision"],"hold_confirmed_public_mismatch")
        self.assertFalse(triage["production_write"])
        # Simulate delivery of the unchanged healthy source, not a production deployment.
        recovered=observation(fixed,fixed)
        self.assertEqual(decide(fixed,[failed,recovered])["decision"],"recovered")
        self.assertEqual(check(fixed,fixed,FAIL),"blocked_previous_verification")
        self.assertEqual(check(fixed,fixed,OK),"ready")
        self.assertEqual(repair(fixed)[1]["status"],"no_change")
    def test_later_updates_preserved(self):
        before=xml(A,A,B)
        fixed,_=repair(before)
        later=xml(A,B,C)
        self.assertEqual(evaluate_recovery(before,fixed,later,"confirmed_repair_regression")[1],"blocked_later_change")
        self.assertEqual(decide(later,[observation(fixed,before)]*2)["decision"],"hold_changed_or_unavailable_evidence")
        self.assertEqual(check(later,fixed,OK),"blocked_public_mismatch")
    def test_missing_evidence_never_authorizes_write(self):
        fixed=xml(A,B)
        self.assertEqual(check(fixed,fixed,None),"blocked_previous_verification")
        self.assertEqual(decide(fixed,[None,None])["decision"],"hold_missing_evidence")
        self.assertEqual(evaluate_recovery(xml(A,A,B),fixed,fixed,"unconfirmed")[1],"blocked_unconfirmed_cause")
