import ast
import copy
import re
import unittest
from pathlib import Path
from surge_icon_maintenance import (
    OfficialPlayIdentity, choose_official_play_icon, official_icon_url,
    pack_candidates, unpack_candidates, split_candidates, shard_sizes, SHARDS,
    json_blob, MAX_BYTES
)

def valid(source,u):
    return bool(re.fullmatch(r'https://play-lh[.]googleusercontent[.]com/[A-Za-z0-9_-]+=w512-h512',u))
def token(u):
    return u.split('=')[0]
def parse(body,package='com.example.app'):
    p=OfficialPlayIdentity()
    p.feed('<link rel="canonical" href="https://play.google.com/store/apps/details?id='+package+'">'
        '<meta property="og:title" content="Example - Apps on Google Play">'
        '<a href="/store/apps/developer?id=Example">Example</a>'+body)
    return p

class IdentityTests(unittest.TestCase):
    row={'package':'com.example.app','url':'https://play-lh.googleusercontent.com/old=w512-h512'}
    def test_exact_app_and_transform(self):
        p=parse('<img alt="Icon image" src="https://play-lh.googleusercontent.com/old=s180-rw-no">')
        self.assertTrue(p.exact_app(self.row['package']))
        self.assertFalse(p.exact_app('com.other.app'))
        self.assertTrue(p.developer)
        self.assertEqual(choose_official_play_icon(p,self.row,valid,token),('store_listing_matched',self.row['url']))
    def test_stale_chart_and_ambiguous(self):
        p=parse('<meta property="og:image" content="https://play-lh.googleusercontent.com/poster=s180">'
                '<img alt="Icon image" src="https://play-lh.googleusercontent.com/new=w240-h240-rw">')
        self.assertEqual(choose_official_play_icon(p,self.row,valid,token),('official_artwork_verified','https://play-lh.googleusercontent.com/new=w512-h512'))
        p.feed('<img alt="Icon image" src="https://play-lh.googleusercontent.com/second=s240">')
        self.assertEqual(choose_official_play_icon(p,self.row,valid,token),('artwork_ambiguous',''))
    def test_jsonld_requires_exact_package(self):
        p=parse('<script type="application/ld+json">{"@type":"SoftwareApplication","url":"https://play.google.com/store/apps/details?id=com.example.app","image":"https://play-lh.googleusercontent.com/new=s250"}</script>')
        self.assertEqual(choose_official_play_icon(p,self.row,valid,token)[0],'official_artwork_verified')
        self.assertEqual(choose_official_play_icon(p,dict(self.row,package='com.other.app'),valid,token)[0],'artwork_metadata_missing')
    def test_untrusted_urls_and_canonical_conflict(self):
        for url in ('https://play-lh.googleusercontent.com.evil.test/x=s160','http://play-lh.googleusercontent.com/x=s160','https://play-lh.googleusercontent.com/x?foo=bar','https://play-lh.googleusercontent.com/x/y=s160'):
            self.assertEqual(official_icon_url(url),'')
        p=parse('<link rel="canonical" href="https://play.google.com/store/apps/details?id=com.other.app">')
        self.assertFalse(p.exact_app(self.row['package']))

class CandidateTests(unittest.TestCase):
    def test_legacy_migration_and_roundtrip(self):
        rows=[{'package':f'com.example.app{i}','url':f'https://play-lh.googleusercontent.com/i{i}=w512-h512','identity_status':'unverified','unicode':'中文'} for i in range(9259)]
        legacy={'candidates':rows,'chart_cursor':3}
        restored=unpack_candidates(legacy,lambda _:None)
        self.assertEqual(restored['candidates'],rows)
        manifest,parts=pack_candidates(rows,3,{}, {'zero_success_rounds':1})
        self.assertEqual(len(parts),SHARDS)
        self.assertEqual(manifest['candidate_count'],9259)
        loaded=unpack_candidates(manifest,parts.get)['candidates']
        self.assertEqual({(r['package'],r['url']):r for r in loaded},{(r['package'],r['url']):r for r in rows})
        self.assertLess(max(shard_sizes(rows)),MAX_BYTES)
        self.assertTrue(all(len(json_blob(part))<MAX_BYTES for part in parts.values()))
        bad=copy.deepcopy(parts)
        key=next(k for k,v in bad.items() if v['candidates'])
        bad[key]['candidates'][0]['identity_status']='tampered'
        with self.assertRaises(ValueError): unpack_candidates(manifest,bad.get)
        with self.assertRaises(ValueError): unpack_candidates(manifest,lambda _:None)
    def test_manifest_rejects_path_and_count_changes(self):
        m,parts=pack_candidates([],0,{}, {})
        m['shards'][0]['path']='../../unsafe.json'
        with self.assertRaises(ValueError): unpack_candidates(m,parts.get)
    def test_count_limit_no_truncation(self):
        with self.assertRaises(ValueError): pack_candidates([{}]*50001,0,{}, {})

class WorkflowTests(unittest.TestCase):
    def test_google_owner_pause_guards(self):
        root=Path(__file__).resolve().parents[2]
        w=(root/'.github/workflows/BuildIcons.yml').read_text()
        rules=(root/'Icon/ICON-LIBRARY-MANAGEMENT-RULES.md').read_text()
        for marker in ('GOOGLE_NEW_ICONS_PAUSED = True', 'google_promotion_paused=GOOGLE_NEW_ICONS_PAUSED or', 'google_discovery_paused=google_promotion_paused or', 'artwork_queue=[] if GOOGLE_NEW_ICONS_PAUSED else', 'identity_queue=[] if GOOGLE_NEW_ICONS_PAUSED else', "identity_stop_reason='owner_paused' if GOOGLE_NEW_ICONS_PAUSED else", 'if GOOGLE_NEW_ICONS_PAUSED and (google_discovery_found or promoted_google or google_new or set(candidate_map)!=prior_candidate_keys)', "'google_new_icons_owner_paused':GOOGLE_NEW_ICONS_PAUSED"):
            self.assertIn(marker,w)
        self.assertIn('Google 新增暂停',rules)
    def test_safety_and_rule_consistency(self):
        root=Path(__file__).resolve().parents[2]
        w=(root/'.github/workflows/BuildIcons.yml').read_text()
        rules=(root/'Icon/ICON-LIBRARY-MANAGEMENT-RULES.md').read_text()
        for marker in ('migration_window=False','Global permanent deletion validation: PASS','Local physical asset/history one-to-one coverage: PASS','App Store selectable rounded square coverage: PASS','Regional strategy exact selectable names: PASS','Full subscription coverage: PASS','Apple flag search identity coverage: PASS','sha256','git diff --quiet "$build_base_sha" FETCH_HEAD -- Icon','.github/scripts/surge_icon_maintenance.py'):
            self.assertIn(marker,w)
        for key,text in [('MAX_APPS','登记上限 10000'),('MAX_APPLE_HISTORY','Apple 历史版本 20000'),('MAX_HISTORY','Google 历史状态 12000')]:
            m=re.search(r'^\s*'+key+r'\s*=\s*(\d+)',w,re.M)
            self.assertIsNotNone(m)
            self.assertIn(m.group(1),text)
            self.assertIn(text,rules)
        self.assertNotIn('登记上限 3000',rules)
        for code in re.findall(r"(?ms)^          python3 - <<'PY'\n(.*?)^          PY$",w):
            import textwrap
            ast.parse(textwrap.dedent(code))

