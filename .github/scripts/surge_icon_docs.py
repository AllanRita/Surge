"""Build and independently verify the Icon documentation from the publication tree."""
from collections import Counter
from datetime import datetime
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import unquote, urlsplit
from zoneinfo import ZoneInfo

from surge_icon_delivery import ICONS8, keyed_urls, png_sizes, size_lines, summarize
from surge_icon_maintenance import MAX_BYTES
from surge_icon_release import CONTROL, LEDGER, SECTIONS, guarded, part_names, read_history, unique

REPO = 'https://github.com/AllanRita/Surge'
BASE = 'https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/'
SUB = '[唯一订阅 All.json](' + BASE + 'All.json)'
PERSONAL = 'Personal-Icon-Libraries/'
APPLE = PERSONAL + 'Apple-Series/'
GOOGLE = PERSONAL + 'Google-Series/'
ADDITIONS = PERSONAL + 'Personal-Additions-Icon-Library/'
AUTHOR = 'Authors-Icon-Libraries/'
DATA = 'Workflow-Data/'
CAP = DATA + 'Capacity-Report.json'
RULES = 'ICON-LIBRARY-MANAGEMENT-RULES.md'
HANDOFF = 'SURGE-ICON-LIBRARY-HANDOFF.md'
ARCHIVE = 'SURGE-ICON-LIBRARY-HANDOFF-ARCHIVE.md'
START = '<!-- icon-release:start -->'
END = '<!-- icon-release:end -->'
README = 'README.md'
GENERATED = {README, GOOGLE + README, HANDOFF}
GUIDES = {prefix + README for prefix in ('', PERSONAL, APPLE, GOOGLE, ADDITIONS, AUTHOR, DATA)}
ACTIVE = GUIDES | {HANDOFF, RULES}


def require(condition, why):
    if not condition:
        raise ValueError('Icon documentation: ' + why)


def document(root, name):
    path = guarded(root, name)
    require(path.is_file() and path.stat().st_size <= MAX_BYTES, 'missing or oversize ' + name)
    return path.read_bytes().decode('utf-8')


def load(root, name):
    return json.loads(document(root, name), object_pairs_hook=unique)


def update_block(original, body):
    require(original.count(START) == original.count(END) == 1, 'ambiguous handoff markers')
    before, _, tail = original.partition(START)
    old, sep, after = tail.partition(END)
    require(sep and old.startswith('\n') and old.endswith('\n'), 'invalid handoff boundaries')
    require(START not in body and END not in body, 'unexpected release marker')
    return before + START + '\n' + body.strip() + '\n' + END + after


def internal_links(root, name, text):
    """Check current Markdown targets locally. Never fetch upstream URLs from a document."""
    targets = set()
    for raw in re.findall(r'\]\(([^)\s]+)\)', text):
        if raw.startswith(BASE):
            path = urlsplit(raw[len(BASE):]).path
        elif raw.startswith((REPO + '/blob/main/Icon/', REPO + '/tree/main/Icon/')):
            path = urlsplit(raw.split('/main/Icon/', 1)[1]).path
        else:
            parsed = urlsplit(raw)
            if parsed.scheme or parsed.netloc:
                require(parsed.scheme == 'https' and parsed.netloc, 'invalid link in ' + name)
                continue
            if not parsed.path:
                continue
            path = posixpath.join(posixpath.dirname(name), parsed.path)
        clean = posixpath.normpath(unquote(path))
        p = guarded(root, clean)
        require(p.is_dir() if path.endswith('/') else p.is_file(), name + ' points to ' + clean)
        targets.add(clean)
    return targets


