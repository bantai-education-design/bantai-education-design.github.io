import unittest
from check_maintenance_interlock import check
XML=b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.org/a</loc></url></urlset>'
OK={"status":"completed","conclusion":"success"}
class InterlockTests(unittest.TestCase):
    def test_ready(self):
        self.assertEqual(check(XML,XML,OK),"ready")
    def test_failure_blocks(self):
        for state in (None,{"status":"completed","conclusion":"failure"},{"status":"in_progress","conclusion":None}):
            self.assertEqual(check(XML,XML,state),"blocked_previous_verification")
    def test_mismatch_blocks(self):
        self.assertEqual(check(XML,b'other',OK),"blocked_public_mismatch")
    def test_empty_blocks(self):
        empty=b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"/>'
        self.assertEqual(check(empty,empty,OK),"blocked_empty_sitemap")
