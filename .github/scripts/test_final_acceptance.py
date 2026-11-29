"""Offline tests for the V2.4 final acceptance gate."""
import unittest
from final_acceptance import validate_report

class FinalAcceptanceTests(unittest.TestCase):
    def test_incomplete_report_fails_closed(self):
        errors = validate_report({})
        self.assertTrue(any("validation_errors" in item for item in errors))
        self.assertTrue(any("Rule/Personal" in item for item in errors))
        self.assertTrue(any("manifest" in item for item in errors))

    def test_nonzero_validation_errors_rejected(self):
        report = {
            "validation": {"rule_files": 1, "rule_folders": 1},
            "validation_errors": [{"path": "Rule/Upstream/X.list", "error": "bad"}],
            "rule_personal_unchanged": True,
            "automatic_deletion_enabled": True,
            "openphish_hosts": 10,
            "upstream_file_manifest": [{"path": "Rule/Upstream/missing.list", "sha256": "x", "bytes": 1}],
            "retained_missing_files": [],
        }
        errors = validate_report(report)
        self.assertTrue(any("validation_errors is non-empty" in item for item in errors))

    def test_missing_openphish_feed_rejected(self):
        report = {
            "validation": {"rule_files": 1, "rule_folders": 1},
            "validation_errors": [],
            "rule_personal_unchanged": True,
            "automatic_deletion_enabled": True,
            "openphish_hosts": 0,
            "upstream_file_manifest": [],
            "retained_missing_files": [],
        }
        errors = validate_report(report)
        self.assertTrue(any("OpenPhish" in item for item in errors))

if __name__ == "__main__":
    unittest.main()