def check_guides(root, docs, version):
    require(set(docs) == ACTIVE, 'unexpected active documentation set')
    require(docs[RULES].splitlines()[0].endswith('（V' + version + '）'), 'rules version mismatch')
    require(guarded(root, ARCHIVE).is_file(), 'missing historical handoff')
    all_links = set()
    for name, text in docs.items():
        links = internal_links(root, name, text)
        all_links.update(links)
        if name == AUTHOR + README:
            require(DATA + 'Icons8-Compatibility.json' in links, 'missing Icons8 compatibility note')
        if name not in GUIDES:
            continue
        require(BASE + 'All.json' in text and 'All.json' in links, 'missing single subscription in ' + name)
        require('Reference-Index' not in text and 'SF Symbols' not in text, 'retired reference directory in ' + name)
        for v in re.findall(r'\bV(\d+\.\d+\.\d+)\b', text):
            require(v == version, 'stale version in ' + name)
        # Each directory guide must account for its children; image collections are
        # documented by directory, manifests cover their own shards.
        directory = (root / name).parent
        for child in directory.iterdir():
            rel = child.relative_to(root).as_posix()
            if child.name == README or rel in CONTROL:
                continue
            require(rel in links or (child.is_dir() and any(x.startswith(rel + '/') for x in links)),
                    name + ' omits ' + rel)
    # Check nested paths too, even when the parent folder is linked.
    shards = {p for path in SECTIONS for p in part_names(path)}
    for path in root.rglob('*'):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise ValueError('Symlink in Icon tree: ' + rel)
        if rel in CONTROL or rel in shards or rel in ACTIVE or path.suffix == '.png':
            continue
        if re.fullmatch(r'Workflow-Data/Google-Play-Discovery-Candidates/\d{2}\.json', rel):
            continue
        if path.is_dir():
            require(rel in all_links or any(x.startswith(rel + '/') for x in all_links), 'unlisted directory ' + rel)
        else:
            require(rel in all_links, 'undocumented file ' + rel)
    return len(all_links)


def check_catalog(root, report):
    """Recount on disk after serialization, including shared flags and legacy files."""
    delivery = report['icon_delivery']
    rows = load(root, 'All.json')['icons']
    urls = {row['url'] for row in rows}
    paths = keyed_urls(rows, BASE)
    external = urls - set(paths.values())
    require(len(urls) == len(rows) == delivery['catalog']['rows'] == report['counts']['subscription']['used'],
            'catalog count mismatch')
    require((root/'All.json').stat().st_size == delivery['catalog']['bytes'], 'catalog size mismatch')
    require(len(external) == delivery['cache']['external_urls'], 'external count mismatch')
    require(sum('?v=' in u for u in paths.values()) == delivery['cache']['versioned'], 'versioned URL count')
    pairs = load(root, DATA + 'Icons8-Compatibility.json')
    compat = {ICONS8 + src for src in pairs}
    sizes = png_sizes(root)
    require(not compat.intersection(paths) and set(paths) | compat == set(sizes)
            and all(ICONS8 + dst in paths for dst in pairs.values()), 'compatibility coverage')
    for name, group in [('selectable_png', paths), ('compatibility', compat)]:
        require(len(group) == delivery[name]['files'] and
                sum(sizes[k] for k in group) == delivery[name]['bytes'], 'wrong ' + name + ' totals')
    for label, actual in summarize(sizes).items():
        require(all(delivery['storage'][label][k] == n for k, n in actual.items()), 'storage mismatch ' + label)

    inventory = report['inventory']
    require(set(inventory) == {p.relative_to(root).as_posix() for p in root.rglob('*-Icon-Library.json')},
            'undocumented or missing pack')
    combined, recorded = set(), set()
    flags = None
    for path, item in inventory.items():
        icons = load(root, path)['icons']
        selected = {row['url'] for row in icons}
        combined.update(selected)
        require(len(selected) == len(icons) == item['rows'] == item['unique'] == item['in_subscription']
                and len(selected & external) == item['external_refs']
                and len(selected - external) == item['local_refs'], 'wrong counts for ' + path)
        if not path.startswith(PERSONAL):
            continue
        series = path.split('/')[1] + '/'
        label = path.split('/')[-1].removesuffix('-Icon-Library.json').removesuffix('-Current')
        if path.startswith((APPLE, GOOGLE)):
            index = PERSONAL + series + 'Index-Management/' + label + '-Icon-Library-Index.json'
            require(load(root, index)['icons'] == icons, 'pack differs from index ' + index)
        ledger_path = PERSONAL + series + 'History-Archive/' + label + '-History-Record.json'
        ledger = read_history(root, ledger_path)[0] if ledger_path == LEDGER else load(root, ledger_path)
        owned = {row['selectable_url'] for row in ledger['records']}
        require(len(owned) == len(ledger['records']) == item['history_records'] == item['physical_png']
                and owned <= selected and not recorded & owned
                and len(ledger['unmapped_source_records']) == item['unmapped'], 'ledger mismatch ' + path)
        recorded.update(owned)
        if label == 'Apple-Flags':
            groups = [len(row['source_records']) for row in ledger['records']]
            flags = (sum(groups), len(groups), sum(n > 1 for n in groups))
    require(combined == urls, 'pack union differs from All.json')
    require(report['surge_personal_assets'] == delivery['storage']['Surge-System']['files'],
            'wrong number of Surge system PNGs')
    require(sum(report['versioned_png_by_owner'].values()) == delivery['cache']['versioned'],
            'wrong versioned image inventory')
    require(recorded == {u for u in urls if u.startswith(BASE + PERSONAL)}, 'history ownership mismatch')
    require(flags and flags[0] == report['apple_source_counts']['Apple-Flags']['unique_sources'],
            'flag identities differ from source report')
    quality = load(root, DATA + 'External-Author-Quality-Report.json')['records']
    status = Counter(quality.get(u, {}).get('status', 'unknown') for u in external)
    return len(recorded), flags, status


