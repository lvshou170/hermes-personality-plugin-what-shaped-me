"""Private draft revisions. No network requests, reader subprocesses or fixed paths."""
import json
import os
import secrets
import threading
from copy import deepcopy
from pathlib import Path


class Refused(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)

MAX_WORKS = 96
MAX_EDITS = 32

def keys(obj, required, optional=()):
    need(type(obj) is dict and set(required) <= obj.keys() <= set(required) | set(optional), 'unexpected or missing fields')

def text(value, limit):
    need(type(value) is str and value.strip() and len(value) <= limit and '\x00' not in value, 'invalid text')
    try: value.encode('utf8')
    except UnicodeError: raise Refused('invalid unicode') from None
    return value

def uid(): return secrets.token_hex(16)
def _blank():
    return dict(version=1, enabled=True, epoch=0, works={}, attempts=[], invalid=[], dislikes=[])

class SnapshotLimit(Exception):
    """The caller requested a bounded read of the private workpad."""


def _read(root, check, *, max_bytes=None):
    p = check(root/'main'/'state.json','file')
    if not p.exists(): return None
    if max_bytes is None:
        raw = p.read_bytes()
    else:
        with p.open("rb") as stream:
            raw = stream.read(max_bytes+1)
        if len(raw)>max_bytes:
            raise SnapshotLimit
    d = json.loads(raw)
    need(type(d) is dict and d.get('version') == 1, 'unsupported desk')
    return d

def _sketch_body(w):
    # A question-only sketch has a revision ID but no body in v1 storage.
    body = w['revisions'][-1]['body']
    return w['question'] if body is None else body
def _lock(f):
    if os.name == 'nt':
        import msvcrt
        f.seek(0); msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
    else:
        import fcntl
        fcntl.flock(f,fcntl.LOCK_EX | fcntl.LOCK_NB)

class StudioHost:
    def _start_writer(self, check):
        self._check = check
        main = self._root/'main'
        self._lock = check(main/'writer.lock','file').open('a+b')
        try:
            _lock(self._lock)
            self._d = _read(self._root, check)
            if self._d is None:
                self._d = _blank(); self._save()
        except BaseException:
            self.close(); raise
    def _save(self):
        main = self._root/'main'
        try:
            dest = self._check(main/'state.json','file')
            tmp = self._check(main/'state.next','file')
            with tmp.open('wb') as f:
                f.write(json.dumps(self._d,ensure_ascii=False,separators=(',',':')).encode()); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,dest)
        except BaseException:
            # No further effects on a handle with ambiguous durable state.
            self.close(); raise
    def close(self):
        with self._gate:
            self._turn = None
            if self._lock is not None: self._lock.close(); self._lock = None
    def __enter__(self): return self
    def __exit__(self,*unused): self.close()
    def _on(self): need(self._lock is not None and self._d['enabled'],'studio closed')
    def _work(self,wid):
        need(type(wid) is str and wid in self._d['works'],'unknown work')
        return self._d['works'][wid]
    def _author(self,data,origin,status,mat):
        w=dict(id=uid(),origin=origin,question=data.get('question'),draft=data.get('draft'),card=data.get('card'),
               inquiry=data.get('question') if mat else None,status=status,observation=None,withdrawn=False,
               url=None,digest=None,anchor=None,revisions=[],uses=[])
        w.update(mat)
        w['revisions'].append(dict(id=uid(),parent=None,body=w['draft'],observation=None))
        self._d['works'][w['id']]=w
        return w
    def _resume_in_memory(self,data):
        a = data['action']
        edit = a in ('revise','append')
        keys(data,('action','work','body','base_revision') if edit else ('action','work'))
        w = self._work(data['work'])
        obs = w['observation']['id'] if w['observation'] else None; prev = w['revisions'][-1]['id']
        if edit:
            # Same writer gate as act(): never silently rebase an old edit onto prev.
            need(type(data['base_revision']) is str and data['base_revision'] == prev, 'stale revision')
            body = text(data['body'],4000)
            if a == 'append':
                need(w['status'] == 'sketch' and obs is None, 'not an unassigned workpad')
                body = text(_sketch_body(w) + body,4000)
            w['revisions'].append(dict(id=uid(),parent=prev,body=body,observation=obs))
        elif a == 'drop': w['status'] = 'shelved'
        else: need(a == 'continue','unknown action')
        w['uses'].append(dict(id=uid(),action=a,revision=w['revisions'][-1]['id'],observation=obs))
def _private_path(path, kind):
    # Only private workspace operations need this module; legacy Studio is independent.
    if __package__:
        from .openchoice_stance import _private_path as check
    else:
        from openchoice_stance import _private_path as check
    return check(path, kind, error=Refused)


def _private_live(w):
    # Storage provenance only. No writer identity, evidence or shared-persona claim.
    return w['origin'] == 'private_space' and w['status'] == 'sketch' and not w['withdrawn']


def _private_work(d, wid):
    w = d['works'].get(wid) if d and d['enabled'] and type(wid) is str else None
    need(w and _private_live(w), 'unknown or stopped private work')
    return w


def _receipt(w):
    return dict(work=w['id'], revision=w['revisions'][-1]['id'], status=w['status'],
                origin=w['origin'], source='private_studio')


def _private_read(root, op, payload):
    keys(payload, () if op == 'list' else ('work',))
    d = _read(root, _private_path)
    if op == 'list':
        return {'items': [{'work': w['id']} for w in d['works'].values() if _private_live(w)]
                if d and d['enabled'] else []}
    w = _private_work(d, payload['work'])
    return dict(_receipt(w), question=w['question'], body=_sketch_body(w),
                parent_revision=w['revisions'][-1]['parent'])


class _PrivateWorkpad(StudioHost):
    """Narrow adapter uses only sketch storage and writer lock, never a menu or reader."""
    def __init__(self, root):
        self._root = root
        self._turn = None
        self._gate = threading.RLock()
        _private_path(root/'main', 'dir').mkdir(mode=0o700, parents=True, exist_ok=True)
        self._start_writer(_private_path)

    def new(self, payload):
        return self.mutate('new', payload)

    def change(self, action, payload):
        need(action in ('append','revise','stop'), 'unknown private action')
        return self.mutate(action, payload)

    def mutate(self, action, payload, intent=None):
        # The OS writer lock covers load/check/change/replace. Never save a
        # work revision separately from the receipt which identifies it.
        self._on()
        if intent:
            intent.check()
        rows = self._d.get('openchoice_receipts_v1', {})
        if intent and intent.key in rows:
            return intent.replay(rows[intent.key])
        result = self._new_private(payload) if action == 'new' else self._change_private(action, payload)
        if intent:
            if action != 'stop':
                intent.observe_body(_sketch_body(self._d['works'][result['work']]))
            self._d.setdefault('openchoice_receipts_v1', {})[intent.key] = [intent.binding,intent.summarize(result)]
            intent.check()
        self._save()
        return result

    def _new_private(self, payload):
        self._on()
        need(len(self._d['works']) < MAX_WORKS, 'workpad full')
        w = self._author(payload, 'private_space', 'sketch', {})
        return _receipt(w)

    def _change_private(self, action, payload):
        self._on()
        w = _private_work(self._d, payload['work'])
        if action == 'stop':
            base = payload.get('base_revision')
            need(type(base) is str and base == w['revisions'][-1]['id'], 'stale revision')
            request = dict(action='drop', work=w['id'])
        else:
            need(len(w['revisions']) < MAX_EDITS, 'revision limit')
            request = dict(payload, action=action)
        self._resume_in_memory(request)
        return _receipt(w)
