"""Versioned Apple history storage and the verified Build → Publish transfer."""
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

from surge_icon_maintenance import MAX_BYTES, json_blob

HISTORY_DIR = 'Personal-Icon-Libraries/Apple-Series/History-Archive/'
LEDGER = HISTORY_DIR + 'Apple-App-Store-History-Record.json'
VERSIONS = HISTORY_DIR + 'Apple-App-Store-Version-History-Record.json'
SECTIONS = {LEDGER: {'records': list, 'unmapped_source_records': list},
            VERSIONS: {'apps': dict, 'archived_icons': list, 'local_assets': list}}
N_PARTS = 4
FORMAT = 'apple-history-parts-v1'


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('Duplicate JSON key in release')
    return result


def part_names(path):
    if path not in SECTIONS:
        raise ValueError('Unknown Apple history document')
    return [path[:-5] + f'.part-{i:02d}.json' for i in range(N_PARTS)]


def unpack_history(path, raw, read_blob):
    """Verify all fixed paths and reassemble ordered sections without discarding metadata."""
    if len(raw) > MAX_BYTES:
        raise ValueError('Oversize Apple history file')
    doc = json.loads(raw, object_pairs_hook=unique)
    schema = SECTIONS[path]
    if not isinstance(doc, dict):
        raise ValueError('Invalid Apple history document')
    if 'storage' not in doc:
        if not all(isinstance(doc.get(k), kind) for k, kind in schema.items()):
            raise ValueError('Invalid Apple history sections')
        return doc
    names = part_names(path)
    if (doc['storage'] != FORMAT or doc.get('file') != path or
            len(doc.get('parts', [])) != N_PARTS or set(doc['counts']) != set(schema)):
        raise ValueError('Unexpected Apple history manifest')
    out = doc['metadata'].copy()
    if set(out) & (set(schema) | {'storage'}):
        raise ValueError('History metadata conflicts with sections')
    parts = []
    for index, (entry, name) in enumerate(zip(doc['parts'], names)):
        if entry.get('path') != name:
            raise ValueError('Unexpected history shard path')
        data = read_blob(name)
        if len(data) > MAX_BYTES or digest(data) != entry['sha256']:
            raise ValueError('Apple history shard digest mismatch')
        block = json.loads(data, object_pairs_hook=unique)
        if (block['index'] != index or block['file'] != path or
                set(block['sections']) != set(schema)):
            raise ValueError('Invalid Apple history shard')
        parts.append(block['sections'])
    for key, kind in schema.items():
        columns = [part[key] for part in parts]
        if any(not isinstance(col, list) for col in columns):
            raise ValueError('Invalid history column')
        total = sum(map(len, columns))
        if total != doc['counts'][key]:
            raise ValueError('Apple history shard count mismatch')
        rows = [None] * total
        for i, col in enumerate(columns):
            rows[i::N_PARTS] = col
        out[key] = unique(rows) if kind is dict else rows
    if digest(json_blob(out)) != doc['logical_sha256']:
        raise ValueError('Reassembled Apple history digest mismatch')
    return out


def pack_history(path, raw, already_split=False):
    """Remain single-file below 70%. Once split, never leave orphaned parts."""
    if not already_split and len(raw)*10 < MAX_BYTES*7:
        return {path: raw}
    doc = json.loads(raw, object_pairs_hook=unique)
    schema = SECTIONS[path]
    columns = {}
    for key, kind in schema.items():
        if not isinstance(doc[key], kind):
            raise ValueError('Invalid Apple history column')
        columns[key] = list(doc[key].items()) if kind is dict else doc[key]
    meta = {k:v for k,v in doc.items() if k not in schema}
    ordered = {**meta, **{k:doc[k] for k in schema}}
    manifest = dict(storage=FORMAT, file=path, metadata=meta, parts=[],
                    counts={k:len(v) for k,v in columns.items()},
                    logical_sha256=digest(json_blob(ordered)))
    result = {}
    for i, name in enumerate(part_names(path)):
        sections = {k:v[i::N_PARTS] for k,v in columns.items()}
        data = json_blob(dict(file=path, index=i, sections=sections))
        result[name] = data
        manifest['parts'].append(dict(path=name, sha256=digest(data)))
    result[path] = json_blob(manifest)
    if unpack_history(path, result[path], result.__getitem__) != doc:
        raise ValueError('Apple history migration lost data')
    return result