class ApplePublication(unittest.TestCase):
    def test_version_roundtrip(self):
        from surge_icon_maintenance import APP_PNG,app_urls
        p=APP_PNG+'a'*64+'.png'
        src={'icons':[{'url':p},{'url':'https://other.example/a.png'}],'records':[{'selectable_url':p,'original_remote_url':'source'}]}
        a=app_urls(src,{p:'b'*64})
        self.assertEqual(a['icons'][0]['url'],p+'?v='+'b'*64)
        self.assertEqual(a['records'][0]['selectable_url'],a['icons'][0]['url'])
        self.assertEqual(app_urls(a),src)
        self.assertEqual(app_urls(a,{p:'b'*64}),a)
        self.assertNotEqual(app_urls(src,{p:'c'*64}),a)
        self.assertEqual(src['icons'][1],a['icons'][1])
        with self.assertRaises(ValueError): app_urls({'icons':[{'url':p+'?v=bad'}]})
        with self.assertRaises(KeyError): app_urls(src,{})
    def test_author_review(self):
        from surge_icon_maintenance import author_queue,author_review
        rows={'a/foo.png':{'status':'below_160'},'b/foo.png':{'status':'verified','width':160,'height':160},'late':{'status':'network_unverified'}}
        self.assertEqual(author_queue(list(rows),rows)[0],'late')
        self.assertEqual(author_review(rows,{u:u for u in rows}),[])
        self.assertEqual(author_review(rows,dict.fromkeys(rows,'one'))[0]['candidate'],'b/foo.png')


class LibraryMigration(unittest.TestCase):
    def test_cache_scope(self):
        from surge_icon_maintenance import CACHE_ROOTS,app_urls
        paths=[root+'a'*64+'.png' for root in CACHE_ROOTS]
        src={'icons':[{'url':u} for u in paths]+[{'url':'https://other.example/icon.png'}]}
        out=app_urls(src,dict.fromkeys(paths,'b'*64))
        self.assertEqual(len(paths),4)
        self.assertEqual(app_urls(out),src)
        for row in out['icons'][:-1]:
            self.assertTrue(row['url'].endswith('?v='+'b'*64))
        self.assertEqual(out['icons'][-1],src['icons'][-1])

    def test_transfer_repeat_and_corruption(self):
        import tempfile
        from surge_icon_maintenance import move_surge
        with tempfile.TemporaryDirectory() as d:
            old=Path(d)/'old'
            new=Path(d)/'new'
            old.mkdir()
            new.mkdir()
            name='surge-Chair-'+'1'*16+'.png'
            (old/name).write_bytes(b'snapshot')
            rows=[{'url':'old/'+name,'name':'Chair · Icons8-Flat-Color 2'}]
            check=lambda p:self.assertTrue(p.is_file())
            registry=move_surge(old,new,'old/',rows,None,check,1)
            self.assertEqual(registry[name]['label'],'Chair · Surge 2')
            self.assertEqual(move_surge(old,new,'old/',[],registry,check,1),registry)
            next(new.iterdir()).write_bytes(b'changed')
            with self.assertRaises(ValueError):
                move_surge(old,new,'old/',[],registry,check,1)


class SeparateSurgeTests(unittest.TestCase):
    def test_isolated_and_idempotent(self):
        from surge_icon_maintenance import separate_surge
        import tempfile,hashlib
        with tempfile.TemporaryDirectory() as d:
            personal=Path(d)/'Local-Icon-Assets'
            system=Path(d)/'Surge-System-Assets'
            personal.mkdir()
            sha=hashlib.sha256(b'system').hexdigest()
            name=sha+'.png'
            registry={'surge-Test-0123456789abcdef.png':{'sha256':sha}}
            (personal/'keep.png').write_bytes(b'keep')
            (personal/name).write_bytes(b'bad')
            with self.assertRaises(ValueError):
                separate_surge(registry,personal,system,1)
            (personal/name).write_bytes(b'system')
            for _ in range(2):
                self.assertEqual(separate_surge(registry,personal,system,1),{name})
            self.assertEqual((system/name).read_bytes(),b'system')
            self.assertEqual((personal/'keep.png').read_bytes(),b'keep')
            (personal/name).write_bytes(b'system')
            with self.assertRaises(ValueError):
                separate_surge(registry,personal,system,1)


class SeriesFolderTests(unittest.TestCase):
    def test_relocation(self):
        from surge_icon_maintenance import SERIES_DIRS,normalize_series,relocate_series
        from tempfile import TemporaryDirectory
        import shutil
        with TemporaryDirectory() as tmp:
            stage=Path(tmp)/'stage'
            root=stage/'Personal-Icon-Libraries'
            png='a'*64+'.png'
            for old,new in SERIES_DIRS.items():
                (root/old).mkdir(parents=True)
                (root/old/png).write_bytes(old.encode())
                orig='Personal-Icon-Libraries/'+old+png+'?v='+'f'*64
                expected=orig.replace(old,new)
                self.assertEqual(normalize_series(orig),expected)
                self.assertEqual(normalize_series(expected),expected)
            publish=Path(tmp)/'publish'
            shutil.copytree(stage,publish)
            self.assertEqual(len(relocate_series(stage)),4)
            self.assertEqual(relocate_series(stage),[])
            shutil.copytree(stage,publish,dirs_exist_ok=True)
            self.assertEqual(len(relocate_series(publish,True)),4)
            self.assertEqual(relocate_series(publish,True),[])
            for old,new in SERIES_DIRS.items():
                self.assertEqual((root/new/png).read_bytes(),old.encode())
                (root/old/png).write_bytes(b'corrupt')
            with self.assertRaises(ValueError): relocate_series(stage,True)
            with self.assertRaises(ValueError): relocate_series(stage)