# Keep the upstream legal text intact.
NOTICE = """## 使用声明 / Disclaimer

本项目仅供个人学习、技术研究及非商业使用。相关图标的版权及知识产权归原作者和相应权利人所有。本项目不主张对第三方图标拥有任何版权。

如相关权利人认为本项目涉及侵权，请联系仓库维护者，核实后将及时处理相关内容。

注明学习用途并不自动取得公开分发授权。

## Icons8 / ZenLabs artwork licence

Icons8 icon artwork and adaptations: MIT

Source sets:
- Flat Color Icons: https://github.com/icons8/flat-color-icons/tree/1bf90d5ff118bc6690120ff9fdfe234565b7e414
- Windows 10 Icons: https://github.com/icons8/windows-10-icons/tree/bb4b59b3cf8fd21b76ea21a45d4a23b497ef3df0

Both source repositories offer use under MIT. This pack uses that licence.
Original colours and native outline paths are retained where suitable.
Adaptations and supplementary designs are recorded in icon-sources.csv.
ZenPM UI symbols use pinned Icons8 artwork or matching supplementary designs.
Shared lookup names are stored as explicit source SVGs.
Supplementary artwork copyright (c) 2026 xZenLabs, also under MIT.
No Solar SVG artwork is included.
Repository Python code remains under the root AGPL-3.0 licence.

Copyright (c) 2025 Icons8

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE."""


def release_label(report):
    rid, num = str(report['run_id']), str(report['run_number'])
    version = report['version']
    require(rid.isdigit() and num.isdigit() and re.fullmatch(r'\d+\.\d+\.\d+', version), 'invalid release ID')
    stamp = datetime.fromisoformat(report['checked_at'].replace('Z', '+00:00'))
    local_time = stamp.astimezone(ZoneInfo('America/Los_Angeles')).strftime('%Y-%m-%d %H:%M %Z')
    return f'V{version} · [#{num}]({REPO}/actions/runs/{rid}) · 数据核对时间 {local_time}'


