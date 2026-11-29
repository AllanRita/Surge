"""Read-only availability, content-integrity and rule-format diagnostics."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
import argparse
import hashlib
import json
import socket
import time

BASE = "https://raw.githubusercontent.com/AllanRita/Surge/main/Rule/Personal/"
ROOT = Path("Rule/Personal")
ALLOWED = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
           "IP-CIDR", "IP-CIDR6", "GEOIP", "USER-AGENT", "PROCESS-NAME",
           "URL-REGEX", "DEST-PORT", "SRC-PORT", "RULE-SET", "DOMAIN-SET"}

def classify_http_status(status):
    if status == 200:
        return "ok"
    if status == 403:
        return "access_denied"
    if status == 404:
        return "not_found"
    if status == 429:
        return "rate_limited"
    if status >= 500:
        return "upstream_server_error"
    return "unexpected_http_status"

def validate_rule_text(data):
    try:
        lines = data.decode("utf-8-sig").splitlines()
    except UnicodeDecodeError:
        return [{"category": "invalid_encoding", "line": None}]
    errors = []
    for number, line in enumerate(lines, 1):
        value = line.strip()
        if not value or value.startswith(("#", ";", "//")):
            continue
        kind = value.split(",", 1)[0].strip().upper()
        if "," in value and kind not in ALLOWED:
            errors.append({"category": "unsupported_rule_type", "line": number, "rule_type": kind})
    return errors

def fetch_with_retry(request, fetcher=urlopen, attempts=3, sleeper=time.sleep):
    """Retry only transient network failures and HTTP 429/5xx responses."""
    for attempt in range(attempts):
        try:
            response = fetcher(request, timeout=20)
            if response.status == 429 or response.status >= 500:
                status = response.status
                response.close()
                if attempt + 1 < attempts:
                    sleeper(2 ** attempt)
                    continue
            return response
        except HTTPError as exc:
            if (exc.code == 429 or exc.code >= 500) and attempt + 1 < attempts:
                sleeper(2 ** attempt)
                continue
            raise
        except (TimeoutError, socket.timeout, URLError):
            if attempt + 1 >= attempts:
                raise
            sleeper(2 ** attempt)
    raise RuntimeError("Subscription request retry loop exhausted")

def check_file(path, fetcher=urlopen):
    result = {"path": str(path), "url": BASE + path.relative_to(ROOT).as_posix(), "status": "failed"}
    if path.is_symlink():
        result["category"] = "unsafe_symlink"
        return result
    local = path.read_bytes()
    if not local.strip():
        result["category"] = "empty_local_file"
        return result
    request = Request(result["url"], headers={"User-Agent": "Surge-Personal-Subscription-Check/1.0"})
    try:
        with fetch_with_retry(request, fetcher=fetcher) as response:
            status = response.status
            remote = response.read()
    except HTTPError as exc:
        result.update(category=classify_http_status(exc.code), http_status=exc.code)
        return result
    except (TimeoutError, socket.timeout):
        result["category"] = "timeout"
        return result
    except URLError as exc:
        reason = exc.reason
        result["category"] = "dns_or_connection_error" if isinstance(reason, (socket.gaierror, ConnectionError)) else "network_error"
        return result
    result["http_status"] = status
    result["category"] = classify_http_status(status)
    if status != 200:
        return result
    result["remote_sha256"] = hashlib.sha256(remote).hexdigest()
    result["local_sha256"] = hashlib.sha256(local).hexdigest()
    if remote != local:
        result["category"] = "content_mismatch"
        return result
    format_errors = validate_rule_text(remote)
    if format_errors:
        result["category"] = "invalid_rule_format"
        result["format_errors"] = format_errors
        return result
    result.update(status="ok", category="verified")
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", help="Write machine-readable JSON diagnostic report")
    args = parser.parse_args()
    if ROOT.is_symlink() or not ROOT.is_dir():
        raise SystemExit("Rule/Personal missing or unsafe")
    files = sorted(ROOT.rglob("*.list"))
    if not files:
        raise SystemExit("No personal .list subscriptions found")
    results = [check_file(path) for path in files]
    report = {"checked": len(results), "passed": sum(x["status"] == "ok" for x in results),
              "failed": sum(x["status"] != "ok" for x in results), "results": results}
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in results:
        print(f"{item['status'].upper()} {item['path']}: {item['category']}")
    print(f"Verified {report['passed']}/{report['checked']} personal subscription URL(s); read-only.")
    if report["failed"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