class MaintenanceTests(unittest.TestCase):
    def test_transport(self):
        from surge_icon_maintenance import transport_url
        u='https://raw.githubusercontent.com/a/b/main/%20副本.png'
        self.assertEqual(transport_url(u),u.replace('副本','%E5%89%AF%E6%9C%AC'))
        self.assertEqual(transport_url(transport_url(u)),transport_url(u))
    def test_capacity(self):
        from surge_icon_maintenance import capacity_margin
        self.assertEqual(capacity_margin(dict(used=79,limit=100)),dict(until_watch=0,until_warning=1,until_critical=11))
    def test_cache(self):
        from surge_icon_maintenance import cache_audit
        a='a?v='+'0'*64
        self.assertEqual(cache_audit([a,'b'+a],[a,'b'+a[:-1]+'1']),dict(stable=1,changed=1,added=0,removed=0))
    def test_failures(self):
        from surge_icon_maintenance import track_failures
        prior={}
        for day,n in [('01',1),('01',1),('02',2)]:
            new={'u':dict(status='not_found',checked_at='2026-12-'+day)}
            track_failures(prior,new)
            self.assertEqual(new['u']['missing_days'],n)
            prior=new


class StabilityTests(unittest.TestCase):
    def test_published_path_wins_over_smaller_new_name(self):
        from surge_icon_maintenance import apple_canonical_target
        old='Apple-App-Store-Assets/74877c.png'
        new='Apple-App-Store-Assets/30597d.png'
        for paths in ([old,new],[new,old]):
            self.assertEqual(apple_canonical_target(paths,set(),set(),{old}),old)
            self.assertEqual(apple_canonical_target(paths,set(),set(),set()),new)
            self.assertEqual(apple_canonical_target(paths,set(),{old},set()),old)
            self.assertEqual(apple_canonical_target(paths,{new},{old},{old}),new)
        flag='Apple-Flags-Assets/ffff.png'
        self.assertEqual(apple_canonical_target([old,flag],set(),set(),{old}),flag)

    def test_app_path_guard(self):
        from surge_icon_maintenance import APP_PNG,app_path_audit
        old=APP_PNG+'7'*64+'.png?v='+'8'*64
        new=APP_PNG+'3'*64+'.png?v='+'8'*64
        other=new[:-1]+'9'
        self.assertEqual(app_path_audit([old,'https://other/'],[old,other]),dict(stable=1,added=1,removed=0))
        with self.assertRaises(ValueError): app_path_audit([old],[new])
        with self.assertRaises(ValueError): app_path_audit([old],[old,new])
        with self.assertRaises(ValueError): app_path_audit([old],[old[:-1]])

    def test_byte_baseline_and_margins(self):
        from surge_icon_maintenance import trend_start,capacity_margin
        samples=[dict(at=t,values={'file':i}) for i,t in enumerate(['2026-12-25T00:00:00Z','2026-12-26T01:06:49Z'])]
        self.assertIs(trend_start(samples,'file',True),samples[1])
        self.assertIs(trend_start(samples,'file',False),samples[0])
        self.assertIsNone(trend_start(samples[:1],'file',True))
        self.assertEqual(capacity_margin(dict(used=8632439,limit=MAX_BYTES))['until_watch'],175600)

class AuthorDailyTests(unittest.TestCase):
    def test_repeat_and_rollover(self):
        from surge_icon_maintenance import author_plan
        missing=dict(status='not_found',checked_at='2026-12-27T23:59:59Z')
        rows={'old':missing,'new':missing,'temp':dict(missing,status='network_unverified')}
        args=(['old','temp','ok'],['new','fresh'],rows,{'old':None})
        batch,held=author_plan(*args,'2026-12-27')
        self.assertEqual(held,{'old','new'})
        self.assertEqual(batch,['temp','ok','fresh'])
        batch,held=author_plan(*args,'2026-12-28')
        self.assertFalse(held)
        self.assertEqual(batch,['old','temp','ok','new','fresh'])

    def test_review_scope(self):
        from surge_icon_maintenance import saved_review
        item=dict(old='old',candidate='other',status='not_found')
        prev=dict(item,candidate_status='below_160',size=[144,144])
        self.assertEqual(saved_review(item,prev,{'old'}),prev)
        self.assertIsNone(saved_review(item,prev,set()))
        self.assertIsNone(saved_review(dict(item,candidate='changed'),prev,{'old'}))
        self.assertIsNone(saved_review(dict(item,status='verified'),prev,{'old'}))
        self.assertIsNone(saved_review(item,{}, {'old'}))

    def test_rotation_with_many_retries(self):
        from surge_icon_maintenance import author_plan
        old=[str(i) for i in range(600)]
        rows={u:dict(status='not_found',checked_at='2026-12-26T00:00:00Z') for u in old[100:]}
        batch,held=author_plan(old,[],rows,{'599':None},'2026-12-27')
        self.assertEqual(len(set(batch)),240)
        self.assertEqual(batch[0],'599')
        self.assertTrue(set(old[:60]).issubset(batch))

    def test_head_rotation(self):
        from surge_icon_maintenance import author_probe_batch
        pairs=[('a',x) for x in 'abcdef']
        self.assertEqual(author_probe_batch(pairs,5,3,{'f','a','c'}),[pairs[1],pairs[3],pairs[4]])
        self.assertEqual(author_probe_batch([],0,3,set()),[])
        self.assertEqual(author_probe_batch(pairs,1,180,set('abcdef')),[])


