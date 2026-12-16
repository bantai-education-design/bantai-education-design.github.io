import unittest
from execute_safe_repair import repair
def xml(*rows):
    return ('<?xml version="1.0"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(rows)+'</urlset>\n').encode()
A='  <url><loc>https://example.org/a</loc></url>\n'
B='  <url><loc>https://example.org/b</loc></url>\n'
class ExecuteTests(unittest.TestCase):
    def test_exact_duplicate_removed_without_other_changes(self):
        fixed,r=repair(xml(A,B,A))
        self.assertEqual(fixed,xml(A,B))
        self.assertEqual(r["removed"],1)
        self.assertEqual(r["status"],"patch_ready")
        self.assertEqual(repair(fixed)[1]["status"],"no_change")
    def test_no_change(self):
        raw=xml(A,B)
        self.assertEqual(repair(raw)[0],raw)
    def test_different_metadata_blocked(self):
        raw=xml(A,A.replace('</url>','<lastmod>2026-12-16</lastmod></url>'))
        self.assertEqual(repair(raw)[1]["status"],"blocked_ambiguous")
        self.assertEqual(repair(raw)[0],raw)
    def test_limit(self):
        raw=xml(*([A]*7))
        self.assertEqual(repair(raw)[1]["status"],"blocked_limit")
        self.assertEqual(repair(raw)[0],raw)
    def test_nonidentical_bytes(self):
        raw=xml(A,' '+A)
        self.assertTrue(repair(raw)[1]["status"].startswith("blocked"))
        self.assertEqual(repair(raw)[0],raw)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            repair(xml('  <url/>\n'))
