"""Bounded candidate storage and strict Google Play metadata parsing."""
import hashlib
import json
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit, parse_qs

SHARDS = 16
CANDIDATE_LIMIT = 50000
SHARD_DIR = 'Workflow-Data/Google-Play-Discovery-Candidates/'
MAX_BYTES = 12 * 1024 * 1024

def shard_index(row):
    return int(hashlib.sha256((row['package']+'\0'+row.get('url','')).encode()).hexdigest()[:8],16) % SHARDS

def shard_path(index):
    return SHARD_DIR + f'{index:02d}.json'

def json_blob(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2)+'\n').encode('utf-8')

def split_candidates(rows):
    parts = [[] for _ in range(SHARDS)]
    for row in rows:
        parts[shard_index(row)].append(row)
    return parts

def pack_candidates(rows, cursor, charts, health):
    if len(rows)>CANDIDATE_LIMIT:
        raise ValueError('Google candidate hard count limit; no records truncated')
    parts=split_candidates(rows)
    files={}
    index=[]
    for i,part in enumerate(parts):
        path=shard_path(i)
        payload={'schema_version':2,'candidates':part}
        blob=json_blob(payload)
        if len(blob)>MAX_BYTES:
            raise ValueError('Google candidate shard exceeds byte limit: '+path)
        files[path]=payload
        index.append({'path':path,'count':len(part),'sha256':hashlib.sha256(blob).hexdigest()})
    manifest={'schema_version':2,'candidate_count':len(rows),'shards':index,'chart_cursor':cursor,'chart_results':charts,'identity_health':health}
    return manifest,files

def unpack_candidates(doc, read):
    if not isinstance(doc,dict):
        raise ValueError('Invalid Google candidate state')
    if doc.get('schema_version')==2:
        entries=doc.get('shards')
        if not isinstance(entries,list) or len(entries)!=SHARDS:
            raise ValueError('Invalid Google candidate shard manifest')
        rows=[]
        for i,entry in enumerate(entries):
            path=shard_path(i)
            if not isinstance(entry,dict) or entry.get('path')!=path:
                raise ValueError('Unexpected Google candidate shard path')
            payload=read(path)
            if not isinstance(payload,dict) or payload.get('schema_version')!=2 or not isinstance(payload.get('candidates'),list):
                raise ValueError('Missing or invalid candidate shard')
            part=payload['candidates']
            if len(part)!=entry.get('count') or hashlib.sha256(json_blob(payload)).hexdigest()!=entry.get('sha256') or any(shard_index(row)!=i for row in part):
                raise ValueError('Candidate shard count, hash, or ownership mismatch')
            rows.extend(part)
        if len(rows)!=doc.get('candidate_count'):
            raise ValueError('Candidate manifest count mismatch')
    elif 'schema_version' not in doc or doc.get('schema_version')==1:
        rows=doc.get('candidates')
    else:
        raise ValueError('Unknown Google candidate schema')
    if not isinstance(rows,list) or len(rows)>CANDIDATE_LIMIT:
        raise ValueError('Invalid Google candidate row count')
    return dict(doc,candidates=rows)

def candidate_size(row):
    # Includes conservative extra indentation and separator overhead.
    return len(json_blob(row))+2*(len(json_blob(row).splitlines())+2)+16

def shard_sizes(rows):
    sizes=[128]*SHARDS
    for row in rows:
        sizes[shard_index(row)]+=candidate_size(row)
    return sizes