def render_handoff(report, history_count, flags, status):
    d = report['icon_delivery']
    inventory = report['inventory']
    counts = report['counts']
    apps = report['apple_lookup']
    retry = report['emoji_retry']
    sub = counts['subscription']
    lines = [
        release_label(report), '',
        f"运行 ID {report['run_id']} · [容量报告]({CAP}) · [总订阅]({BASE}All.json)", '',
        f"- 总订阅 {sub['used']:,} 项，仓库可选 PNG {d['selectable_png']['files']:,} 张，"
        f"作者原链 {d['cache']['external_urls']:,} 项。{d['compatibility']['files']:,} 个兼容文件仅保留旧地址。",
        f"- 本轮新增本地地址 {d['cache']['added']:,} 个，沿用 {d['cache']['stable_paths']:,} 个，"
        f"同一路径版本参数变化 {d['cache']['changed_keys']:,} 个。订阅文件 {d['catalog']['bytes']:,} 字节。",
        f"- 个人图库实体与历史记录各 {history_count:,} 条。Surge 系统图标 {report['surge_personal_assets']:,} 张已计入个人补充。"
        f"旗帜 {flags[0]} 个来源身份，{flags[1]} 张图片，{flags[2]} 组共用图片，已核对名称和映射。",
        '', '| 分库 | 可选引用 | 自有图片 | 历史记录 |', '|---|---:|---:|---:|']
    for path, item in inventory.items():
        if not item['local_refs']:
            continue
        label = Path(path).name.removesuffix('-Icon-Library.json').removesuffix('-Current')
        history = item['history_records']
        value = '—' if history is None else f'{history:,}'
        lines.append(f"| [{label}]({path}) | {item['rows']:,} | {item['physical_png']:,} | {value} |")
    lines += [
        '', 'Emoji 复用 Flags 的图片，合计按唯一地址计算。', '',
        '### 本轮复核与容量', '',
        f"- Apple 近 72 小时检查 {apps['checked_72h']:,}/{apps['registered']:,} 项，"
        f"最近一次成功 {apps['successful_72h']:,} 项，最近失败 {apps['failed_latest']:,} 项。"
        f"本轮查询成功 {apps['succeeded']:,}/{apps['attempted']:,} 项。",
        f"- [外链报告]({DATA}External-Author-Quality-Report.json)中，订阅内未找到 {status['not_found']:,} 项，"
        f"低于 160 px 的原链 {status['below_160']:,} 项。"
        f"[Emoji]({DATA}HD-Coverage-Report.json) 待重试 {retry['pending']} 项，最近计划日期 {retry['next'] or '暂无'}。",
        f"- Google 新增{'暂停' if report['google_new_icons_owner_paused'] else '按容量和验证结果执行'}。"
        f"历史来源 {counts['google_history_urls']['used']:,}/{counts['google_history_urls']['limit']:,}。"
        f"总订阅上限 {sub['limit']:,} 项，剩余 {sub['remaining']:,} 项。",
    ]
    labels = {'subscription':'总订阅', 'google_history_urls':'Google 历史来源',
              'apple_history_versions':'Apple 历史版本', 'apple_registrations':'Apple 登记',
              'google_candidates':'Google 候选'}
    for path, item in report['capacity_watchlist'].items():
        label = labels.get(path, Path(path).name)
        if item['next_percent']:
            unit = '字节' if item['unit'] == 'bytes' else '项'
            lines.append(f"- {label} 距 {item['next_percent']}% 提示线还有 {item['remaining']:,} {unit}。")
        else:
            lines.append(f"- {label} 已达最高提示线，检查容量报告。")
    return '\n'.join(lines)


def google_guide(root, report):
    data = report['documentation']
    pack = 'Current-Icon-Libraries/Google-Play-Current-Icon-Library.json'
    stats = report['inventory'][GOOGLE + pack]
    mapped = len(load(root, GOOGLE + 'Google-Local-Asset-Record.json'))
    registered = len(load(root, GOOGLE + 'Registration-Index/Google-Play-Registration-Index.json')['icons'])
    state = '暂停自动新增，继续维护既有图片' if report['google_new_icons_owner_paused'] else '按容量和验证结果维护'
    return f"""# Google Play 图标库

[个人图库](../README.md) · [最新数量与容量](../../{CAP}) · {SUB}

{release_label(report)}。本轮{state}。

| 项目 | 数量 |
|---|---:|
| 当前可选图标 | {stats['rows']:,} |
| 本地 PNG | {stats['physical_png']:,} |
| 实体历史记录 | {stats['history_records']:,} |
| 登记来源链接 | {registered:,} |
| 来源映射记录 | {mapped:,} |
| 历史来源链接 | {report['counts']['google_history_urls']['used']:,} |

## 统计与维护

- [当前图库]({pack})使用[本地 PNG](Local-Icon-Assets/Google-Play-Assets/)。版本参数取自最终图片的 SHA-256。多个来源可以共用一张图片，见[映射表](Google-Local-Asset-Record.json)。
- [登记索引](Registration-Index/Google-Play-Registration-Index.json)用于更新。[历史账本](History-Archive/Google-Play-History-Record.json)只存元数据。当前来源 {data['google_current']:,} 条，历史来源中仅归档 {data['google_history']:,} 条，隐藏 {data['google_hidden']:,} 条。
- [系列索引](Index-Management/Google-Series-Icon-Library-Index.json)指向 [Google Play 索引](Index-Management/Google-Play-Icon-Library-Index.json)。候选登记与分片见[工作流数据](../../Workflow-Data/README.md)，未验证的候选不会进入订阅。
"""


