"""Local catalog, policy and expression snapshot for Desktop."""
from hashlib import sha256
import ipaddress
from pathlib import Path
from time import time
import json
import re
import sqlite3
from urllib.parse import urlsplit
from . import behavior_core
from .inquiry_native import decode
PACE = ('quick_scan', 'stay_and_read')
OFF = dict(materials=False, views=False, separate_now=False)
GROWTH_POLICY = 'policy.json'
STATUS_POLICY = 'status.json'
LEGACY_FLAGS = {*OFF, 'status'}
ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,47}')
def _linked(path):
    return path.is_symlink() or path.is_junction()


def _json_file(home, name, limit):
    directory = home/'composition'
    path = directory/name
    if any(_linked(p) for p in (home, directory, path)) or not path.is_file():
        return None
    with path.open('rb') as f:
        return decode(f.read(limit+1).decode('utf8'), limit)


def policy(home):
    """Read only the growth authority. A v2 policy contains no mood bit."""
    try:
        values = _json_file(home,GROWTH_POLICY,1024)
        if type(values) is dict:
            if 'version' in values:
                if (set(values) == {*OFF, 'version'} and type(values['version']) is int
                        and values['version'] == 2 and all(type(values[k]) is bool for k in OFF)):
                    return {k: values[k] for k in OFF}
            elif set(values) <= LEGACY_FLAGS and all(type(v) is bool for v in values.values()):
                return {k: values.get(k, False) for k in OFF}
    except (OSError, ValueError, RecursionError):
        pass
    return OFF.copy()


def _status_enabled(home):
    try:
        try:
            (home/'composition'/STATUS_POLICY).lstat()
        except FileNotFoundError:
            values = _json_file(home,GROWTH_POLICY,1024)
            return (type(values) is dict and set(values) <= LEGACY_FLAGS
                    and all(type(v) is bool for v in values.values()) and values.get('status') is True)
        values = _json_file(home,STATUS_POLICY,1024)
        return (type(values) is dict and set(values) == {'version','status'}
                and type(values['version']) is int and values['version'] == 2 and values['status'] is True)
    except (OSError, ValueError, RecursionError):
        return False


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=True,
                             separators=(',', ':')).encode('ascii')).hexdigest()
def _valid_text(value, low, high):
    return (type(value) is str and low <= len(value) <= high and value == value.strip()
            and all(c.isprintable() for c in value))

def public_source(args):
    if type(args) is not dict or set(args) != {'urls'}:
        return None
    urls = args['urls']
    if type(urls) is not list or len(urls) != 1 or not _valid_text(urls[0],9,2048):
        return None
    url = urls[0]
    parsed = urlsplit(url)
    host = (parsed.hostname or '').rstrip('.')
    if (parsed.scheme != 'https' or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or parsed.port not in (None,443) or '\\' in url
            or not re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{0,61}[a-z0-9]',host)
            or host.endswith(('.local','.localhost','.internal','.lan','.home','.onion'))):
        return None
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return url, digest((host, (parsed.path or '/').rstrip('/') or '/'))
    return None


def materials(home):
    data = _json_file(home,'materials.json',32768)
    if type(data) is not list or not 1 <= len(data) <= 8:
        return ()
    ids, sources, editions = set(), set(), set()
    for row in data:
        if type(row) is not dict or set(row) != {'id','url','title','reason','source','edition_sha256','body'}:
            return ()
        if not all(type(v) is str for v in row.values()) or not ID.fullmatch(row['id']):
            return ()
        url = public_source(dict(urls=[row['url']]))
        text = row['body']
        if (not url or not all(0 < len(row[k]) <= 180 and row[k].isprintable() for k in ('title','reason','source'))
                or not 0 < len(text) <= 3000 or not text.splitlines()
                or any(not line.strip() or not line.isprintable() for line in text.splitlines())
                or '<' in text or '>' in text
                or sha256(text.encode('utf8')).hexdigest() != row['edition_sha256']
                or row['id'] in ids or url[1] in sources or row['edition_sha256'] in editions):
            return ()
        ids.add(row['id']); sources.add(url[1]); editions.add(row['edition_sha256'])
    return data
def status_snapshot(home, session, *, now=None):
    """Host-only projection; callers must authorize the focused session separately."""
    home = Path(home)
    if not _status_enabled(home):
        return {'available':False,'reason':'disabled'}
    from .expressions import snapshot
    try:
        folder = home/'behavior'
        path = folder/'verified-feedback-v1.sqlite'
        if any(_linked(p) for p in (home,folder,path)):
            return dict(available=False,reason='unavailable')
        policy = behavior_core.load_policy(folder/'policy.json')
        if not policy['enabled']:
            return dict(available=False,reason='behavior_disabled')
        behavior_core.StateStore._session(session)
        return snapshot(path,session,time() if now is None else now,
                        half_life=60*policy['affect']['half_life_minutes'],
                        limit=policy['affect']['max_expression_trait_shift'])
    except (OSError,ValueError,TypeError,sqlite3.Error):
        return dict(available=False,reason='unavailable')
