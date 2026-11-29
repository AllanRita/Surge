#!/usr/bin/env python3
"""Sync blackmatrix7 Surge rules and report exact OpenPhish matches."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlsplit
import argparse, hashlib, json, re, shutil, subprocess, tempfile

ROOT = Path("Rule/Upstream")
QUARANTINE = ROOT / "ThreatQuarantine"
ALLOWED_TYPES = {"DOMAIN","DOMAIN-SUFFIX","DOMAIN-KEYWORD","DOMAIN-WILDCARD","DOMAIN-REGEX","IP-CIDR","IP-CIDR6","IP-ASN","GEOIP","USER-AGENT","URL-REGEX","PROCESS-NAME","DEST-PORT","SRC-PORT","SRC-IP","IN-PORT","PROTOCOL","AND","OR","NOT","RULE-SET","DOMAIN-SET","SUBNET","DEVICE-NAME","HOST","HOST-SUFFIX","HOST-KEYWORD"}

def sha(b): return hashlib.sha256(b).hexdigest()

def host_from_url(value):
    try: return (urlsplit(value if "://" in value else "http://" + value).hostname or "").lower().rstrip(".")
    except ValueError: return ""

def openphish_hosts(path):
    out=set()
    for line in Path(path).read_text(encoding="utf-8",errors="replace").splitlines():
        s=line.strip()
        if s.startswith(("https://", "http://")):
            h=host_from_url(s)
            if h: out.add(h)
    return out

def rule_lines(data):
    """Separate the file marker and retain each original line terminator."""
    bom = b"\xef\xbb\xbf" if data.startswith(b"\xef\xbb\xbf") else b""
    return bom, data[len(bom):].decode("utf-8").splitlines(keepends=True)

def guard_source_drop(baseline, incoming, minimum_ratio=0.75):
    """Fail closed when the upstream snapshot suddenly loses too much coverage."""
    if baseline and len(incoming) < len(baseline) * minimum_ratio:
        missing = sorted(str(path) for path in baseline - incoming)
        raise ValueError(
            f"Upstream count dropped below {minimum_ratio:.0%} "
            f"({len(baseline)} -> {len(incoming)}). Missing paths: "
            + ", ".join(missing)
        )

def missing_upstream_paths(baseline, incoming):
    """Return previously tracked paths absent from this upstream snapshot."""
    return set(baseline) - set(incoming)

def retained_file_bytes(path):
    """Read the last-known-good local copy; fail closed if it is unavailable."""
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise FileNotFoundError(f"Last-known-good rule file is missing or unsafe: {path}")
    data = path.read_bytes()
    if not data:
        raise ValueError(f"Last-known-good rule file is empty: {path}")
    return data

def load_retained_upstream_files(root, missing_paths):
    """Load every missing upstream file from the local last-known-good snapshot.

    All backups are validated before the caller writes any synchronized content.
    This makes a missing directory/file or corrupt backup fail closed.
    """
    root = Path(root)
    retained = {}
    for rel in sorted(missing_paths):
        rel = Path(rel)
        if rel.is_absolute() or ".." in rel.parts:
            raise ValueError(f"Unsafe retained relative path: {rel}")
        retained[rel] = retained_file_bytes(root / rel)
    return retained

def review_domains(old, current, blocked, path, reviews):
    """Compare only within one subscription path and matching rule options."""
    if old == current:
        return current
    kinds = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
             "DOMAIN-REGEX", "HOST", "HOST-SUFFIX", "HOST-KEYWORD", "DOMAIN-SET"}
    _, old_lines = rule_lines(old)
    _, new_lines = rule_lines(current)
    present = {line.strip() for line in new_lines}
    suffixes = set()
    for line in present:
        fields = [part.strip() for part in line.split(",")]
        if len(fields) >= 2 and fields[0].upper() == "DOMAIN-SUFFIX":
            suffixes.add((fields[1].lower(), tuple(fields[2:])))
    retained = []
    for line in old_lines:
        rule = line.strip()
        if not rule or rule.startswith(("#", ";", "//")) or rule in present or rule in blocked:
            continue
        fields = [part.strip() for part in rule.split(",")]
        kind = fields[0].upper()
        if len(fields) > 1 and kind not in kinds:
            continue
        covered = False
        if kind in {"DOMAIN", "DOMAIN-SUFFIX"} and len(fields) >= 2:
            labels = fields[1].lower().split(".")
            covered = any((".".join(labels[i:]), tuple(fields[2:])) in suffixes
                          for i in range(len(labels)))
        reviews.append({"path": str(path), "rule": rule,
                        "decision": "covered_by_current_suffix" if covered else "retain_for_security_scan"})
        if not covered:
            retained.append(line)
        present.add(rule)
    if retained:
        if current and not current.endswith((b"\r", b"\n")):
            current += b"\n"
        current += "\n".join(line.rstrip("\r\n") for line in retained).encode("utf-8")
        if retained[-1].endswith(("\n", "\r")):
            current += b"\n"
    return current

def validate_tree():
    files=sorted(ROOT.rglob("*.list"))
    folders=sorted({p.parent for p in files})
    errors=[]
    for p in files:
        if p.is_symlink(): errors.append({"path":str(p),"error":"symlink"}); continue
        b=p.read_bytes()
        if not b: errors.append({"path":str(p),"error":"empty file"})
        if b"\x00" in b: errors.append({"path":str(p),"error":"NUL byte"})
        try: text=b.decode("utf-8-sig")
        except UnicodeDecodeError:
            errors.append({"path":str(p),"error":"invalid UTF-8"}); continue
        for n,line in enumerate(text.splitlines(),1):
            s=line.strip()
            if not s or s.startswith(("#",";","//")): continue
            kind=s.split(",",1)[0].strip().upper()
            if "," in s and kind not in ALLOWED_TYPES:
                errors.append({"path":str(p),"line":n,"error":"unknown rule type","value":kind})
    return {"rule_files":len(files),"rule_folders":len(folders),"errors":errors}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--openphish", required=True)
    ap.add_argument("--output",default="Rule/Upstream/SECURITY-SYNC-REPORT.json")
    a=ap.parse_args()
    if ROOT.is_symlink() or not ROOT.is_dir(): raise SystemExit("Unsafe or missing Rule/Upstream")
    if Path("Rule/Personal").is_symlink(): raise SystemExit("Rule/Personal symlink")
    personal_before={str(p.relative_to("Rule/Personal")):sha(p.read_bytes()) for p in Path("Rule/Personal").rglob("*") if p.is_file()}
    source_commit=""
    with tempfile.TemporaryDirectory() as td:
        clone=Path(td)/"source"
        subprocess.run(["git","clone","--depth","1","--branch","master","https://github.com/blackmatrix7/ios_rule_script.git",str(clone)],check=True)
        source_commit=subprocess.check_output(["git","-C",str(clone),"rev-parse","HEAD"],text=True).strip()
        source=clone/"rule"/"Surge"
        if not source.is_dir(): raise SystemExit("Upstream rule/Surge directory missing")
        source_files=sorted(source.rglob("*.list"))
        if not source_files: raise SystemExit("No upstream Surge .list files")
        # Enforce exact user-deletion tombstones before importing any upstream path.
        manifest=Path(".github/explicit-rule-exclusions.json")
        if not manifest.is_file() or manifest.is_symlink():
            raise SystemExit("Explicit deletion-protection manifest missing or unsafe")
        exclusion_data=json.loads(manifest.read_text(encoding="utf-8"))
        excluded={str(x["folder"]).casefold() for x in exclusion_data.get("exclusions", [])}
        source_files=[p for p in source_files if p.relative_to(source).parts[0].casefold() not in excluded]
        # Exact line tombstones: only apply entries explicitly present in the manifest.
        excluded_lines={}
        for item in exclusion_data.get("rule_lines", []):
            rel=str(item.get("path","")).replace("\\","/")
            exact=str(item.get("rule","")).strip()
            if not rel.startswith("Rule/Upstream/") or not rel.endswith(".list") or not exact:
                raise SystemExit("Invalid exact rule-line exclusion entry")
            excluded_lines.setdefault(rel,set()).add(exact)
        if not source_files: raise SystemExit("No eligible upstream Surge rule files after deletion exclusions")
        previous = json.loads((ROOT / "SECURITY-SYNC-REPORT.json").read_text(encoding="utf-8"))
        baseline = {
            Path(item["path"]).relative_to(ROOT) for item in previous["upstream_file_manifest"]
            if Path(item["path"]).relative_to(ROOT).parts[0].casefold() not in excluded
        }
        incoming = {p.relative_to(source) for p in source_files}
        try:
            guard_source_drop(baseline, incoming)
        except ValueError as exc:
            raise SystemExit(str(exc))
        # Remove old rule files, obsolete multi-author cache snapshots, and stale per-App README files; preserve root reports and non-rule assets.
        old_cache=ROOT/"SourceMetadata"
        if old_cache.exists():
            if old_cache.is_symlink(): raise SystemExit("Unsafe SourceMetadata symlink")
            shutil.rmtree(old_cache)
        retained_paths = sorted(missing_upstream_paths(baseline, incoming))
        retained_backups = load_retained_upstream_files(ROOT, retained_paths)
        reviews = []
        for p in ROOT.rglob("*.list"):
            rel = p.relative_to(ROOT)
            if p.is_symlink():
                raise SystemExit(f"Unsafe local rule symlink: {p}")
            if rel.parts[0].casefold() in excluded:
                p.unlink()
            elif rel not in incoming:
                # Keep last-known-good file; it is not replaced by an absent upstream path.
                pass
        for p in list(ROOT.rglob("README.md")):
            if p.parent != ROOT and p.is_file() and not p.is_symlink(): p.unlink()
        for folder in sorted((p for p in ROOT.rglob("*") if p.is_dir()),key=lambda x:len(x.parts),reverse=True):
            try: folder.rmdir()
            except OSError: pass
        imported=[]
        for rel in sorted(incoming | set(retained_paths)):
            dst=ROOT/rel
            dst.parent.mkdir(parents=True,exist_ok=True)
            if dst.is_symlink() or any(parent.is_symlink() for parent in dst.parents):
                raise SystemExit(f"Unsafe destination: {dst}")
            if rel in incoming:
                src = source / rel
                if src.is_symlink():
                    raise SystemExit(f"Unsafe upstream symlink: {rel}")
                data = src.read_bytes()
                if not data.strip():
                    raise SystemExit(f"Empty upstream rule file: {rel}")
            else:
                data = retained_backups[rel]
            bom, lines = rule_lines(data)
            blocked=excluded_lines.get(str(dst),set())
            kept=[line for line in lines if line.strip() not in blocked]
            filtered = bom + "".join(kept).encode("utf-8")
            if dst.is_file() and rel in incoming:
                filtered = review_domains(dst.read_bytes(), filtered, blocked, dst, reviews)
            dst.write_bytes(filtered)
            imported.append({"path":str(dst),"sha256":sha(filtered),"bytes":len(filtered),"excluded_exact_lines":len(lines)-len(kept)})
    openphish=set()
    if a.openphish and Path(a.openphish).is_file(): openphish=openphish_hosts(a.openphish)
    if not openphish: raise SystemExit("No valid OpenPhish hosts")
    openphish_matches=[]
    new_removals=[]
    reapplied_removals=[]
    # Previously confirmed exact malicious hosts are persistent no-restore tombstones.
    log=QUARANTINE/"removed-indicators.jsonl"
    if QUARANTINE.is_symlink() or log.is_symlink(): raise SystemExit("Unsafe removal log")
    prior_removed={}
    if log.is_file() and not log.is_symlink():
        for raw in log.read_text(encoding="utf-8",errors="replace").splitlines():
            try:
                item=json.loads(raw)
                host=str(item.get("host","")).lower().rstrip(".")
                if host and item.get("rule","").upper().startswith("DOMAIN,"):
                    prior_removed[host]=item
            except (ValueError, TypeError):
                raise SystemExit("Invalid threat-removal tombstone log; refusing sync")
    blocked_hosts=set(prior_removed)
    for p in sorted(ROOT.rglob("*.list")):
        bom, lines = rule_lines(p.read_bytes())
        kept=[]
        for n,line in enumerate(lines,1):
            s=line.strip()
            parts=[x.strip() for x in s.split(",")]
            if len(parts)>=2 and parts[0].upper()=="DOMAIN":
                host=parts[1].lower().rstrip(".")
                if host in openphish:
                    openphish_matches.append({"path": str(p), "line": n, "host": host})
                    if host not in prior_removed:
                        new_removals.append({"path": str(p), "line": n, "host": host, "rule": s, "source": "OpenPhish", "source_commit": source_commit})
                        blocked_hosts.add(host)
                if host in prior_removed:
                    reapplied_removals.append({"path": str(p), "line": n, "host": host, "rule": s})
                if host in blocked_hosts:
                    continue
            kept.append(line)
        if len(kept) != len(lines):
            p.write_bytes(bom + "".join(kept).encode("utf-8"))
    if new_removals:
        QUARANTINE.mkdir(exist_ok=True)
        with log.open("a", encoding="utf-8") as stream:
            for item in new_removals:
                print(json.dumps(item, ensure_ascii=False), file=stream)
    for item in imported:
        data=Path(item["path"]).read_bytes()
        item.update(sha256=sha(data), bytes=len(data))
    validation=validate_tree()
    personal_after={str(p.relative_to("Rule/Personal")):sha(p.read_bytes()) for p in Path("Rule/Personal").rglob("*") if p.is_file()}
    if personal_before!=personal_after: raise SystemExit("Rule/Personal changed unexpectedly")
    report={"generated_utc":datetime.now(timezone.utc).isoformat(),"source":"blackmatrix7/ios_rule_script","source_branch":"master","source_commit":source_commit,"retained_missing_files":[str(ROOT / p) for p in sorted(retained_paths)],"upstream_domain_review":reviews,"upstream_rule_files":len(incoming),"upstream_file_manifest":imported,"openphish_hosts":len(openphish),"openphish_exact_matches":openphish_matches,"automatic_deletion_enabled":True,"persistent_removed_host_tombstones":len(blocked_hosts),"reapplied_removal_count":len(reapplied_removals),"reapplied_removals":reapplied_removals,"removed_exact_domain_rules":new_removals,"coverage_note":"Exact DOMAIN matches from OpenPhish are removed and recorded.","validation":{k:v for k,v in validation.items() if k!="errors"},"validation_errors":validation["errors"],"rule_personal_unchanged":True}
    Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"imported":len(imported),"folders":validation["rule_folders"],"openphish_matches":len(openphish_matches),"validation_errors":len(validation["errors"]),"auto_delete":report["automatic_deletion_enabled"]}))
    if validation["errors"]: raise SystemExit("Full-tree validation failed")
if __name__=="__main__": main()