class OfficialPlayIdentity(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonicals=[]
        self.titles=[]
        self.images=[]
        self.og_images=[]
        self.icon_images=[]
        self.developers=[]
        self.ld=[]
        self._ld=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='link' and 'canonical' in (a.get('rel') or '').lower().split():
            self.canonicals.append(a.get('href') or '')
        if tag=='meta':
            k=(a.get('property') or a.get('name') or a.get('itemprop') or '').lower()
            value=a.get('content') or ''
            if k=='og:title' and value: self.titles.append(value)
            if k in {'og:image','image','og:image:secure_url'} and value:
                self.images.append(value)
                if k.startswith('og:image'): self.og_images.append(value)
        if tag in {'img','link'}:
            marker=(a.get('alt') or '').strip().casefold()
            item=(a.get('itemprop') or '').split()
            if marker in {'icon image','app icon','application icon'} or 'image' in item:
                for field in ('src','data-src','href'):
                    if a.get(field): self.icon_images.append(a[field])
        if tag=='a':
            value=a.get('href') or ''
            p=urlsplit(value)
            if (not p.netloc or p.netloc=='play.google.com') and (not p.scheme or p.scheme=='https') and p.path in {'/store/apps/dev','/store/apps/developer'} and len(parse_qs(p.query).get('id',[]))==1:
                self.developers.append(p.path+'?'+p.query)
        if tag=='script' and (a.get('type') or '').lower()=='application/ld+json':
            self._ld=[]
    def handle_data(self,data):
        if self._ld is not None: self._ld.append(data)
    def handle_endtag(self,tag):
        if tag=='script' and self._ld is not None:
            try: self.ld.append(json.loads(''.join(self._ld)))
            except (ValueError,TypeError): pass
            self._ld=None
    def exact_app(self,package):
        def matches(value):
            p=urlsplit(value)
            return p.scheme=='https' and p.netloc=='play.google.com' and p.path=='/store/apps/details' and parse_qs(p.query).get('id')==[package]
        return bool(self.canonicals) and all(matches(v) for v in self.canonicals)
    def structured_images(self,package):
        def walk(obj):
            if isinstance(obj,list):
                for item in obj: yield from walk(item)
            elif isinstance(obj,dict):
                typ=obj.get('@type',[])
                typ=typ if isinstance(typ,list) else [typ]
                if any(t in {'SoftwareApplication','MobileApplication','https://schema.org/SoftwareApplication','https://schema.org/MobileApplication'} for t in typ):
                    u=obj.get('url')
                    if isinstance(u,str):
                        p=urlsplit(u)
                        if p.scheme=='https' and p.netloc=='play.google.com' and p.path=='/store/apps/details' and parse_qs(p.query).get('id')==[package]:
                            v=obj.get('image')
                            for item in (v if isinstance(v,list) else [v]):
                                if isinstance(item,str): yield item
                                elif isinstance(item,dict) and isinstance(item.get('url'),str): yield item['url']
                for item in obj.values():
                    if isinstance(item,(list,dict)): yield from walk(item)
        return list(walk(self.ld))
    @property
    def title(self):
        unique=set(self.titles)
        return self.titles[0] if len(unique)==1 else ''
    @property
    def developer(self):
        # The first validated developer reference was the previous rule; retain it.
        return self.developers[0] if self.developers else ''

def official_icon_url(value):
    if not isinstance(value,str): return ''
    # Google CDN may use s/w/h, long combined transforms and -rw/-rj.
    # Match only the exact CDN host and opaque artwork token, never arbitrary URL/redirect.
    m=re.fullmatch(r'https://play-lh[.]googleusercontent[.]com/([A-Za-z0-9_-]+)(?:=(?:s[0-9]{1,4}|w[0-9]{1,4}-h[0-9]{1,4})(?:-[A-Za-z0-9]{1,12}){0,6})?',value)
    return 'https://play-lh.googleusercontent.com/'+m.group(1)+'=w512-h512' if m else ''

def choose_official_play_icon(parser,row,valid_url,artwork_token):
    original=row.get('url','')
    def accepted(values):
        return {u for value in values if (u:=official_icon_url(value)) and valid_url('Google Play',u)}
    explicit=accepted(parser.structured_images(row['package'])+parser.icon_images)
    og=accepted(parser.og_images)
    candidates=explicit|og|accepted(parser.images)
    matching=sorted(v for v in candidates if artwork_token(v)==artwork_token(original))
    if matching: return 'store_listing_matched',matching[0]
    # A replacement must be unambiguous on the exact canonical app page.
    if len(explicit)==1: return 'official_artwork_verified',next(iter(explicit))
    if not explicit and len(og)==1: return 'official_artwork_verified',next(iter(og))
    return ('artwork_ambiguous' if explicit or og else 'artwork_metadata_missing'),''

APP_PNG = 'https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Personal-Icon-Libraries/Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/'
PERSONAL = 'https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Personal-Icon-Libraries/'
CACHE_ROOTS=(APP_PNG,PERSONAL+'Google-Series/Local-Icon-Assets/Google-Play-Assets/',*(PERSONAL+'Apple-Series/Local-Icon-Assets/Apple-'+kind+'-Assets/' for kind in ('Flags','Emoji')))
APP_KEY = re.compile('(?:'+'|'.join(map(re.escape,CACHE_ROOTS))+r')[a-f0-9]{64}[.]png')

def app_urls(obj, digests=None):
    """Version public rows only. Internal paths and source metadata stay canonical."""
    if not isinstance(obj,dict):
        return obj
    out = obj.copy()
    for group,key in [('icons','url'),('records','selectable_url')]:
        rows=obj.get(group)
        if not isinstance(rows,list):
            continue
        changed=None
        for i,row in enumerate(rows):
            url=row.get(key) if isinstance(row,dict) else None
            if not isinstance(url,str) or not url.startswith(CACHE_ROOTS):
                continue
            path,sep,query=url.partition('?')
            if not APP_KEY.fullmatch(path) or (sep and not re.fullmatch('v=[0-9a-f]{64}',query)):
                raise ValueError('Invalid versioned asset URL')
            if digests is None:
                target=path
            else:
                sha=digests[path]
                if not re.fullmatch('[0-9a-f]{64}',sha):
                    raise ValueError('Invalid versioned asset digest')
                target=path+'?v='+sha
            if url!=target:
                if changed is None:
                    changed=list(rows)
                changed[i]={**row,key:target}
        if changed is not None:
            out[group]=changed
    return out

def author_queue(old, records, priority=()):
    # Reserve at least 60 slots for the oldest entries, even with persistent errors.
    retry = [u for u in old if records.get(u, {}).get('status') in
             ('network_unverified', 'not_found', 'invalid_image')]
    first = [u for u in priority if u in retry]
    urgent = list(dict.fromkeys(first + retry))[:180]
    return list(dict.fromkeys(urgent + old[:240]))[:240]


def author_plan(old, new, records, targets, day):
    """Use the last published UTC result only for confirmed missing originals."""
    held = {u for u in old + new if records.get(u, {}).get('status') == 'not_found'
            and records[u].get('checked_at', '')[:10] == day}
    existing = author_queue([u for u in old if u not in held], records, targets)
    incoming = [u for u in new if u not in held][:200]
    return existing + incoming, held


def saved_review(item, previous, held):
    """Use diagnostics only for an unchanged original/candidate pair, never admission."""
    if item['old'] not in held or item['status'] != 'not_found' or not item['candidate']:
        return None
    if any(previous.get(k) != item[k] for k in ('old', 'candidate', 'status')):
        return None
    if previous.get('candidate_status') not in ('manual_review','below_160','unverified'):
        return None
    return {**item, **{k: previous[k] for k in ('candidate_status', 'size', 'checked_at')
                       if k in previous}}


def author_probe_batch(pairs, start, limit, excluded):
    batch = []
    for i in range(len(pairs)):
        pair = pairs[(start+i) % len(pairs)]
        if pair[1] in excluded:
            continue
        batch.append(pair)
        if len(batch) == limit:
            break
    return batch


def author_review(records,owners):
    groups={}
    for url,row in records.items():
        key=(owners[url],urlsplit(url).path.rsplit('/',1)[-1].casefold())
        if row.get('status')=='verified' and min(row.get('width',0),row.get('height',0))>=160:
            groups.setdefault(key,[]).append(url)
    result=[]
    for url,row in sorted(records.items()):
        if row.get('status')!='below_160':
            continue
        key=(owners[url],urlsplit(url).path.rsplit('/',1)[-1].casefold())
        for candidate in sorted(groups.get(key,[]))[:2]:
            result.append({'old':url,'candidate':candidate,'status':'manual_review'})
    return result[:200]

SURGE_NAME = re.compile(r'surge-[A-Za-z0-9_-]+-[0-9a-f]{16}\.png')

def move_surge(old_dir, target_dir, prefix, prior_rows, registry, verify, expected=6746):
    """Migrate only the verified snapshot. Later builds read the personal registry."""
    old={r['url'][len(prefix):]:r['name'] for r in prior_rows if r['url'].startswith(prefix+'surge-')}
    files={p.name for p in old_dir.glob('surge-*.png')}
    if files!=set(old) or (registry is not None and old):
        raise ValueError('Inconsistent Surge source inventory')
    entries=registry if registry is not None else {n:{'name':v} for n,v in old.items()}
    if not isinstance(entries,dict) or len(entries)!=expected:
        raise ValueError('Incomplete Surge registration')
    result={}
    seen=set()
    for name,item in sorted(entries.items()):
        if not SURGE_NAME.fullmatch(name):
            raise ValueError('Unsafe Surge filename')
        title=re.fullmatch(r'(.+) · Icons8-Flat-Color( [0-9]+)?',item['name'])
        if not title:
            raise ValueError('Invalid Surge snapshot label')
        if old:
            src=old_dir/name
            verify(src)
            sha=hashlib.sha256(src.read_bytes()).hexdigest()
        else:
            sha=item['sha256']
        if not re.fullmatch('[a-f0-9]{64}',sha) or sha in seen:
            raise ValueError('Duplicate or invalid Surge digest: '+name)
        seen.add(sha)
        dest=target_dir/(sha+'.png')
        if dest.is_symlink():
            raise ValueError('Unsafe Surge destination')
        if old:
            if dest.exists():
                raise ValueError('Existing personal file would be overwritten')
            src.rename(dest)
        verify(dest)
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=sha:
            raise ValueError('Surge target mismatch')
        result[name]={'name':item['name'],'sha256':sha,'label':title[1]+' · Surge'+(title[2] or '')}
    return result

def separate_surge(registry,personal,system,expected=6746):
    """Relocate only registered content from the shared personal PNG directory."""
    if not isinstance(registry,dict) or len(registry)!=expected:
        raise ValueError('Invalid Surge registry count')
    if personal.is_symlink() or system.is_symlink() or personal==system:
        raise ValueError('Unsafe Surge directory')
    names=set()
    for key,row in registry.items():
        sha=row['sha256']
        if not SURGE_NAME.fullmatch(key) or not re.fullmatch('[a-f0-9]{64}',sha):
            raise ValueError('Bad Surge registration')
        names.add(sha+'.png')
    if len(names)!=expected:
        raise ValueError('Duplicate Surge digest')
    system.mkdir(exist_ok=True)
    existing={p.name for p in system.iterdir()}
    if existing and existing!=names:
        raise ValueError('Partial or unexpected Surge directory')
    for name in names:
        old,new=personal/name,system/name
        if old.is_symlink() or new.is_symlink() or old.exists()==new.exists():
            raise ValueError('Missing or duplicated Surge asset: '+name)
        source=new if existing else old
        if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest()!=name[:-4]:
            raise ValueError('Surge content mismatch')
    if not existing:
        for name in names:
            (personal/name).rename(system/name)
    return names

# Only PNGs move. Manifest and registration paths are stable.
SERIES_DIRS = {
    'Apple-Series/Current-Icon-Libraries/Apple-App-Store-Current-Assets/':'Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/',
    'Apple-Series/Current-Icon-Libraries/Apple-Emoji-Assets/':'Apple-Series/Local-Icon-Assets/Apple-Emoji-Assets/',
    'Apple-Series/Current-Icon-Libraries/Apple-Flags-Assets/':'Apple-Series/Local-Icon-Assets/Apple-Flags-Assets/',
    'Google-Series/Local-Icon-Assets/':'Google-Series/Local-Icon-Assets/Google-Play-Assets/',
}
SERIES_FILE=re.compile(r'[0-9a-f]{64}\.png')
OLD_SERIES_PATH=re.compile(r'Personal-Icon-Libraries/('+'|'.join(map(re.escape,SERIES_DIRS))+r')(?=[0-9a-f]{64}\.png)')

def normalize_series(text):
    return OLD_SERIES_PATH.sub(lambda m:'Personal-Icon-Libraries/'+SERIES_DIRS[m[1]],text)

def relocate_series(root, publish=False):
    from pathlib import Path
    root=Path(root)/'Personal-Icon-Libraries'
    moved=[]
    for old,new in SERIES_DIRS.items():
        src=root/old
        dst=root/new
        if any(p.is_symlink() for p in (src,dst,*src.parents,*dst.parents)):
            raise ValueError('Unsafe series directory')
        sources=sorted(src.glob('*.png'))
        if not publish:
            dst.mkdir(parents=True,exist_ok=True)
        if not dst.is_dir():
            raise ValueError('Missing series destination')
        for path in sources:
            target=dst/path.name
            if not SERIES_FILE.fullmatch(path.name) or path.is_symlink() or target.is_symlink() or not path.is_file():
                raise ValueError('Unsafe series PNG')
            if publish:
                if not target.is_file() or path.read_bytes()!=target.read_bytes():
                    raise ValueError('Series bytes differ: '+str(path))
                path.unlink()
            else:
                if target.exists():
                    raise ValueError('Refusing to overwrite series asset')
                path.rename(target)
            moved.append(str(path))
        if not any(dst.glob('*.png')) or any(src.glob('*.png')):
            raise ValueError('Incomplete series move: '+old)
        print('Series PNG relocation:',new,len(sources))
    return moved

def transport_url(url):
    """Encode non-ASCII only after source validation. Keep existing escapes."""
    from urllib.parse import quote
    return ''.join(c if c.isascii() else quote(c) for c in url)

def capacity_margin(item):
    used,limit=item['used'],item['limit']
    return {key:max(0,(limit*p+9)//10-used) for p,key in
            [(7,'until_watch'),(8,'until_warning'),(9,'until_critical')]}

def cache_audit(previous,current):
    def versions(urls):
        return {u[:-67]:u[-64:] for u in urls if re.search(r'[?]v=[0-9a-f]{64}$',u)}
    old,new=versions(previous),versions(current)
    shared=old.keys() & new.keys()
    stable=sum(old[k]==new[k] for k in shared)
    return dict(stable=stable,changed=len(shared)-stable,added=len(new.keys()-old.keys()),
                removed=len(old.keys()-new.keys()))

def track_failures(old,checked):
    for url,row in checked.items():
        if row['status']!='not_found': continue
        prev=old.get(url,{})
        day=row['checked_at'][:10]
        if prev.get('status')!='not_found':
            row.update(first_missing_day=day,missing_days=1)
        else:
            last=prev['checked_at'][:10]
            row.update(first_missing_day=prev.get('first_missing_day',last),
                       missing_days=prev.get('missing_days',1)+int(day>last))


def apple_canonical_target(paths, transformed, prior_targets, published):
    """Select among byte-identical files after grouping by actual PNG digest."""
    return min(paths, key=lambda p: (
        p not in transformed, p not in prior_targets,
        'Apple-Flags-Assets/' not in p, 'Apple-App-Store-Assets/' not in p,
        p not in published, p))


CACHE_OWNERS = dict(zip(CACHE_ROOTS, ('Apple-App-Store', 'Google-Play', 'Apple-Flags', 'Apple-Emoji')))


def series_path_audit(previous, current):
    """Protect published paths within each platform. Emoji may share a Flags URL."""
    def by_digest(urls):
        result = {}
        for url in urls:
            if not url.startswith(CACHE_ROOTS):
                continue
            path, sep, version = url.partition('?v=')
            if not sep or not APP_KEY.fullmatch(path) or not re.fullmatch('[0-9a-f]{64}', version):
                raise ValueError('Invalid versioned cache entry')
            owner = CACHE_OWNERS[path.rsplit('/',1)[0]+'/']
            key = ('Google' if owner == 'Google-Play' else 'Apple', version)
            if key in result and result[key][1] != path:
                raise ValueError('Multiple published paths for identical series bytes')
            result[key] = (owner, path)
        return result
    old, new = by_digest(previous), by_digest(current)
    stats = {o:dict(stable=0, added=0, removed=0) for o in CACHE_OWNERS.values()}
    for key, (owner,path) in old.items():
        if key in new and new[key][1] != path:
            raise ValueError('Unchanged '+owner+' PNG moved: '+path+' -> '+new[key][1])
        stats[owner]['stable' if key in new else 'removed'] += 1
    for key in new.keys() - old.keys():
        stats[new[key][0]]['added'] += 1
    return stats


def app_path_audit(previous, current):
    return series_path_audit(previous,current)['Apple-App-Store']


def source_counts(rows, excluded=()):
    """Distinguish shared flag references from duplicate source rows."""
    urls = [r['url'] for r in rows if r['url'] not in excluded]
    unique = len(set(urls))
    return dict(input_rows=len(rows), shared_rows=len(rows)-len(urls),
                unique_sources=unique, duplicate_rows=len(urls)-unique)


def refresh_plan(keys, state, now, elapsed):
    """Schedule previously cached IDs only. New IDs always take precedence in Build."""
    import math
    from surge_apple_lookup import retry_delay
    if not isinstance(state,dict) or not set(state).issubset(keys):
        raise ValueError('Invalid Apple refresh key')
    for row in state.values():
        if (not isinstance(row,dict) or type(row.get('at')) is not int or
                not 0 < row['at'] <= now or type(row.get('ok')) is not bool):
            raise ValueError('Invalid Apple refresh time or result')
    # Use start-to-start time. Count registrations separately from paced HTTP calls.
    target = max(60, math.ceil(len(keys) * min(elapsed, 72*3600) / (72*3600)))
    unknown, failed, due = [], [], []
    for key in keys:
        if key not in state:
            unknown.append(key)
        elif not state[key]['ok']:
            if now-state[key]['at'] >= retry_delay(state[key]):
                failed.append(key)
        elif now-state[key]['at'] >= 24*3600:
            due.append(key)
    failed.sort(key=lambda k:state[k]['at'])
    due.sort(key=lambda k:state[k]['at'])
    urgent = min(90,target//4,len(failed))
    budget = min(360, target+urgent)
    queue = failed[:urgent] + unknown + due + failed[urgent:]
    return queue[:budget], dict(budget=budget, eligible=len(queue), not_yet_checked=len(unknown),
                                retry_due=len(failed), cooling=len(keys)-len(queue),
                                interval_seconds=elapsed, target=target)


def trend_start(samples, key, byte_metric):
    # Release #300 finished URL and folder migration. Keep earlier count samples.
    floor = '2026-12-26T01:06:49Z' if byte_metric else ''
    return next((s for s in samples if s['at'] >= floor and key in s['values']), None)


def stable_app_primary(proposed, previous):
    """Lookup order cannot select a different region for the same published artwork."""
    if not previous:
        return proposed
    old = previous.split(' · Aliases: ',1)[0]
    new = proposed.split(' · Aliases: ',1)[0]
    # When artwork becomes historical or current, let the current role be displayed.
    if (' · History ' in old) != (' · History ' in new):
        return proposed
    return old


def capacity_watchlist(report, previous):
    """Separate measured levels from a seven-day planning signal, without changing limits."""
    notices = {}
    prior = previous.get('capacity_watchlist', {})
    for section in ('counts', 'json_bytes'):
        unit = 'bytes' if section == 'json_bytes' else 'items'
        margin = 256*1024 if unit == 'bytes' else 100
        for key, item in report[section].items():
            level = item['level']
            forecast = report['forecast_utc'][key]
            daily = forecast['daily_growth']
            target = next((p for p in (70, 80, 90) if item['used']*100 < item['limit']*p), None)
            gap = (item['limit']*target+99)//100-item['used'] if target else None
            approaching = bool(gap and (gap <= margin or (daily and daily > 0 and gap <= 7*daily)))
            if level == 'normal' and not approaching:
                continue
            old = prior.get(key, {})
            near = target if approaching else None
            notices[key] = dict(level=level, unit=unit, next_percent=target, remaining=gap,
                                expected_utc=forecast.get(str(target)), near_percent=near,
                                changed=(level, near) != (old.get('level'), old.get('near_percent')))
    return notices
