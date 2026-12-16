import unittest
from verify_public_sitemap import classify

def xml(*rows):
    return ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(rows)+'</urlset>').encode()
A='<url><loc>https://example.org/a</loc></url>'
B='<url><loc>https://example.org/b</loc></url>'

class PublicVerificationTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(classify(xml(A),xml(A)),"verified")
    def test_different_valid_version(self):
        self.assertEqual(classify(xml(A),xml(A,B)),"different_version")
    def test_duplicate_public(self):
        self.assertEqual(classify(xml(A),xml(A,A)),"public_duplicates")
    def test_invalid(self):
        self.assertEqual(classify(xml(A),b'<html>error</html>'),"invalid_xml")
    def test_expected_not_repaired(self):
        self.assertEqual(classify(xml(A,A),xml(A,A)),"expected_not_repaired")