class ReleaseTests(unittest.TestCase):
    def test_history_split_and_corrupt(self):
        from surge_icon_release import LEDGER, VERSIONS, pack_history, unpack_history, part_names
        from unittest.mock import patch
        for path,doc in [(LEDGER,dict(schema_version=3,records=[{'source_records':[dict(name=str(i))]} for i in range(19)],unmapped_source_records=[{'name':'曾用名'}])),
                         (VERSIONS,dict(name='记录',apps={str(i):[i] for i in range(11)},archived_icons=['a'],local_assets=[]))]:
            raw=json_blob(doc)
            self.assertEqual(pack_history(path,raw),{path:raw})
            parts=pack_history(path,raw,True)
            self.assertEqual(unpack_history(path,parts[path],parts.__getitem__),doc)
            first=part_names(path)[0]
            self.assertEqual(len(parts),5)
            bad=dict(parts)
            bad[first]+=b' '
            with self.assertRaises(ValueError): unpack_history(path,parts[path],bad.__getitem__)
            with self.assertRaises(KeyError): unpack_history(path,parts[path],{}.__getitem__)
            for field,invalid in [('path','../outside.json'),('sha256','bad')]:
                import json
                manifest=json.loads(parts[path])
                manifest['parts'][0][field]=invalid
                with self.assertRaises(ValueError): unpack_history(path,json_blob(manifest),parts.__getitem__)
            with patch('surge_icon_release.MAX_BYTES',1):
                with self.assertRaises(ValueError): pack_history(path,raw)

    def test_automatic_split(self):
        from surge_icon_release import LEDGER, pack_history, read_history
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        doc=dict(records=[dict(i=i,x='x'*80) for i in range(100)],unmapped_source_records=[])
        raw=json_blob(doc)
        with TemporaryDirectory() as tmp, patch('surge_icon_release.MAX_BYTES', len(raw)*10//7):
            root=Path(tmp)
            parts=pack_history(LEDGER,raw)
            self.assertEqual(len(parts),5)
            (root/LEDGER).parent.mkdir(parents=True)
            for k,v in parts.items(): (root/k).write_bytes(v)
            self.assertEqual(read_history(root,LEDGER),(doc,True))
            (root/(LEDGER[:-5]+'.part-07.json')).write_text('{}')
            with self.assertRaises(ValueError): read_history(root,LEDGER)

    def test_delta_round_trip(self):
        import subprocess
        from tempfile import TemporaryDirectory
        from surge_icon_release import make_bundle, restore_bundle, verify_release, BASE_FILE, CLEANUP
        with TemporaryDirectory() as tmp:
            repo=Path(tmp)/'build'
            repo.mkdir()
            icon=repo/'Icon'
            (icon/'Workflow-Data').mkdir(parents=True)
            (icon/'All.json').write_text('old')
            (icon/'unchanged.png').write_bytes(b'stable')
            def git(*args):
                return subprocess.check_output(['git', *args],cwd=repo,text=True).strip()
            git('init','-q')
            git('add','Icon')
            git('-c','user.name=Test','-c','user.email=test@example.org','commit','-qm','test')
            base=git('rev-parse','HEAD')
            folder=Path(tmp)/'delta'
            published=Path(tmp)/'publish'
            import shutil
            shutil.copytree(icon,published)
            (icon/'All.json').write_text('new')
            (icon/BASE_FILE).write_text(base+'\n')
            (icon/CLEANUP).write_text('{}')
            asset='Personal-Icon-Libraries/Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/'+'a'*64+'.png'
            (icon/asset).parent.mkdir(parents=True)
            (icon/asset).write_bytes(b'new-image')
            sha=make_bundle(repo,folder,base)
            self.assertEqual(len(list(folder.glob('*.bin'))),4)
            self.assertNotIn('unchanged.png',(folder/'manifest.json').read_text())
            with self.assertRaises(ValueError): restore_bundle(published,folder,sha,'bad')
            with self.assertRaises(ValueError): restore_bundle(published,folder,'bad',base)
            restore_bundle(published,folder,sha,base)
            allowed={str(published/'All.json'),str(published/asset)}
            verify_release(published,folder,sha,base,allowed)
            with self.assertRaises(ValueError): verify_release(published,folder,sha,base,set())
            (published/'unchanged.png').write_bytes(b'changed')
            with self.assertRaises(ValueError): verify_release(published,folder,sha,base,allowed)
            first=folder/'000000.bin'
            first.write_bytes(b'tamper')
            with self.assertRaises(ValueError): restore_bundle(published,folder,sha,base)
            first.unlink()
            with self.assertRaises(ValueError): restore_bundle(published,folder,sha,base)

    def test_restricted_paths(self):
        from surge_icon_release import destination
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'Workflow-Data').symlink_to(root)
            for name in ['../Rule/file.json','.github/scripts/test.py','/etc/a','All.json/../file','Workflow-Data/x.json','Personal-Icon-Libraries/.git/info.json']:
                with self.assertRaises(ValueError): destination(root,name)

    def test_real_publish_clock(self):
        from surge_icon_release import release_clock
        from base64 import b64encode
        def api(path):
            if '/commits?' in path: return [{'sha':'abc'},{'sha':'def'}]
            if '/contents/' in path:
                return {'content':b64encode(json_blob({'run_id':'320' if path.endswith('abc') else '318'}))}
            end='2026-12-27T23:49:17Z' if '/320/' in path else '2026-12-27T23:15:20Z'
            return {'jobs':[dict(name='build',conclusion='success'),dict(name='publish',conclusion='success',completed_at=end)]}
        self.assertEqual(release_clock(api,'test','320')['last_interval_seconds'],2037)
        with self.assertRaises(ValueError): release_clock(api,'test','321')
        def skipped(path):
            data=api(path)
            if '/jobs?' in path: data['jobs'][1]['conclusion']='skipped'
            return data
        with self.assertRaises(ValueError): release_clock(skipped,'test','320')

    def test_persistent_refresh(self):
        from surge_icon_maintenance import refresh_plan
        now=200000
        state={'a':dict(at=now-100,ok=True),'b':dict(at=now-21600,ok=False),
               'c':dict(at=now-90000,ok=True),'d':dict(at=now-21599,ok=False)}
        batch,stats=refresh_plan(list('abcde'),state,now,3600)
        self.assertEqual(batch,['b','e','c'])
        self.assertEqual(stats['cooling'],2)
        keys=[str(i) for i in range(4828)]
        first=refresh_plan(keys,{},now,3600)[0]
        self.assertEqual(len(first),68)
        second=refresh_plan(keys,{k:dict(at=now,ok=True) for k in first},now+3600,3600)[0]
        self.assertFalse(set(first)&set(second))
        self.assertEqual(len(refresh_plan(keys,{},now,86400)[0]),360)
        with self.assertRaises(ValueError): refresh_plan(['x'],{'x':dict(at=now+1,ok=True)},now,0)

    def test_snapshot_counts(self):
        from surge_icon_maintenance import source_counts
        rows=[{'url':s} for s in ('current','shared','history','history')]
        self.assertEqual(source_counts(rows,{'shared'}),dict(input_rows=4,shared_rows=1,unique_sources=2,duplicate_rows=1))

    def test_primary_independent_of_lookup_order(self):
        from surge_icon_maintenance import stable_app_primary
        old='App (QA) · iOS · Aliases: App (MY)'
        self.assertEqual(stable_app_primary('App (MY) · iOS',old),'App (QA) · iOS')
        h='App (MY) · Local · iOS · History 01'
        self.assertEqual(stable_app_primary(h,old),h)
        self.assertEqual(stable_app_primary(h[:-1]+'2',h),h)
        self.assertEqual(stable_app_primary('New',None),'New')

    def test_all_series_guards(self):
        from surge_icon_maintenance import CACHE_ROOTS,series_path_audit
        def link(root,c): return root+c*64+'.png?v='+'b'*64
        for root in CACHE_ROOTS:
            with self.assertRaises(ValueError): series_path_audit([link(root,'1')],[link(root,'2')])
        app,google,flag,emoji=CACHE_ROOTS
        urls=[link(app,'0'),link(google,'1')]
        stats=series_path_audit(urls,urls)
        self.assertEqual(stats['Apple-App-Store']['stable'],1)
        self.assertEqual(stats['Google-Play']['stable'],1)
        with self.assertRaises(ValueError): series_path_audit([link(flag,'0')],[link(emoji,'0')])



