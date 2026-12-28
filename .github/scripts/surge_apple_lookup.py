"""Paced, storefront-specific App Store lookups. No image is trusted on position."""
from collections import Counter
from http.client import HTTPException
import re
import time

BATCH_SIZE = 10
INTERVAL = 3.2
KEY = re.compile(r'[a-z]{2}:[1-9][0-9]{0,19}')


def batches(keys):
    """Keep the first requested region first. Never mix storefronts or duplicate IDs."""
    regions, groups = {}, []
    seen = set()
    for key in keys:
        if not KEY.fullmatch(key) or key in seen:
            raise ValueError('Invalid or duplicate lookup key')
        seen.add(key)
        country = key[:2]
        if country not in regions or len(regions[country]) == BATCH_SIZE:
            regions[country] = []
            groups.append(regions[country])
        regions[country].append(key)
    yield from groups


def lookup_url(group):
    if not 1 <= len(group) <= BATCH_SIZE or list(batches(group)) != [group]:
        raise ValueError('Invalid lookup group')
    ids = ','.join(key[3:] for key in group)
    return f'https://itunes.apple.com/lookup?id={ids}&country={group[0][:2]}&entity=software'


def parse_result(response, group, valid_url):
    """Only an exact, unique software track ID and an approved artwork URL can pass."""
    results = response.get('results') if isinstance(response, dict) else None
    if not isinstance(results, list):
        return {}, dict.fromkeys(group, 'malformed')
    matches = {k[3:]: [] for k in group}
    for row in results:
        if isinstance(row, dict) and row.get('kind') == 'software':
            ident = str(row.get('trackId'))
            if ident in matches:
                matches[ident].append(row)
    found, errors = {}, {}
    for key in group:
        rows = matches[key[3:]]
        if len(rows) != 1:
            errors[key] = 'ambiguous' if rows else 'missing'
            continue
        for field in ('artworkUrl512', 'artworkUrl100', 'artworkUrl60'):
            url = rows[0].get(field)
            if valid_url('iOS', url):
                found[key] = url
                break
        else:
            errors[key] = 'artwork'
    return found, errors


def query_apple(keys, state, request, valid_url, deadline, *, timer=time, max_requests=240):
    """Batch and then retry only unverified keys once in isolation, within both budgets."""
    started = timer.monotonic()
    ready = started
    images, errors, attempted = {}, {}, {}
    counts = Counter()
    stopped = None
    outages = 0

    def query(group, retry=False):
        nonlocal ready, stopped, outages
        url = lookup_url(group)
        if counts['requests'] >= max_requests:
            stopped = 'request_budget'
            return
        if max(ready, timer.monotonic()) >= deadline:
            stopped = 'deadline'
            return
        wait = ready - timer.monotonic()
        if wait > 0:
            timer.sleep(wait)
        if timer.monotonic() >= deadline:
            stopped = 'deadline'
            return
        counts['requests'] += 1
        counts['batch_requests'] += int(len(group) > 1)
        counts['single_retries'] += int(retry)
        attempted.update(dict.fromkeys(group, int(timer.time())))
        try:
            payload = request(url)
        except (OSError, ValueError, HTTPException) as exc:
            if getattr(exc, 'code', None) == 429:
                stopped = 'rate_limited'
            outages += 1
            if outages >= 3 and not stopped:
                stopped = 'transport'
            errors.update(dict.fromkeys(group, stopped or 'transport'))
        else:
            outages = 0
            ok, failed = parse_result(payload, group, valid_url)
            images.update(ok)
            errors.update(failed)
            for key in ok:
                errors.pop(key, None)
            if retry:
                counts['recovered'] += len(ok)
        ready = timer.monotonic() + INTERVAL

    retry_keys = []
    for group in batches(keys):
        query(group)
        if stopped:
            break
        if len(group) > 1:
            retry_keys.extend(key for key in group if key in errors)
    for key in retry_keys:
        if stopped:
            break
        query([key], retry=True)

    if images.keys() & errors.keys() or (images.keys() | errors.keys()) != attempted.keys():
        raise ValueError('Apple response accounting mismatch')
    for key, at in attempted.items():
        row = {'at': at, 'ok': key in images}
        if key in errors:
            old = state.get(key, {})
            streak = 1 if old.get('ok', True) else min(3, old.get('failures', 1) + 1)
            row.update(failures=streak, reason=errors[key])
        state[key] = row
    metrics = {k: counts[k] for k in ('requests','batch_requests','single_retries','recovered')}
    metrics.update(attempted=len(attempted), succeeded=len(images),
                   failures=dict(Counter(errors.values())), stopped=stopped,
                   elapsed_seconds=round(timer.monotonic()-started, 2),
                   budget_deferred=len(keys)-len(attempted))
    return images, set(attempted), metrics


def retry_delay(row):
    """Repeated ID or artwork failures cool down for 6, 12, then 24 hours."""
    streak = row.get('failures', 1)
    if type(streak) is not int or not 1 <= streak <= 3:
        raise ValueError('Invalid Apple failure count')
    if row.get('reason') in ('transport', 'rate_limited', 'malformed'):
        return 6*3600
    return 6*3600 * 2**(streak-1)


def coverage(state, registered, now):
    """Report actual rolling coverage separately from all-time tracking."""
    if not set(state) <= registered:
        raise ValueError('Unregistered Apple lookup key')
    fresh = [row for row in state.values() if 0 <= now-row['at'] <= 72*3600]
    pending = [row['at']+retry_delay(row) for row in state.values() if not row['ok']]
    return dict(registered=len(registered), tracked=len(state), unchecked=len(registered)-len(state),
                checked_72h=len(fresh), successful_72h=sum(r['ok'] for r in fresh),
                failed_latest=len(pending), next_retry_epoch=min(pending, default=None))
