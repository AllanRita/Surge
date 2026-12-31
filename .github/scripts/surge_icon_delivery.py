"""Catalog transfer, PNG stream repacking and publication size diagnostics."""
import ctypes as C
import hashlib
import json
import re
import struct
import zlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from surge_icon_maintenance import CACHE_ROOTS

ICONS8 = 'Authors-Icon-Libraries/Icons8-Flat-Color-Assets/'
OWNER = {'Apple-App-Store-Assets':'Apple-App-Store', 'Apple-Emoji-Assets':'Apple-Emoji',
         'Apple-Flags-Assets':'Apple-Flags', 'Google-Play-Assets':'Google-Play',
         'Icons8-Flat-Color-Assets':'Icons8', 'Surge-System-Assets':'Surge-System',
         'Local-Icon-Assets':'Personal-Additions'}
FORMAT = 'idat-v1'


def catalog_bytes(obj):
    """One compact row per icon so a new icon never rewrites a single giant line."""
    def compact(value):
        return json.dumps(value, ensure_ascii=False, separators=(',',':'), allow_nan=False)
    if not isinstance(obj.get('icons'), list):
        raise ValueError('Missing icon rows')
    header = {key:value for key,value in obj.items() if key!='icons'}
    lines = [compact(header)[:-1] + (',' if header else '') + '"icons":[']
    lines.extend(compact(row)+(',' if i+1<len(obj['icons']) else '') for i,row in enumerate(obj['icons']))
    result = ('\n'.join(lines+ [']}'])+'\n').encode()
    if json.loads(result) != obj:
        raise ValueError('Subscription serialization mismatch')
    return result


def deflate(payload, limit):
    """Only return a stream that fits within the old compressed byte budget."""
    lib = C.CDLL('libdeflate.so.0')
    alloc = lib.libdeflate_alloc_compressor
    alloc.argtypes, alloc.restype = [C.c_int], C.c_void_p
    compress = lib.libdeflate_zlib_compress
    compress.argtypes = [C.c_void_p,C.c_void_p,C.c_size_t,C.c_void_p,C.c_size_t]
    compress.restype = C.c_size_t
    free = lib.libdeflate_free_compressor
    free.argtypes, free.restype = [C.c_void_p], None
    handle = alloc(12)
    if not handle:
        raise MemoryError('Cannot initialize PNG stream compressor')
    try:
        out = C.create_string_buffer(limit)
        used = compress(handle,payload,len(payload),out,limit)
        return out.raw[:used] if used else None
    finally:
        free(handle)


def png_stream(raw):
    """Read bounded, non-interlaced RGB/RGBA PNGs. Keep every non-IDAT byte."""
    if not raw.startswith(b'\x89PNG\r\n\x1a\n') or len(raw) > 8*1024*1024:
        return None
    pos = 8
    first = last = expected = None
    pieces = []
    while pos+12 <= len(raw):
        length, tag = struct.unpack_from('>I4s',raw,pos)
        end = pos+12+length
        if end > len(raw) or zlib.crc32(raw[pos+4:end-4]) != int.from_bytes(raw[end-4:end],'big'):
            raise ValueError('Invalid PNG chunk')
        if pos==8:
            if tag!=b'IHDR' or length!=13:
                raise ValueError('Invalid PNG header')
            w,h,bits,color,method,filtering,interlace = struct.unpack_from('>IIBBBBB',raw,pos+8)
            if (bits!=8 or color not in (2,6) or method or filtering or interlace
                    or not 0 < w <= 1024 or not 0 < h <= 1024):
                return None
            expected = h*(1+w*(4 if color==6 else 3))
        elif tag==b'IDAT':
            if first is None:
                first = pos
            elif last != pos:
                raise ValueError('Nonconsecutive PNG data')
            pieces.append(raw[pos+8:end-4])
            last = end
        elif tag==b'IEND':
            if length or end!=len(raw) or not pieces:
                raise ValueError('Invalid PNG end')
            decoder = zlib.decompressobj()
            data = decoder.decompress(b''.join(pieces),expected+1)
            if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail or len(data)!=expected:
                raise ValueError('Invalid or oversized PNG stream')
            return raw[:first], data, raw[last:]
        elif tag in (b'acTL',b'fcTL',b'fdAT',b'dSIG') or not tag[0]&32 and tag!=b'PLTE':
            return None
        pos = end
    raise ValueError('Incomplete PNG')


