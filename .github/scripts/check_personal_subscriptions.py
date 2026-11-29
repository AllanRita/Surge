"""Read-only availability and byte-integrity checks for personal Surge rule URLs."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
import hashlib
import sys

BASE = "https://raw.githubusercontent.com/AllanRita/Surge/main/Rule/Personal/"
ROOT = Path("Rule/Personal")
ALLOWED = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
           "IP-CIDR", "IP-CIDR6", "GEOIP", "USER-AGENT", "PROCESS-NAME",
           "URL-REGEX", "DEST-PORT", "SRC-PORT", "RULE-SET", "DOMAIN-SET"}

def main():
    if ROOT.is_symlink() or not ROOT.is_dir():
        raise SystemExit("Rule/Personal missing or unsafe")
    files = sorted(ROOT.rglob("*.list"))
    if not files:
        raise SystemExit("No personal .list subscriptions found")
    failures = []
    for path in files:
        if path.is_symlink():
            failures.append(f"{path}: symlink")
            continue
        local = path.read_bytes()
        if not local.strip():
            failures.append(f"{path}: empty local file")
            continue
        try:
            req = Request(BASE + path.relative_to(ROOT).as_posix(),
                          headers={"User-Agent": "Surge-Personal-Subscription-Check/1.0"})
            with urlopen(req, timeout=20) as response:
                remote = response.read()
                status = response.status
            if status != 200:
                failures.append(f"{path}: HTTP {status}")
                continue
            if remote != local:
                failures.append(f"{path}: raw URL content differs from main checkout")
                continue
            for number, line in enumerate(remote.decode("utf-8-sig").splitlines(), 1):
                value = line.strip()
                if not value or value.startswith(("#", ";", "//")):
                    continue
                kind = value.split(",", 1)[0].strip().upper()
                if "," in value and kind not in ALLOWED:
                    failures.append(f"{path}:{number}: unsupported rule type {kind}")
            print(f"OK {path} sha256={hashlib.sha256(remote).hexdigest()}")
        except (HTTPError, URLError, TimeoutError, UnicodeDecodeError) as exc:
            failures.append(f"{path}: {type(exc).__name__}: {exc}")
    if failures:
        print("\\n".join(failures), file=sys.stderr)
        raise SystemExit(1)
    print(f"Verified {len(files)} personal subscription URL(s); no files modified.")

if __name__ == "__main__":
    main()