class AppleLookupTests(unittest.TestCase):
    class Clock:
        def __init__(self):
            self.now = 1_000_000

        def time(self):
            return self.now

        monotonic = time

        def sleep(self, delay):
            self.now += delay

    def setUp(self):
        self.clock = self.Clock()
        self.calls = []
        self.state = {}

    @staticmethod
    def valid(source, url):
        return source == 'iOS' and isinstance(url, str) and url.startswith('https://approved/')

    def query(self, keys, respond, seconds=600, **kwargs):
        from surge_apple_lookup import query_apple
        from urllib.parse import parse_qs, urlsplit
        def fetch(url):
            parsed = urlsplit(url)
            self.assertEqual((parsed.scheme, parsed.netloc, parsed.path), ('https','itunes.apple.com','/lookup'))
            params = parse_qs(parsed.query)
            self.assertEqual(params['entity'], ['software'])
            ids = params['id'][0].split(',')
            self.calls.append((params['country'][0], ids, self.clock.time()))
            return respond(ids)
        return query_apple(keys, self.state, fetch, self.valid, self.clock.time()+seconds,
                           timer=self.clock, **kwargs)

    @staticmethod
    def payload(ids):
        return {'results': [dict(kind='software',trackId=int(i),artworkUrl512='https://approved/'+i)
                            for i in reversed(ids)]}

    def test_storefront_batches_identity_and_spacing(self):
        keys = ['us:1', 'ca:1'] + [f'us:{i}' for i in range(2, 16)]
        images, attempted, stats = self.query(keys, self.payload)
        self.assertEqual(attempted, set(keys))
        self.assertEqual(images, {k:'https://approved/'+k[3:] for k in keys})
        self.assertEqual([(c,len(g)) for c,g,_ in self.calls],[('us',10), ('ca',1), ('us',5)])
        self.assertEqual(stats['requests'], 3)
        self.assertEqual(stats['batch_requests'], 2)
        for a,b in zip(self.calls, self.calls[1:]):
            self.assertGreaterEqual(b[2]-a[2], 3.2-1e-8)

    def test_reject_untrusted_query(self):
        from surge_apple_lookup import lookup_url
        for keys in ([], ['us:1','fr:2'], ['us:1','us:1'], ['us:01'], ['us:1&country=uk'],
                     ['u.:2'], ['us:1,2'], ['us:0'], [f'us:{n}' for n in range(1,12)]):
            with self.assertRaises(ValueError):
                lookup_url(keys)

    def test_partial_retry_and_cache_safety(self):
        def reply(ids):
            if len(ids)>1:
                return self.payload(['1','3','3','99'])
            if ids == ['2']:
                return self.payload(ids)
            return {'results':[dict(kind='software',trackId=3,artworkUrl512='https://untrusted/3')]}
        images, _, stats = self.query(['us:1','us:2','us:3'],reply)
        self.assertEqual([ids for _,ids,_ in self.calls],[['1','2','3'],['2'],['3']])
        self.assertEqual(set(images),{'us:1','us:2'})
        self.assertEqual((stats['attempted'],stats['single_retries'],stats['recovered']), (3,2,1))
        self.assertEqual(stats['failures'],{'artwork':1})
        self.assertFalse(self.state['us:3']['ok'])

    def test_bad_shape_or_wrong_kind(self):
        from surge_apple_lookup import parse_result
        for data in (None, {}, {'results':'bad'}, self.payload(['2']), self.payload(['1','1']),
                     {'results':[dict(trackId=1,kind='song',artworkUrl512='https://approved/1')]}):
            images, errors = parse_result(data, ['us:1'], self.valid)
            self.assertFalse(images)
            self.assertIn('us:1',errors)

    def test_no_implicit_success_when_out_of_time(self):
        for args in (dict(seconds=2), dict(max_requests=1)):
            self.state.clear()
            _, attempted, stats = self.query(['uk:3','us:1'],self.payload,**args)
            self.assertEqual(attempted,{'uk:3'})
            self.assertNotIn('us:1', self.state)
            self.assertEqual(stats['budget_deferred'],1)

    def test_rate_limit_and_outage(self):
        from urllib.error import HTTPError
        def limited(ids):
            raise HTTPError('https://itunes.apple.com/lookup',429,'',{},None)
        keys = ['us:1','us:2','ca:3','fr:4','it:5']
        images, attempted, stats = self.query(keys,limited)
        self.assertFalse(images)
        self.assertEqual(stats['stopped'],'rate_limited')
        self.assertEqual((stats['requests'],len(attempted)),(1,2))
        def offline(ids):
            raise TimeoutError()
        _, attempted, stats = self.query(keys,offline)
        self.assertEqual((stats['stopped'],stats['requests']),('transport',3))
        self.assertNotIn('it:5',attempted)

    def test_cooldown_and_reset(self):
        from surge_icon_maintenance import refresh_plan
        from surge_apple_lookup import retry_delay
        for hours in (6,12,24,24):
            self.query(['ca:55'],lambda ids:self.payload([]))
            self.assertEqual(retry_delay(self.state['ca:55']),hours*3600)
            self.clock.sleep(hours*3600-1)
            self.assertEqual(refresh_plan(['ca:55'],self.state,self.clock.now,3600)[0],[])
            self.clock.sleep(1)
            self.assertEqual(refresh_plan(['ca:55'],self.state,self.clock.now,3600)[0],['ca:55'])
        self.query(['ca:55'],self.payload)
        self.assertEqual(self.state['ca:55'],{'at':self.clock.now,'ok':True})
        with self.assertRaises(ValueError):
            retry_delay({'failures':1000})

    def test_coverage_distinct_from_tracking(self):
        from surge_apple_lookup import coverage
        now = self.clock.now
        state = {'a':dict(at=now-72*3600,ok=True),'b':dict(at=now-72*3600-1,ok=True),
                 'c':dict(at=now-10,ok=False)}
        result = coverage(state,set('abcd'),now)
        self.assertEqual([result[k] for k in ['registered','tracked','unchecked','checked_72h',
                                               'successful_72h','failed_latest']],[4,3,1,2,1,1])
        with self.assertRaises(ValueError):
            coverage(state,set('ab'),now)

    def test_retries_supplement_sweep(self):
        from surge_icon_maintenance import refresh_plan
        keys = list(map(str,range(4858)))
        state = {k:dict(at=100,ok=False) for k in keys[:5]}
        selected, stats = refresh_plan(keys,state,50000,3600)
        self.assertEqual(selected[:5],keys[:5])
        self.assertEqual((len(selected),stats['target']),(73,68))
        self.assertEqual(refresh_plan(keys,state,50000,4*3600)[1]['budget'],275)