def repack(raw, blocked):
    if 'sha256:'+hashlib.sha256(raw).hexdigest() in blocked:
        raise ValueError('Blocked PNG before repacking')
    original = png_stream(raw)
    if original is None:
        return raw
    header, pixels, trailer = original
    limit = len(raw)-len(header)-len(trailer)-12-128
    if limit<=0:
        return raw
    stream = deflate(pixels,limit)
    if not stream:
        return raw
    chunk = b'IDAT'+stream
    candidate = header+struct.pack('>I',len(stream))+chunk+struct.pack('>I',zlib.crc32(chunk))+trailer
    if len(candidate)>=len(raw) or png_stream(candidate)!=original:
        raise ValueError('Lossless PNG stream check failed')
    if 'sha256:'+hashlib.sha256(candidate).hexdigest() in blocked:
        raise ValueError('Blocked PNG after repacking')
    return candidate


def verify_repacked(name, before, after):
    """Independently check the artifact against the publish checkout before copying."""
    if not name.startswith(ICONS8) or '/' in name[len(ICONS8):] or len(before)-len(after)<128:
        raise ValueError('Refusing to overwrite published PNG: '+name)
    expected = png_stream(before)
    if expected is None or png_stream(after)!=expected:
        raise ValueError('PNG stream or metadata differs from base: '+name)


def png_sizes(root):
    result = {}
    for path in root.rglob('*.png'):
        if path.is_symlink() or not path.is_file():
            raise ValueError('Unsafe PNG in storage inventory')
        result[path.relative_to(root).as_posix()] = path.stat().st_size
    return result


class Delivery:
    def __init__(self, root, blocked, before, previous):
        self.root, self.blocked, self.before = root, blocked, before
        self.cold = previous.get('format') != FORMAT
        self.savings = {}
        self.checked = 0
        self.compat = {}

    def _save(self, path, old, new):
        if not path.is_file() or path.is_symlink() or path.read_bytes()!=old:
            raise ValueError('PNG changed during compression')
        if old!=new:
            rel = path.relative_to(self.root).as_posix()
            if rel in self.before and not rel.startswith(ICONS8):
                raise ValueError('Refusing to rewrite a published version or content address')
            path.write_bytes(new)
            self.savings[rel] = len(old)-len(new)

    def icons8(self, validate):
        """Repack only fixed-path PNGs without a version or a hash-based name."""
        folder = self.root/ICONS8
        paths = sorted(folder.glob('*.png'))
        if folder.is_symlink() or any(p.is_symlink() or not p.is_file() for p in paths):
            raise ValueError('Unsafe Icons8 directory')
        candidates = [p for p in paths if not p.name.startswith('surge-') and ICONS8+p.name not in self.compat and
                      (self.cold or p.relative_to(self.root).as_posix() not in self.before)]
        existing = {hashlib.sha256(p.read_bytes()).digest() for p in paths}
        def pack(path):
            raw = path.read_bytes()
            return raw, repack(raw,self.blocked)
        with ThreadPoolExecutor(max_workers=3) as pool:
            for path,(raw,new) in zip(candidates,pool.map(pack,candidates)):
                self.checked += 1
                sha = hashlib.sha256(new).digest()
                if new!=raw and sha not in existing:
                    self._save(path,raw,new)
                    existing.add(sha)
                    validate(path)

    def incoming(self, raw, folder):
        """Hash after compression. Reuse any original already stored by its SHA."""
        name = hashlib.sha256(raw).hexdigest()+'.png'
        if (folder/name).exists():
            return raw
        self.checked += 1
        packed = repack(raw,self.blocked)
        target = folder/(hashlib.sha256(packed).hexdigest()+'.png')
        if raw!=packed and not target.exists():
            self.savings[target.relative_to(self.root).as_posix()] = len(raw)-len(packed)
        return packed

    def apple(self, groups, aliases, style_changes, verify):
        """Work on new groups only, after rounding and before selecting canonical URLs."""
        for digest,paths in list(groups.items()):
            if any(p in self.before or p in aliases for p in paths):
                continue
            raw = (self.root/paths[0]).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=digest:
                raise ValueError('Invalid incoming PNG group')
            self.checked += 1
            packed = repack(raw,self.blocked)
            if packed==raw:
                continue
            new_digest = hashlib.sha256(packed).hexdigest()
            for name in paths:
                path = self.root/name
                self._save(path,raw,packed)
                if 'Apple-App-Store-Assets/' in name:
                    verify(path)
                if name in style_changes:
                    style_changes[name]['sha256'] = new_digest
            groups.setdefault(new_digest,[]).extend(groups.pop(digest))


