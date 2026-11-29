"""V2.4 fail-closed acceptance gate for the Surge maintenance run."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys

ROOT = Path("Rule/Upstream")
PERSONAL = Path("Rule/Personal")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def validate_report(report):
    errors = []
    validation = report.get("validation", {})
    if not isinstance(report.get("validation_errors"), list):
        errors.append("validation_errors field is missing or invalid")
    if report.get("validation_errors"):
        errors.append("validation_errors is non-empty")
    if report.get("rule_personal_unchanged") is not True:
        errors.append("Rule/Personal integrity flag is not true")
    if report.get("automatic_deletion_enabled") is not True:
        errors.append("exact OpenPhish deletion policy is not enabled")
    if not isinstance(report.get("openphish_hosts"), int) or report["openphish_hosts"] <= 0:
        errors.append("OpenPhish feed has no valid hosts")
    manifest = report.get("upstream_file_manifest")
    if not isinstance(manifest, list) or not manifest:
        errors.append("upstream file manifest is missing or empty")
    else:
        for item in manifest:
            path = Path(item.get("path", ""))
            if path.is_absolute() or ".." in path.parts or not path.parts or path.parts[:2] != ("Rule", "Upstream"):
                errors.append(f"manifest path escapes Rule/Upstream: {path}")
                continue
            if path.is_symlink() or not path.is_file():
                errors.append(f"manifest file missing or unsafe: {path}")
                continue
            data = path.read_bytes()
            if sha(data) != item.get("sha256") or len(data) != item.get("bytes"):
                errors.append(f"manifest integrity mismatch: {path}")
    for raw in report.get("retained_missing_files", []):
        path = Path(raw)
        if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
            errors.append(f"retained last-known-good file unavailable: {path}")
    return errors

def validate_change_scope():
    changed = subprocess.check_output(
        ["git", "diff", "--name-only", "HEAD^", "HEAD"], text=True
    ).splitlines()
    forbidden = [
        path for path in changed
        if not (path.startswith(".github/") or path.startswith("Rule/Upstream/")
                or path == "SURGE-PROJECT-STATE.md")
    ]
    if forbidden:
        return [f"out-of-scope files changed: {', '.join(forbidden)}"]
    return []

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    report_path = Path(args.report)
    if not report_path.is_file():
        raise SystemExit("V2.4 report missing; acceptance fails closed")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    errors = validate_report(report) + validate_change_scope()
    if errors:
        for error in errors:
            print("FAIL:", error, file=sys.stderr)
        raise SystemExit(1)
    print("V2.4 ACCEPTED: full validation, report manifest integrity, retained backups, personal-rule protection, and change scope passed.")

if __name__ == "__main__":
    main()