def main_guide(root, report, history_count, flags, status):
    d = report['icon_delivery']
    inv = report['inventory']
    data = report['documentation']
    lines = [
        '# Surge 图标库', '', release_label(report), '',
        f"{SUB} · [当前交班]({HANDOFF}) · [管理规则]({RULES}) · [历史归档]({ARCHIVE})", '',
        f"在 Surge 中只需添加上方总订阅。{len(inv)} 个分库合并后共 {d['catalog']['rows']:,} 个不同地址，"
        f"包括 {d['selectable_png']['files']:,} 张仓库图片和 {d['cache']['external_urls']:,} 条作者原链。",
        '', '## 目录与加载方式', '',
        '| 目录 | 内容与维护方式 |', '|---|---|',
        f'| [个人图库]({PERSONAL}README.md) | [Apple]({APPLE}README.md) 和 [Google]({GOOGLE}README.md) 独立维护，图片在仓库托管 |',
        f"| [个人补充]({ADDITIONS}README.md) | 手工补充与 {report['surge_personal_assets']:,} 张 Surge 系统图标共用一个分库，分目录存放 |",
        f"| [作者图库]({AUTHOR}README.md) | Icons8 使用本地 PNG，其余分库使用作者原链。订阅中有 {status['not_found']:,} 条原链最近检查时未找到 |",
        f'| [工作流数据]({DATA}README.md) | [容量报告]({CAP})、缓存、来源审核、候选与兼容清单，仅用于维护 |',
        '',
        f"- Apple 和 Google 的 {d['cache']['versioned']:,} 个图片地址带有 `?v=` 参数，取值是最终 PNG 的 SHA-256。"
        "图像未变时沿用原地址。个人补充、Surge 系统图标和 Icons8 保持固定路径。客户端决定下载和清理缓存的时机。",
        "- 同一应用的不同图样可以并存。App Store 使用透明圆角，名称保留地区和历史别名。"
        f"Emoji 与 Flags 共用旗帜图片，{flags[0]} 个来源身份对应 {flags[1]} 张图片。"
        "同图不同地区仍可按名称与代码搜索。",
        "- 上游链接和版本保留在登记、映射或历史记录中。历史目录只存元数据。"
        "已验证的不同历史图样仍可从当前图库选择。",
        '', '## 分库清单', '',
        '各分库的可选引用可重叠。下表用于检查内容，无需逐个订阅。', '',
        '| 分库 | 可选引用 | 本地引用 | 作者原链 |', '|---|---:|---:|---:|']
    for path, item in inv.items():
        label = Path(path).name.removesuffix('-Icon-Library.json').removesuffix('-Current')
        lines.append(f"| [{label}]({path}) | {item['rows']:,} | {item['local_refs']:,} | {item['external_refs']:,} |")
    lines += ['', '## 个人图库与历史记录', '',
              '| 分库 | 自有 PNG | 历史记录 | 可选引用 | 未映射来源 |','|---|---:|---:|---:|---:|']
    ledgers = [item for path, item in inv.items() if path.startswith(PERSONAL)]
    for path, item in inv.items():
        if path.startswith(PERSONAL):
            label = Path(path).name.removesuffix('-Icon-Library.json').removesuffix('-Current')
            lines.append(f"| {label} | {item['physical_png']:,} | {item['history_records']:,} | {item['rows']:,} | {item['unmapped']:,} |")
    lines += [f"| 合计 | {history_count:,} | {history_count:,} | {sum(x['rows'] for x in ledgers):,} | {sum(x['unmapped'] for x in ledgers):,} |", '',
              '账本按图片归属记录 SHA-256、尺寸、首次抓取、首次登记和最近验证时间。旧数据的未知抓取时间留空。']
    lines += size_lines(d)
    lines += ['', '## 来源与发布检查', '',
              f"- App Store 当前来源 {data['apple_current']:,} 条，历史可见来源 {data['apple_history']:,} 条，隐藏 {data['apple_hidden']:,} 条，"
              f"累计版本 {report['counts']['apple_history_versions']['used']:,} 条。来源条数与图片数分别统计。",
              f"- [Google 维护状态]({GOOGLE}README.md)和[候选清单]({DATA}Google-Play-Discovery-Candidates.json)独立于订阅。"
              "新增候选需核验官方应用身份和图片。移出登记的来源仍保留历史。",
              "- 对符合条件的 Apple 历史和 Google 来源分批检查。不同 UTC 日期连续三次返回 404 或 410 时隐藏对应来源，"
              "成功复核后恢复。临时错误不触发隐藏。外链的检查与保留规则见管理规则。",
              f"- 构建和发布分开授权。检查 HTTPS、来源域名、路径、应用标识、重定向、大小、异常变动和[永久删除登记]({DATA}Deleted-Icon-Registry.json)。"
              "缓存回退也需通过验证。发布前复核构建基准、文件清单、完整目录以及文档。图像格式检查不提供病毒扫描。",
              '', '### 图标来源', '',
              f'- [个人补充登记]({ADDITIONS}Personal-Additions-Registration-Index.json)',
              f'- [Surge 系统图标]({ADDITIONS}Surge-System-Registration.json)',
              f'- [App Store 登记]({APPLE}Registration-Index/Apple-App-Store-Registration-Index.json)',
              f'- [Google Play 登记]({GOOGLE}Registration-Index/Google-Play-Registration-Index.json)',
              '- [Apple Emoji 16.0](https://github.com/iamcal/emoji-data)',
              '- [ZenLabs](https://github.com/xZenLabs/icons8-icon-pack)']
    for name, url in data['sources']:
        require(re.fullmatch('[A-Za-z0-9-]+',name) and re.fullmatch(r'https://[^\s()<>]+', url), 'invalid source link')
        lines.append(f'- [{name}]({url})')
    lines.extend(['', '下方 MIT 许可仅适用于注明的 Icons8 和 ZenLabs 来源。', '', NOTICE, ''])
    apps = load(root, APPLE + 'Registration-Index/Apple-App-Store-Registration-Index.json')['ios_apps']
    require(len(apps) == report['counts']['apple_registrations']['used'], 'Apple registration count')
    lines += ['<details>', f'<summary>App Store 登记来源（{len(apps):,} 条）</summary>', '']
    for app in apps:
        key, country = str(app['app_id']), app['country']
        require(key.isdigit() and re.fullmatch('[a-zA-Z]{2}', country), 'invalid store reference')
        lines.append(f'- [{key}](https://apps.apple.com/{country}/app/id{key})')
    lines.extend(['', '</details>', ''])
    return '\n'.join(lines)


