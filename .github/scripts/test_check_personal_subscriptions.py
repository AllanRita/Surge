"""Offline tests for personal subscription diagnostics."""
import unittest
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import patch

from check_personal_subscriptions import classify_http_status, validate_rule_text, check_file, fetch_with_retry

class FakeResponse:
    def __init__(self, data, status=200):
        self.data = data
        self.status = status
    def read(self):
        return self.data
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False

class SubscriptionDiagnosticTests(unittest.TestCase):
    def test_http_status_classification(self):
        self.assertEqual(classify_http_status(403), "access_denied")
        self.assertEqual(classify_http_status(404), "not_found")
        self.assertEqual(classify_http_status(429), "rate_limited")
        self.assertEqual(classify_http_status(503), "upstream_server_error")

    def test_valid_rule_format(self):
        self.assertEqual(validate_rule_text(b"# comment\nDOMAIN-SUFFIX,example.com\n"), [])

    def test_invalid_rule_type_reported_with_line(self):
        self.assertEqual(validate_rule_text(b"# comment\nBOGUS,example.com\n"),
                         [{"category": "unsupported_rule_type", "line": 2, "rule_type": "BOGUS"}])

    def test_content_match_passes(self):
        path = Path("Rule/Personal/Test.list")
        data = b"DOMAIN-SUFFIX,example.com\n"
        with patch("check_personal_subscriptions.ROOT", Path("Rule/Personal")):
            with patch.object(Path, "is_symlink", return_value=False):
                with patch.object(Path, "read_bytes", return_value=data):
                    result = check_file(path, fetcher=lambda *a, **k: FakeResponse(data))
        self.assertEqual(result["category"], "verified")
        self.assertEqual(result["status"], "ok")

    def test_http_403_is_actionable(self):
        path = Path("Rule/Personal/Test.list")
        with patch("check_personal_subscriptions.ROOT", Path("Rule/Personal")):
            with patch.object(Path, "is_symlink", return_value=False):
                with patch.object(Path, "read_bytes", return_value=b"DOMAIN,a.example\n"):
                    def denied(*args, **kwargs):
                        raise HTTPError("https://example.invalid", 403, "Forbidden", {}, None)
                    result = check_file(path, fetcher=denied)
        self.assertEqual(result["category"], "access_denied")
        self.assertEqual(result["http_status"], 403)


    def test_transient_503_retries_then_succeeds(self):
        calls = []
        sleeps = []
        def flaky(*args, **kwargs):
            calls.append(1)
            if len(calls) == 1:
                raise HTTPError("https://example.invalid", 503, "Unavailable", {}, None)
            return FakeResponse(b"ok")
        with fetch_with_retry(None, fetcher=flaky, sleeper=sleeps.append) as response:
            self.assertEqual(response.read(), b"ok")
        self.assertEqual(len(calls), 2)
        self.assertEqual(sleeps, [1])

    def test_404_is_not_retried(self):
        calls = []
        def missing(*args, **kwargs):
            calls.append(1)
            raise HTTPError("https://example.invalid", 404, "Not Found", {}, None)
        with self.assertRaises(HTTPError):
            fetch_with_retry(None, fetcher=missing, sleeper=lambda _: None)
        self.assertEqual(len(calls), 1)

if __name__ == "__main__":
    unittest.main()
