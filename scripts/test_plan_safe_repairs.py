import unittest
from plan_safe_repairs import plan

def xml(*rows):
    return '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(rows) + '</urlset>'

class SafeRepairTests(unittest.TestCase):
    def test_duplicate_candidate_only(self):
        row = '<url><loc>https://example.org/a</loc></url>'
        result = plan(xml(row, row))
        self.assertEqual(result["applied"], 0)
        self.assertEqual(result["candidates"][0]["decision"], "candidate_only")
    def test_different_metadata_requires_review(self):
        row = '<url><loc>https://example.org/a</loc></url>'
        other = '<url><loc>https://example.org/a</loc><lastmod>2026-12-16</lastmod></url>'
        self.assertEqual(plan(xml(row, other))["candidates"][0]["decision"], "human_review")
    def test_no_duplicate(self):
        self.assertEqual(plan(xml('<url><loc>https://example.org/a</loc></url>'))["candidates"], [])
    def test_invalid_is_blocked(self):
        with self.assertRaises(ValueError):
            plan(xml('<url/>'))