def validate_current(report, root, version, run_id, run_number):
    require(report['version'] == version == load(root, DATA + 'HD-Coverage-Report.json')['version'],
            'release version mismatch')
    require(str(report['run_id']) == run_id and str(report['run_number']) == run_number,
            'capacity report belongs to another run')
    for path, item in report['json_bytes'].items():
        require(guarded(root, path).stat().st_size == item['used'], 'capacity size mismatch for ' + path)


def generate(root, report, baseline, write=False):
    """Only three destinations. The manual handoff always comes from the build commit."""
    facts = check_catalog(root, report)
    docs = {path:document(root, path) for path in ACTIVE - GENERATED}
    docs[README] = main_guide(root, report, *facts)
    docs[GOOGLE + README] = google_guide(root, report)
    docs[HANDOFF] = update_block(baseline, render_handoff(report, *facts))
    count = check_guides(root, docs, report['version'])
    for name in sorted(GENERATED):
        path = guarded(root, name)
        raw = docs[name].encode('utf-8')
        require(len(raw) <= MAX_BYTES, 'oversize guide ' + name)
        if write:
            path.write_bytes(raw)
        require(path.is_file() and path.read_bytes() == raw, 'out of sync ' + name)
    print('Documentation and catalog verified:', len(docs), 'active documents,', count,
          'distinct paths,', len(report['inventory']), 'packs,', facts[0], 'history entries,',
          facts[1], 'flag identities/files/shared groups,', dict(facts[2]), 'subscribed external URLs')


def check_release(write=False):
    root = Path('Icon')
    report = load(root, CAP)
    workflow = Path('.github/workflows/BuildIcons.yml').read_text(encoding='utf-8')
    versions = re.findall(r"(?m)^\s*VERSION = '(\d+[.]\d+[.]\d+)'$", workflow)
    require(len(versions) == 1, 'workflow version missing or ambiguous')
    validate_current(report, root, versions[0], os.environ['GITHUB_RUN_ID'], os.environ['GITHUB_RUN_NUMBER'])
    baseline = subprocess.check_output(['git', 'show', 'HEAD:Icon/' + HANDOFF]).decode('utf-8')
    if write:
        require(document(root, HANDOFF) == baseline, 'handoff changed after checkout')
    generate(root, report, baseline, write=write)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    check_release(parser.parse_args().write)