def keyed_urls(rows, base):
    """Compare paths as well as cache keys. Leave third-party URL semantics alone."""
    by_path = {}
    for row in rows:
        url = row['url']
        if not url.startswith(base):
            continue
        path, marker, suffix = url[len(base):].partition('?')
        if (not re.fullmatch(r'[A-Za-z0-9_./-]+[.]png',path)
                or any(x in ('','.','..') for x in path.split('/'))
                or '#' in url or path in by_path):
            raise ValueError('Duplicate or unsafe local cache key: '+path)
        if url.startswith(CACHE_ROOTS):
            if not marker or not re.fullmatch('v=[0-9a-f]{64}',suffix):
                raise ValueError('Missing or invalid cache version')
        elif marker:
            raise ValueError('Unexpected query on a fixed PNG link')
        by_path[path] = url
    return by_path


def summarize(sizes):
    counts = Counter()
    totals = Counter()
    for path, size in sizes.items():
        owner = OWNER[Path(path).parent.name]
        counts[owner] += 1
        totals[owner] += size
    return {'total':dict(files=len(sizes),bytes=sum(sizes.values())),
            **{name:dict(files=counts[name],bytes=totals[name]) for name in sorted(OWNER.values())}}


def audit_delivery(delivery, sizes, before_rows, catalog, base, compact, pretty_bytes, previous,
                   when, packs, inventory):
    previous_urls = keyed_urls(before_rows,base)
    current_urls = keyed_urls(catalog['icons'],base)
    compat = delivery.compat
    if (not set(compat.values()) <= current_urls.keys() or set(compat) & current_urls.keys()
            or not set(compat) <= delivery.before.keys() or current_urls.keys() | set(compat) != sizes.keys()):
        raise ValueError('Subscription and physical PNG inventory differ')
    if not previous_urls.keys() <= delivery.before.keys():
        raise ValueError('Previously published PNG is missing from the build base')
    common = previous_urls.keys() & current_urls.keys()
    changed = {p for p in common if previous_urls[p]!=current_urls[p]}
    if changed:
        raise ValueError('Published PNG cache key changed at an existing path: '+min(changed))
    added = current_urls.keys()-previous_urls.keys()
    removed = previous_urls.keys()-current_urls.keys()-set(compat)
    if removed:
        raise ValueError('Previously published local PNG is no longer selectable: '+min(removed))
    for file, item in inventory.items():
        rows = packs[file]['icons']
        paths = {r['url'][len(base):].split('?',1)[0] for r in rows if r['url'].startswith(base)}
        if not paths <= sizes.keys():
            raise ValueError('Missing PNG size for selectable pack')
        item['referenced_local_png_bytes'] = sum(sizes[k] for k in paths)
    old = summarize(delivery.before)
    current = summarize(sizes)
    warnings = []
    history = list(previous.get('samples',[]))
    if previous.get('measured_at') and previous.get('storage'):
        history.append(dict(at=previous['measured_at'],bytes=previous['storage']['total']['bytes']))
    history = history[-95:]
    for name, values in current.items():
        delta = values['bytes']-old[name]['bytes']
        values.update(delta_bytes=delta,delta_files=values['files']-old[name]['files'])
        if delta >= max(5*1024*1024,(old[name]['bytes']+99)//100):
            warnings.append(name)
    applied = {p:s for p,s in delivery.savings.items() if p in sizes and (p in added or p.startswith(ICONS8))}
    optimized = {p for p in applied if p in common}
    if any(delivery.before[p]!=sizes[p]+applied.get(p,0) for p in common | set(compat)):
        raise ValueError('Unaccounted size change to previously published PNG')
    savings = sum(applied.values())
    return dict(format=FORMAT,measured_at=when,storage=current,samples=history,
                compatibility=dict(files=len(compat),bytes=sum(sizes[k] for k in compat),
                                   excluded_from_catalog=len(previous_urls.keys() & set(compat))),
                selectable_png=dict(files=len(current_urls),bytes=sum(sizes[k] for k in current_urls)),
                growth_alerts=warnings,
                catalog=dict(rows=len(catalog['icons']),bytes=compact,pretty_bytes=pretty_bytes,
                             bytes_saved=pretty_bytes-compact),
                compression=dict(checked=delivery.checked,files=len(applied),bytes_saved=savings,
                                 repacked_fixed_paths=len(optimized),
                                 bytes_saved_fixed_paths=sum(applied[p] for p in optimized)),
                cache=dict(stable_paths=len(common),changed_keys=len(changed),removed=len(removed),
                           added=len(added),new_url_bytes=sum(sizes[p] for p in added),
                           external_urls=len(catalog['icons'])-len(current_urls),
                           versioned=sum('?' in url for url in current_urls.values())))


def size_lines(report):
    """All counts refer to physical files on main, never to device cache measurements."""
    sizes = report['storage']
    info = report['catalog']
    cache = report['cache']
    pack = report['compression']
    rows = ['','## 图标文件与订阅体积','',
            '每个 PNG 只按实际所在目录统计一次。共享旗帜不重复计入 Emoji。'
            '第三方外链不计入 PNG 字节数。手机实际缓存量由 Surge 决定。','',
            '| 图库 | PNG 数 | 文件字节数 | 本次增减字节 |','|---|---:|---:|---:|']
    for name, s in sizes.items():
        label = '总计' if name=='total' else name
        rows.append(f"| {label} | {s['files']:,} | {s['bytes']:,} | {s['delta_bytes']:+,} |")
    rows += ['', f"总订阅含 {info['rows']:,} 项，占 {info['bytes']:,} 字节。与缩进格式相比减少 {info['bytes_saved']:,} 字节。",
             f"本次无损压缩 {pack['files']:,} 张 PNG，减少 {pack['bytes_saved']:,} 字节。",
             f"保留 {cache['stable_paths']:,} 个原图链接，新增 {cache['added']:,} 个仓库链接，新增文件共 {cache['new_url_bytes']:,} 字节。"]
    compat = report['compatibility']
    active = report['selectable_png']
    rows += [f"其中 {active['files']:,} 张图片可选，占 {active['bytes']:,} 字节。"
             f"另有 {compat['files']:,} 个旧地址保留访问，占 {compat['bytes']:,} 字节，不重复进入订阅。"]
    return rows


def icons8_key(raw):
    """Compare the exact stream, including filters and all non-IDAT bytes."""
    parts = png_stream(raw)
    if parts is None:
        return ('original',hashlib.sha256(raw).digest())
    return ('idat',*(hashlib.sha256(part).digest() for part in parts))


def verify_compatibility(folder, pairs):
    """Only the known #363 copies may leave the picker. Keep both URLs readable."""
    if folder.is_symlink() or set(pairs) & set(pairs.values()):
        raise ValueError('Invalid Icons8 compatibility mapping')
    for old,canonical in pairs.items():
        if not re.fullmatch('zen-[0-9a-f]{20}[.]png',old) or not re.fullmatch('[a-zA-Z0-9_-]+[.]png',canonical):
            raise ValueError('Invalid Icons8 compatibility path')
        paths = (folder/old,folder/canonical)
        if any(p.is_symlink() or not p.is_file() for p in paths):
            raise ValueError('Missing Icons8 compatibility image')
        a,b = (png_stream(p.read_bytes()) for p in paths)
        if a is None or a!=b:
            raise ValueError('Different Icons8 image or metadata: '+old)
    return {ICONS8+a:ICONS8+b for a,b in pairs.items()}


def icons8_compatibility(root):
    source = root/'Workflow-Data/Icons8-Compatibility.json'
    if source.is_symlink() or source.parent.is_symlink():
        raise ValueError('Unsafe Icons8 mapping')
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!='0bdeea6c54e01b01438c14896e35ac1f50f5cfb692c640ac08f1aba404faae9a':
        raise ValueError('Unrecognized Icons8 compatibility set')
    return verify_compatibility(root/ICONS8, json.loads(raw))