class CapacityAndTimingTests(unittest.TestCase):
    def test_near_threshold_repeats_and_crossing(self):
        from surge_icon_maintenance import capacity_watchlist
        report = {'counts':{'subscription':dict(used=27635,limit=40000,level='normal')},
                  'json_bytes':{'a.json':dict(used=8632439,limit=MAX_BYTES,level='normal')},
                  'forecast_utc':{'subscription':dict(daily_growth=60),'a.json':dict(daily_growth=None)}}
        first = capacity_watchlist(report,{})
        self.assertEqual(first['subscription']['remaining'],365)
        self.assertEqual(first['subscription']['near_percent'],70)
        self.assertEqual(first['a.json']['remaining'],175600)
        self.assertTrue(first['a.json']['changed'])
        old = {'capacity_watchlist':first}
        self.assertFalse(capacity_watchlist(report,old)['subscription']['changed'])
        report['forecast_utc']['subscription']['daily_growth']=0
        self.assertNotIn('subscription',capacity_watchlist(report,old))
        for used, level, pct in ((28000,'watch',80),(32000,'warning',90),(36000,'critical',None)):
            report['counts']['subscription'].update(used=used,level=level)
            item=capacity_watchlist(report,old)['subscription']
            self.assertTrue(item['changed'])
            self.assertEqual(item['next_percent'],pct)

    def test_actual_freshness_gate(self):
        import subprocess, tempfile, textwrap
        root=Path(__file__).resolve().parents[2]
        wf=(root/'.github/workflows/BuildIcons.yml').read_text()
        script=textwrap.dedent(wf.split('        run: |\n',1)[1].split('\n  build:',1)[0])
        self.assertIn('cancel-in-progress: false',wf)
        self.assertEqual(wf.count('.github/scripts/surge_apple_lookup.py'),2)
        def check(age,slot,event='schedule',watchdog=False):
            with tempfile.TemporaryDirectory() as tmp:
                out=Path(tmp)/'out'
                env=dict(GITHUB_EVENT_NAME=event, GITHUB_OUTPUT=str(out), GITHUB_REPOSITORY='a/b',
                         GITHUB_STEP_SUMMARY=tmp+'/summary', WATCHDOG=str(watchdog).lower(),
                         SLOT=slot, AGE=str(age))
                stub='gh() { echo recent; }\ndate() { if [[ "$1" == -u ]]; then echo "$AGE"; else echo 0; fi; }\n'
                subprocess.run(['/bin/bash','-c',stub+script],env=env,check=True)
                return dict(line.split('=',1) for line in out.read_text().splitlines())
        for slot,limit,source in [('17',1200,'primary'),('32',5400,'recovery'),('47',3000,'secondary')]:
            cron=slot+' * * * *'
            self.assertIn("- cron: '"+cron+"'",wf)
            self.assertEqual(check(limit-1,cron)['due'],'false')
            self.assertEqual(check(limit,cron),dict(trigger=source,due='true',age=str(limit)))
        self.assertEqual(check(10799,'','push',True)['due'],'false')
        self.assertEqual(check(10800,'','push',True)['trigger'],'watchdog')
        self.assertEqual(check(0,'','push'),dict(trigger='push',due='true'))
        self.assertEqual(check(0,'','workflow_dispatch')['due'],'true')