def guarded(root, name):
    """Accept only literal repository-relative file names, including on a clean checkout."""
    if not re.fullmatch(r'[A-Za-z0-9_./()-]+', name) or any(
            not s or s.startswith('.') for s in name.split('/')):
        raise ValueError('Invalid relative path')
    p = root / name
    if any(q.is_symlink() for q in (p, *p.parents)):
        raise ValueError('Symbolic link on release path')
    return p


def read_history(root, path):
    def load(name):
        file = guarded(root, name)
        if not file.is_file() or file.stat().st_size > MAX_BYTES:
            raise ValueError('Missing or oversize Apple history: '+name)
        return file.read_bytes()
    raw = load(path)
    doc = unpack_history(path, raw, load)
    split = 'storage' in json.loads(raw)
    found = {str(p.relative_to(root)) for p in root.glob(path[:-5]+'.part-*.json')}
    if found != (set(part_names(path)) if split else set()):
        raise ValueError('Unexpected Apple history shard set')
    return doc, split


# This manifest authorizes transfer only. The independent Publish allowlist,
# deletion checks and stale-head checks still authorize the final Git commit.
BASE_FILE = 'Workflow-Data/Build-Base-SHA.txt'
CLEANUP = 'Workflow-Data/Apple-History-Asset-Deletion-Manifest.json'
CONTROL = {BASE_FILE, CLEANUP}


def destination(root, name):
    p = guarded(root, name)
    if (name in CONTROL or name in ('All.json','README.md','Personal-Icon-Libraries/Google-Series/README.md',
                                    'SURGE-ICON-LIBRARY-HANDOFF.md')
            or (name.startswith(('Personal-Icon-Libraries/','Authors-Icon-Libraries/','Workflow-Data/'))
                and name.endswith(('.json','.png')) and name != 'Workflow-Data/Deleted-Icon-Registry.json')):
        return p
    raise ValueError('Unexpected release target: '+name)


def tree_digest(root):
    # Include every file, even untouched PNGs, in both jobs.
    tree = hashlib.sha256()
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Invalid release root')
    for p in sorted(root.rglob('*')):
        if p.is_symlink():
            raise ValueError('Symbolic link in icon tree')
        if p.is_dir():
            continue
        if not p.is_file():
            raise ValueError('Unexpected entry in icon tree')
        tree.update(p.relative_to(root).as_posix().encode() + b'\0')
        tree.update(hashlib.sha256(p.read_bytes()).digest())
    return tree.hexdigest()


def changed_files(repo):
    def paths(*args):
        output = subprocess.check_output(['git', *args, '-z','--','Icon/'], cwd=repo)
        return {p.decode('utf-8').removeprefix('Icon/') for p in output.split(b'\0') if p}
    return paths('diff','--name-only','--no-renames','HEAD') | paths('ls-files','--others') | CONTROL


def make_bundle(repo, folder, base):
    root = repo / 'Icon'
    if guarded(root, BASE_FILE).read_text().strip() != base:
        raise ValueError('Build base mismatch')
    folder.mkdir(exist_ok=False)
    items = []
    for name in sorted(changed_files(repo)):
        source = destination(root, name)
        if not source.exists() and name not in CONTROL:
            # No generic delete instruction. Only existing publish-side migrations may delete.
            continue
        if not source.is_file():
            raise ValueError('Missing build output')
        data = source.read_bytes()
        (folder / f'{len(items):06d}.bin').write_bytes(data)
        items.append([name,len(data),digest(data)])
    raw = json_blob(dict(schema=1, base=base, files=items, tree=tree_digest(root)))
    (folder/'manifest.json').write_bytes(raw)
    print('Validated delta:',len(items),'files,',sum(v[1] for v in items),'bytes,',
          sum(v[0].endswith('.png') for v in items),'PNGs')
    return digest(raw)


