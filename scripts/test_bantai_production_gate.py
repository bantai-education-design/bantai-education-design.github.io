import hashlib
import tempfile
import unittest
from pathlib import Path
from bantai_production_gate import inspect, GATES

class ProductionGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.path = self.root / "approved.txt"
        self.path.write_bytes(b"approved")
        self.record = dict(objective="fixture", approved_spec="spec-v1", revision="rev1",
            producer="builder", reviewer="reviewer", next_action="human approval",
            instruction_conflicts=[], tasks=[dict(id="t1", status="completed", evidence="fixture evidence")],
            incidents=[dict(id="i1", status="PASS", regression_evidence="fixture test")],
            gates={k: dict(status="PASS", evidence="fixture evidence") for k in GATES},
            protected_assets=[dict(path="approved.txt", approval="fixture approval",
                sha256=hashlib.sha256(b"approved").hexdigest())])

    def test_valid(self):
        self.assertEqual(inspect(self.root, self.record), [])

    def test_replaced_asset(self):
        self.path.write_bytes(b"placeholder")
        self.assertIn("asset changed: approved.txt", inspect(self.root, self.record))

    def test_missing_asset(self):
        self.path.unlink()
        self.assertIn("missing asset: approved.txt", inspect(self.root, self.record))

    def test_self_review(self):
        self.record["reviewer"] = " BUILDER "
        self.assertIn("reviewer must differ from producer", inspect(self.root, self.record))

    def test_unverified_gate(self):
        self.record["gates"]["quality"]["status"] = "NOT VERIFIED"
        self.assertIn("unverified gate: quality", inspect(self.root, self.record))

    def test_incomplete_task(self):
        self.record["tasks"][0]["status"] = "pending"
        self.assertIn("unfinished task: t1", inspect(self.root, self.record))

    def test_regression(self):
        self.record["incidents"][0]["regression_evidence"] = ""
        self.assertIn("unverified incident: i1", inspect(self.root, self.record))

    def test_stale_instruction(self):
        self.record["instruction_conflicts"] = ["old rule"]
        self.assertTrue(inspect(self.root, self.record))

    def test_outside_root(self):
        self.record["protected_assets"][0]["path"] = "../outside"
        self.assertTrue(inspect(self.root, self.record))

if __name__ == "__main__":
    unittest.main()
