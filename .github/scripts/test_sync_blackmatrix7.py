"""Regression checks for conservative domain removal review."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from sync_blackmatrix7 import review_domains, guard_source_drop, missing_upstream_paths, retained_file_bytes, load_retained_upstream_files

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

class UpstreamRetentionTests(unittest.TestCase):
    def test_small_upstream_drop_fails_closed(self):
        baseline = {f"App{i}.list" for i in range(100)}
        incoming = {f"App{i}.list" for i in range(74)}
        with self.assertRaisesRegex(ValueError, "dropped below 75%"):
            guard_source_drop(baseline, incoming)

    def test_exactly_75_percent_is_allowed(self):
        baseline = {f"App{i}.list" for i in range(100)}
        incoming = {f"App{i}.list" for i in range(75)}
        guard_source_drop(baseline, incoming)

    def test_missing_files_are_identified_for_retention(self):
        baseline = {"A/A.list", "B/B.list", "C/C.list"}
        incoming = {"A/A.list"}
        self.assertEqual(missing_upstream_paths(baseline, incoming), {"B/B.list", "C/C.list"})


    def test_simulated_single_file_deletion_retains_last_known_good_bytes(self):
        with TemporaryDirectory() as tmp:
            old_file = Path(tmp) / "App" / "App.list"
            old_file.parent.mkdir()
            original = b"# last known good\\r\\nDOMAIN,api.example.com\\r\\n"
            old_file.write_bytes(original)
            baseline = {"App/App.list", "Other/Other.list"}
            incoming = {"Other/Other.list"}
            missing = missing_upstream_paths(baseline, incoming)
            self.assertEqual(missing, {"App/App.list"})
            self.assertEqual(retained_file_bytes(old_file), original)

    def test_missing_local_backup_fails_closed(self):
        with TemporaryDirectory() as tmp:
            absent = Path(tmp) / "App.list"
            with self.assertRaises(FileNotFoundError):
                retained_file_bytes(absent)

    def test_empty_local_backup_fails_closed(self):
        with TemporaryDirectory() as tmp:
            empty = Path(tmp) / "App.list"
            empty.write_bytes(b"")
            with self.assertRaises(ValueError):
                retained_file_bytes(empty)


    def test_simulated_entire_directory_deletion_loads_all_backups(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "DeletedApp").mkdir()
            first = b"DOMAIN,one.example\\n"
            second = b"DOMAIN,two.example\\n"
            (root / "DeletedApp" / "One.list").write_bytes(first)
            (root / "DeletedApp" / "Two.list").write_bytes(second)
            retained = load_retained_upstream_files(
                root, {Path("DeletedApp/One.list"), Path("DeletedApp/Two.list")}
            )
            self.assertEqual(retained[Path("DeletedApp/One.list")], first)
            self.assertEqual(retained[Path("DeletedApp/Two.list")], second)

    def test_directory_deletion_with_one_missing_backup_fails_closed(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "DeletedApp").mkdir()
            (root / "DeletedApp" / "One.list").write_bytes(b"DOMAIN,one.example\\n")
            with self.assertRaises(FileNotFoundError):
                load_retained_upstream_files(
                    root, {Path("DeletedApp/One.list"), Path("DeletedApp/Two.list")}
                )

if __name__ == "__main__":
    unittest.main()