class IconDeliveryTests(unittest.TestCase):
    @staticmethod
    def png(value=31, extra=b'', size=160):
        import struct, zlib
        def chunk(tag, data):
            return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
        header=struct.pack('>IIBBBBB',size,size,8,6,0,0,0)
        body=zlib.compress((b'\0'+bytes([value,32,50,128])*size)*size,0)
        return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'tEXt',b'surge_style\0test')
                +extra+chunk(b'IDAT',body[:25])+chunk(b'IDAT',body[25:])+chunk(b'IEND',b''))

    def test_preserve_stream_metadata_pixels_and_alpha(self):
        from surge_icon_delivery import repack,png_stream
        from PIL import Image
        from io import BytesIO
        raw=self.png()
        new=repack(raw,set())
        self.assertLess(len(new),len(raw))
        self.assertEqual(png_stream(raw),png_stream(new))
        with Image.open(BytesIO(raw)) as a, Image.open(BytesIO(new)) as b:
            self.assertEqual((a.size,a.mode,a.info,a.tobytes()),(b.size,b.mode,b.info,b.tobytes()))
        self.assertEqual(repack(new,set()),new)

    def test_damaged_or_deleted_png(self):
        import hashlib
        from surge_icon_delivery import repack
        raw=self.png()
        for data in (raw[:-1],raw[:-16]+b'bad!'+raw[-12:]):
            with self.assertRaises(ValueError): repack(data,set())
        for blocked in (raw,repack(raw,set())):
            with self.assertRaises(ValueError):
                repack(raw,{'sha256:'+hashlib.sha256(blocked).hexdigest()})

    def test_independent_publish_gate(self):
        from surge_icon_delivery import ICONS8,repack,verify_repacked
        original=self.png()
        valid=repack(original,set())
        verify_repacked(ICONS8+'test.png',original,valid)
        for path, body in [('Personal-Icon-Libraries/unchanged.png',valid),
                           (ICONS8+'test.png',repack(self.png(77),set())),
                           (ICONS8+'test.png',original)]:
            with self.assertRaises(ValueError): verify_repacked(path,original,body)

    def test_workflow_wiring(self):
        root=Path(__file__).resolve().parents[2]
        wf=(root/'.github/workflows/BuildIcons.yml').read_text()
        self.assertEqual(wf.count('.github/scripts/surge_icon_delivery.py'),2)
        self.assertIn('delivery.apple(canonical_groups,prior_aliases,style_changes,verify_appstore_style)',wf)
        self.assertIn("capacity_report['icon_delivery']=delivery_report",wf)
        self.assertIn("encoded['All.json']=catalog_bytes(full_catalog)",wf)
        self.assertIn("os.environ['MANIFEST_SHA'],base,verify_repacked)",wf)
        self.assertIn("delivery.icons8(validate_local_png)",wf)

    def test_unsupported_and_no_growth(self):
        from surge_icon_delivery import repack
        for png in (self.png(size=2),self.png(size=1025)):
            self.assertEqual(repack(png,set()),png)

    def test_compact_order_and_escaping(self):
        import json
        from surge_icon_delivery import catalog_bytes
        doc={'name':'标志','description':'full','icons':[{'name':'Z / 测试','url':'https://test/1?v=a'},
                                                {'name':'A "quoted" 🍏','url':'https://test/2'}]}
        compact=catalog_bytes(doc)
        self.assertEqual(json.loads(compact),doc)
        self.assertEqual(compact,catalog_bytes(json.loads(compact)))
        self.assertLess(len(compact),len(json_blob(doc)))
        self.assertEqual(json.loads(catalog_bytes({'icons':[]})),{'icons':[]})

    def test_local_cache_keys(self):
        from surge_icon_delivery import CACHE_ROOTS,keyed_urls
        base='https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/'
        path=CACHE_ROOTS[0]+'1'*64+'.png'
        row={'url':path+'?v='+'2'*64}
        for group in ([{'url':path}], [row,{'url':path+'?v='+'3'*64}],
                      [{'url':base+'../x.png'}],[{'url':base+'a.png?ts=1'}]):
            with self.assertRaises(ValueError): keyed_urls(group,base)
        self.assertEqual(keyed_urls([row,{'url':'https://outside/1?x=3'}],base),{path[len(base):]:row['url']})

    def test_icons8_one_time_and_fixed_address_guard(self):
        import tempfile
        from surge_icon_delivery import Delivery,ICONS8,FORMAT,png_sizes
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            path=root/ICONS8/'test.png'
            path.parent.mkdir(parents=True)
            raw=self.png()
            path.write_bytes(raw)
            locked=root/'locked.png'
            locked.write_bytes(raw)
            sizes=png_sizes(root)
            delivery=Delivery(root,set(),sizes,{})
            touched=[]
            delivery.icons8(touched.append)
            self.assertEqual(touched,[path])
            self.assertLess(path.stat().st_size,len(raw))
            with self.assertRaises(ValueError):
                delivery._save(locked,raw,path.read_bytes())
            again=Delivery(root,set(),png_sizes(root),dict(format=FORMAT))
            again.icons8(touched.append)
            self.assertEqual(again.checked,0)
            self.assertEqual(locked.read_bytes(),raw)
            self.assertEqual(delivery.savings[ICONS8+'test.png'],len(raw)-path.stat().st_size)

    def test_no_repack_of_existing_or_recreated_apple_alias(self):
        import tempfile,hashlib
        from surge_icon_delivery import Delivery,png_sizes
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            folder=root/'Apple-App-Store-Assets'
            folder.mkdir()
            names=['Apple-App-Store-Assets/'+x+'.png' for x in ['old','alias','other','fresh']]
            raws=[self.png(i) for i in (11,11,12,13)]
            paths=[root/p for p in names]
            paths[0].write_bytes(raws[0])
            delivery=Delivery(root,set(),png_sizes(root),{})
            groups={}
            for name,raw in zip(names,raws):
                (root/name).write_bytes(raw)
                groups.setdefault(hashlib.sha256(raw).hexdigest(),[]).append(name)
            styles={names[-1]:{}}
            verified=[]
            delivery.apple(groups,{names[1]:{},names[2]:{}},styles,verified.append)
            self.assertEqual(verified,[paths[-1]])
            self.assertEqual([p.read_bytes() for p in paths[:3]],raws[:3])
            digest=hashlib.sha256(paths[-1].read_bytes()).hexdigest()
            self.assertEqual(styles[names[-1]]['sha256'],digest)
            self.assertEqual(groups[digest],[names[-1]])

    def test_new_content_addresses_only(self):
        import hashlib,tempfile
        from surge_icon_delivery import Delivery
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            delivery=Delivery(root,set(),{},{})
            raw=self.png()
            packed=delivery.incoming(raw,root)
            self.assertLess(len(packed),len(raw))
            self.assertIn(hashlib.sha256(packed).hexdigest()+'.png',delivery.savings)
            (root/(hashlib.sha256(raw).hexdigest()+'.png')).write_bytes(raw)
            self.assertEqual(delivery.incoming(raw,root),raw)

    def test_measured_growth_shared_flags_and_link_change(self):
        from surge_icon_delivery import Delivery,CACHE_ROOTS,audit_delivery
        base='https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/'
        path=CACHE_ROOTS[2]+'a'*64+'.png'
        key=path[len(base):]
        original=[dict(url=path+'?v='+'b'*64)]
        delivery=Delivery(Path('.'),set(),{key:500},{})
        added='Authors-Icon-Libraries/Icons8-Flat-Color-Assets/a.png'
        sizes={key:500,added:7*1024*1024}
        doc={'icons':original+[dict(url=base+added),dict(url='https://example.net/1')]}
        packs={k:dict(icons=[dict(url=path)]) for k in ('Flags','Emoji')}
        inventory={k:{} for k in packs}
        def report(src,previous={}):
            return audit_delivery(delivery,sizes,src,doc,base,100,120,previous,'2026-12-30',packs,inventory)
        result=report(original)
        self.assertEqual(result['storage']['total']['files'],2)
        self.assertEqual(result['cache']['new_url_bytes'],sizes[added])
        self.assertEqual(result['growth_alerts'],['total','Icons8'])
        self.assertEqual(inventory['Emoji']['referenced_local_png_bytes'],500)
        self.assertEqual(result['storage']['Apple-Emoji']['bytes'],0)
        self.assertEqual(result['storage']['Apple-Flags']['bytes'],500)
        self.assertEqual(result['cache']['external_urls'],1)
        with self.assertRaises(ValueError): report([dict(url=path+'?v='+'d'*64)])
        with self.assertRaises(ValueError): report([dict(url=base+'absent.png')])
        sizes[key]+=1
        with self.assertRaises(ValueError): report(original)



    def test_icons8_repacking_and_alias_integrity(self):
        import tempfile
        from surge_icon_delivery import ICONS8,icons8_key,repack,verify_compatibility
        before=self.png()
        after=repack(before,set())
        self.assertNotEqual(before,after)
        self.assertEqual(icons8_key(before),icons8_key(after))
        self.assertNotEqual(icons8_key(before),icons8_key(self.png(32)))
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            alias='zen-'+'a'*20+'.png'
            (folder/alias).write_bytes(before)
            target=folder/'ok.png'
            target.write_bytes(after)
            pairs={alias:'ok.png'}
            self.assertEqual(verify_compatibility(folder,pairs),{ICONS8+alias:ICONS8+'ok.png'})
            with self.assertRaises(ValueError): verify_compatibility(folder,{alias:'../ok.png'})
            target.write_bytes(self.png(32))
            with self.assertRaises(ValueError): verify_compatibility(folder,pairs)
            target.unlink()
            with self.assertRaises(ValueError): verify_compatibility(folder,pairs)

    def test_compatibility_is_not_selectable_and_survives_rebuild(self):
        from surge_icon_delivery import Delivery,ICONS8,audit_delivery
        base='https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/'
        main=ICONS8+'ok.png'
        alias=ICONS8+'zen-'+'a'*20+'.png'
        sizes={main:500,alias:800}
        delivery=Delivery(Path('.'),set(),sizes,{})
        delivery.compat={alias:main}
        old=[{'url':base+p} for p in sizes]
        def report(src,dst,files=sizes):
            return audit_delivery(delivery,files,src,{'icons':dst},base,100,120,{},'2026-12-31',{}, {})
        first=report(old,old[:1])
        self.assertEqual(first['compatibility'],dict(files=1,bytes=800,excluded_from_catalog=1))
        self.assertEqual(first['selectable_png'],dict(files=1,bytes=500))
        self.assertEqual(report(old[:1],old[:1])['compatibility']['excluded_from_catalog'],0)
        with self.assertRaises(ValueError): report(old,old)
        with self.assertRaises(ValueError): report(old,old[:1],{main:500})
        with self.assertRaises(ValueError): report(old,old[1:])
        with self.assertRaises(ValueError): report(old,old[:1],{main:500,alias:799})