def checked_manifest(folder, sha, base):
    raw = guarded(folder, 'manifest.json').read_bytes()
    if digest(raw) != sha:
        raise ValueError('Transfer manifest digest mismatch')
    doc = json.loads(raw, object_pairs_hook=unique)
    if doc.get('schema') != 1 or doc.get('base') != base:
        raise ValueError('Delta built against another base')
    return doc


def restore_bundle(root, folder, sha, base, verify_repacked=None):
    doc = checked_manifest(folder, sha, base)
    files = doc['files']
    expected = {'manifest.json'} | {f'{i:06d}.bin' for i in range(len(files))}
    if {p.name for p in folder.iterdir()} != expected:
        raise ValueError('Incomplete or unexpected delta contents')
    seen = set()
    copies = []
    for i, (name,size,checksum) in enumerate(files):
        target = destination(root, name)
        source = guarded(folder, f'{i:06d}.bin')
        if (name in seen or not source.is_file() or source.stat().st_size != size
                or digest(source.read_bytes()) != checksum):
            raise ValueError('Invalid transfer entry: '+name)
        if name.endswith('.png') and target.exists() and target.read_bytes()!=source.read_bytes():
            if verify_repacked is None:
                raise ValueError('No validation for a published PNG overwrite')
            verify_repacked(name,target.read_bytes(),source.read_bytes())
        seen.add(name)
        copies.append((source,target))
    if not CONTROL <= seen:
        raise ValueError('Missing release controls')
    for source,target in copies:
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
    if (root/BASE_FILE).read_text().strip() != base:
        raise ValueError('Unexpected restored build base')
    print('Verified changed-file transfer:',len(files),'files')


def verify_release(root, folder, sha, base, allowed):
    doc = checked_manifest(folder, sha, base)
    if any(name not in CONTROL and str(root/name) not in allowed for name,_,_ in doc['files']):
        raise ValueError('Unexpected transferred file outside publish allowlist')
    if tree_digest(root) != doc['tree']:
        raise ValueError('Reconstructed icon tree differs from verified build')
    print('Full Icon tree matches validated build: PASS')


def release_clock(api, repo, previous_id):
    """Resolve the latest two actual publications, excluding check-only runs."""
    import base64
    from datetime import datetime
    reports = api(f'repos/{repo}/commits?sha=main&path=Icon%2FWorkflow-Data%2FCapacity-Report.json&per_page=2')
    result = []
    for entry in reports[:2]:
        sha = entry['sha']
        payload = api(f'repos/{repo}/contents/Icon/Workflow-Data/Capacity-Report.json?ref={sha}')
        run = str(json.loads(base64.b64decode(payload['content']))['run_id'])
        if not run.isdecimal() or (not result and run != str(previous_id)):
            raise ValueError('Report and publication do not match')
        jobs = api(f'repos/{repo}/actions/runs/{run}/jobs?per_page=100')['jobs']
        passed = {j['name']:j for j in jobs if j['conclusion']=='success'}
        if not {'build','publish'} <= passed.keys():
            raise ValueError('Not a successful publication')
        when = passed['publish']['completed_at']
        result.append(dict(run_id=run, commit=sha, completed_at=when))
    if not result:
        raise ValueError('Missing prior publication')
    def seconds(row):
        return int(datetime.fromisoformat(row['completed_at'].replace('Z','+00:00')).timestamp())
    interval = seconds(result[0])-seconds(result[1]) if len(result)==2 else None
    if interval is not None and interval <= 0:
        raise ValueError('Invalid publication order')
    return dict(releases=result, last_interval_seconds=interval, last_epoch=seconds(result[0]))
