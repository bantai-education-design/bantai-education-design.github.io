import tempfile
import unittest
from pathlib import Path
from audit_sitemap_links import audit, BASE

class LinkAuditTests(unittest.TestCase):
    def test_local_targets_and_missing_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ok").mkdir()
            (root / "ok/index.html").write_text("OK", encoding="utf-8")
            (root / "index.html").write_text(
                '<a href="/ok/#test">ok</a><a href="ok/?q=1">ok</a>'
                '<a href="/missing/">bad</a><a href="https://example.org/">external</a>'
                '<a href="mailto:test@example.org">mail</a>', encoding="utf-8")
            (root / "sitemap.xml").write_text(
                f"<urlset><url><loc>{BASE}/</loc></url>"
                f"<url><loc>{BASE}/absent/</loc></url></urlset>", encoding="utf-8")
            checked, issues = audit(root)
            self.assertEqual(checked, 1)
            self.assertEqual(issues, [(BASE + "/", "/missing/"),
                                      (BASE + "/absent/", "missing sitemap target")])

if __name__ == "__main__":
    unittest.main()