class IconDocumentationTests(unittest.TestCase):
    def test_handoff_exact_boundary_and_repeat(self):
        from surge_icon_docs import update_block, START, END
        source='中文  \n'+START+'\nold\n'+END+'\nmanual notes\n'
        new=update_block(source,'published')
        self.assertEqual(new,source.replace('old','published'))
        self.assertEqual(update_block(new,'published'),new)
        for bad in ('',source+START,END+source,source.replace(END,''),END+'\n'+START):
            with self.assertRaises(ValueError):
                update_block(bad,'injected')
        with self.assertRaises(ValueError): update_block(source,END)

    def test_markdown_targets_are_local_and_safe(self):
        import tempfile
        from surge_icon_docs import internal_links, BASE
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'a').mkdir()
            (root/'file.json').write_text('{}')
            (root/'alias').symlink_to(root/'a')
            def targets(body):
                return internal_links(root,'a/README.md',body)
            self.assertEqual(targets('[up](../file.json) [live]('+BASE+'file.json?v=1) [outside](https://example.org/)'),{'file.json'})
            for dest in ('../file.json/','../no.json','../alias/','../../x','%2e%2e/%2e%2e/secret',
                         'http://example.com/','https://github.com/AllanRita/Surge/blob/main/Icon/missing'):
                with self.assertRaises(ValueError): targets('[broken]('+dest+')')

    def test_release_documents_have_narrow_allowlist(self):
        import tempfile
        from surge_icon_docs import ACTIVE, GENERATED, ARCHIVE, HANDOFF
        from surge_icon_release import destination
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            self.assertIn(HANDOFF,GENERATED)
            self.assertEqual(len(GENERATED),3)
            for p in GENERATED:
                self.assertEqual(destination(root,p),root/p)
            for p in (ACTIVE-GENERATED)|{ARCHIVE,'Workflow-Data/anything.md'}:
                with self.assertRaises(ValueError): destination(root,p)

    def test_run_and_version_drift(self):
        import tempfile
        from surge_icon_docs import validate_current, DATA, release_label
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/DATA).mkdir()
            (root/DATA/'HD-Coverage-Report.json').write_text('{"version":"3.9.2"}')
            report=dict(version='3.9.2',run_id='501',run_number=9,json_bytes={},checked_at='2026-12-31T21:43:05Z')
            validate_current(report,root,'3.9.2','501','9')
            self.assertIn('13:43 PST',release_label(report))
            self.assertIn('[#9]',release_label(report))
            for args in [('3.9.1','501','9'),('3.9.2','502','9'),('3.9.2','501','10')]:
                with self.assertRaises(ValueError): validate_current(report,root,*args)
            report['checked_at']='2026-07-01T14:00:00Z'
            self.assertIn('07:00 PDT',release_label(report))

    def test_undocumented_files_and_obsolete_paths(self):
        import tempfile
        from unittest.mock import patch
        import surge_icon_docs as d
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            for name in [d.RULES,d.ARCHIVE,'All.json',d.README]:
                (root/name).write_text('test')
            guide=d.SUB+' [rules]('+d.RULES+') [archive]('+d.ARCHIVE+')'
            docs={d.RULES:'# 规则（V3.9.2）',d.README:guide}
            with patch.object(d,'ACTIVE',set(docs)),patch.object(d,'GUIDES',{d.README}):
                self.assertEqual(d.check_guides(root,docs,'3.9.2'),3)
                for stale in ['V3.8.0','Reference-Index/','[moved](old.json)']:
                    with self.assertRaises(ValueError):
                        d.check_guides(root,{**docs,d.README:guide+' '+stale},'3.9.2')
                (root/'new-report.json').write_text('{}')
                with self.assertRaises(ValueError): d.check_guides(root,docs,'3.9.2')

    def test_publish_rejects_changed_manual_notes(self):
        from unittest.mock import patch
        import tempfile
        import surge_icon_docs as d
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/d.GOOGLE).mkdir(parents=True)
            source='manual\n'+d.START+'\nold\n'+d.END+'\n'
            with patch.object(d,'check_catalog',return_value=(0,(0,0,0),{})), \
                 patch.object(d,'document',return_value='content'), \
                 patch.object(d,'google_guide',return_value='google'), \
                 patch.object(d,'main_guide',return_value='main'), \
                 patch.object(d,'render_handoff',return_value='updated'), \
                 patch.object(d,'check_guides',return_value=3):
                report={'version':'test','inventory':{}}
                d.generate(root,report,source,write=True)
                d.generate(root,report,source)
                self.assertIn('updated',(root/d.HANDOFF).read_text())
                with self.assertRaises(ValueError): d.generate(root,report,'extra '+source)
                (root/d.README).write_text('stale')
                with self.assertRaises(ValueError): d.generate(root,report,source)

    def test_legacy_history_source_is_never_created(self):
        import tempfile
        import textwrap
        from surge_icon_release import guarded, HISTORY_DIR
        wf=(Path(__file__).resolve().parents[2]/'.github/workflows/BuildIcons.yml').read_text()
        window=wf.split('migration_window=False',1)[1].split('          flag_snapshot_dir=',1)[0]
        setup=textwrap.dedent(window[window.index('          snapshot_dir='):])
        legacy=HISTORY_DIR+'Apple-App-Store-History-Assets'
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            history=root/HISTORY_DIR
            history.mkdir(parents=True)
            env={'safe_path':lambda rel:guarded(root,rel)}
            exec(compile(setup,'migration inputs','exec'),env)
            self.assertEqual(env['snapshot_dir'],root/legacy)
            self.assertFalse((root/legacy).exists())
            (root/legacy).mkdir()
            sample=root/legacy/'legacy.png'
            sample.write_bytes(b'original')
            exec(compile(setup,'migration inputs','exec'),env)
            self.assertEqual(list(env['snapshot_dir'].glob('*.png')),[sample])
            self.assertEqual(sample.read_bytes(),b'original')
            self.assertNotRegex(wf,r'(?m)^ +snapshot_dir[.]mkdir')

    def test_documentation_in_release_and_stale_head_check(self):
        wf=(Path(__file__).resolve().parents[2]/'.github/workflows/BuildIcons.yml').read_text()
        script='.github/scripts/surge_icon_docs.py'
        self.assertIn("      - '"+script+"'",wf)
        self.assertIn(script,next(s for s in wf.splitlines() if 'git diff --quiet "$build_base_sha"' in s))
        self.assertLess(wf.index(script+' --write'),wf.index('Package verified changes'))
        publish=wf.split('  publish:\n',1)[1]
        self.assertIn("'SURGE-ICON-LIBRARY-HANDOFF.md',",publish)
        self.assertLess(publish.index('check_release()'),publish.index("['git','add','--'"))
        self.assertNotIn('README.md',wf.split('permissions:',1)[0])
        self.assertNotIn('HANDOFF.md',wf.split('permissions:',1)[0])


if __name__=='__main__': unittest.main()
