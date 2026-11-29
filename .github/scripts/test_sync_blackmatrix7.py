"""Regression checks for conservative domain removal review."""
import unittest
from sync_blackmatrix7 import review_domains

class ReviewTests(unittest.TestCase):
    def review(self, old, new, blocked=()):
        records = []
        result = review_domains(old, new, set(blocked), "Rule/Upstream/Test/Test.list", records)
        return result, records

    def test_uncovered_domain_retained(self):
        result, records = self.review(b"DOMAIN,a.example.com\n", b"DOMAIN,b.example.com\n")
        self.assertEqual(result, b"DOMAIN,b.example.com\nDOMAIN,a.example.com\n")
        self.assertEqual(records[0]["decision"], "retain_for_security_scan")

    def test_covered_domain_not_restored(self):
        result, records = self.review(b"DOMAIN,a.example.com\n", b"DOMAIN-SUFFIX,example.com\n")
        self.assertEqual(result, b"DOMAIN-SUFFIX,example.com\n")
        self.assertEqual(records[0]["decision"], "covered_by_current_suffix")

    def test_options_must_match(self):
        result, _ = self.review(b"DOMAIN,a.example.com,option\n", b"DOMAIN-SUFFIX,example.com\n")
        self.assertIn(b"DOMAIN,a.example.com,option\n", result)

    def test_explicit_deletion_not_restored(self):
        result, records = self.review(b"DOMAIN,a.example.com\n", b"DOMAIN,b.example.com\n", ["DOMAIN,a.example.com"])
        self.assertEqual(result, b"DOMAIN,b.example.com\n")
        self.assertEqual(records, [])

    def test_unchanged_bytes(self):
        data = b"\xef\xbb\xbf# header\r\nDOMAIN,a.example.com\r\n"
        self.assertEqual(self.review(data, data), (data, []))

if __name__ == "__main__":
    unittest.main()
