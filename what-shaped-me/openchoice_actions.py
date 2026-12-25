"""Explicit local actions. Only the host supplies a private state_dir, never a payload."""
from functools import lru_cache
from pathlib import Path

from . import inquiry_studio as studio


class PrivateReadNotFound(LookupError):
    """An explicit private item was absent in the read snapshot."""


def dispatch(op, payload, *, state_dir, intent=None):
    studio.need(type(op) is str and type(payload) is dict, 'invalid action')
    studio.need('state_dir' not in payload, 'state_dir is host-only')
    root = studio._private_path(state_dir, 'dir')
    if intent:
        intent.check()
    if op in ('notes.receipt','studio.receipt','stance.receipt'):
        return _lookup(root, op.split('.')[0], intent=intent, **payload)
    if op in ('notes.list', 'stance.list'):
        from .private_index import index
        return index(root, op.split('.')[0], payload)
    if op.startswith('stance.'):
        from . import openchoice_stance
        if op == 'stance.read':
            try:
                return openchoice_stance.dispatch(op, payload, state_dir=root, intent=intent)
            except openchoice_stance.StanceNotFound:
                raise PrivateReadNotFound() from None
        return openchoice_stance.dispatch(op, payload, state_dir=root, intent=intent)
    if op in ('notes.read', 'notes.put', 'notes.annotate'):
        return _notes(op, payload, root, intent)
    if op in ('studio.list', 'studio.open'):
        return studio._private_read(root/'studio', op.split('.')[1], payload)
    if op == 'studio.new':
        studio.keys(payload, (), ('draft', 'question'))
        studio.need(payload, 'empty workpad')
        for k in payload:
            studio.text(payload[k], 4000 if k == 'draft' else 1200)
        with studio._PrivateWorkpad(root/'studio') as h:
            return h.mutate('new', payload, intent)
    if op in ('studio.append', 'studio.revise', 'studio.stop'):
        if op == 'studio.stop':
            studio.keys(payload, ('work', 'base_revision'))
        else:
            studio.keys(payload, ('work', 'base_revision', 'body'))
        studio.need(studio._private_path(root/'studio/main/state.json', 'file').exists(),
                    'unknown or stopped private work')
        with studio._PrivateWorkpad(root/'studio') as h:
            return h.mutate(op.split('.')[1], payload, intent)
    raise ValueError('unknown private action')


def _lookup(root, family, key, *, intent=None, id_only=False):
    # Snapshot only. Absence may race an in-flight write: it is NOT a reason
    # to retry. A lookup never opens a writer, initializes a store, or locks a desk.
    import json
    import sqlite3
    from contextlib import closing
    from .openchoice_receipts import FIELDS
    from .openchoice_stance import _private_sqlite_path
    row = None
    if family == 'studio':
        state = studio._read(root/'studio', studio._private_path)
        row = (state or {}).get('openchoice_receipts_v1', {}).get(key)
    else:
        name = {'notes':'notes.sqlite3', 'stance':'openchoice_stance_v1.sqlite3'}[family]
        dbpath = _private_sqlite_path(root/name, studio._private_path)
        if dbpath.exists():
            with closing(sqlite3.connect(dbpath.as_uri()+'?mode=ro', uri=True)) as db:
                db.execute('BEGIN')
                if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='openchoice_receipts_v1' COLLATE NOCASE").fetchone():
                    row = db.execute('SELECT binding,receipt FROM openchoice_receipts_v1 WHERE key=?',(key,)).fetchone()
                    if row is not None:
                        row = row[0], json.loads(row[1])
    if row is None:
        return {'status':'not_recorded'}
    if intent is not None:
        return {'status':'committed', 'scope':'verified_intent', 'receipt':intent.replay(row)}
    receipt = {k:row[1][k] for k in FIELDS[family] if k in row[1]}
    answer = {'status':'committed', 'receipt':receipt}
    if id_only:
        answer['scope'] = 'id_only'
    return answer


@lru_cache(maxsize=1)
def _notebook():
    from . import notebook
    return notebook


def _notes(op, payload, root, intent):
    # Existing API and SQLite transaction semantics, not a new file action.

    required, optional = {
        'notes.read': (('page',), ('version',)),
        'notes.put': (('page', 'text'), ('expected',)),
        'notes.annotate': (('page', 'version', 'quote', 'text'), ()),
    }[op]
    studio.keys(payload, required, optional)
    from .openchoice_stance import _private_sqlite_path
    db = _private_sqlite_path(root/'notes.sqlite3', studio._private_path)
    if op == 'notes.put' and payload.get('expected', 0) == 0:
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
    api = _notebook()
    book = api.Notebook(db, transaction=intent.sql if intent else None)
    if op == 'notes.read':
        try:
            result = book.read(**payload)
        except api.PageNotFound:
            raise PrivateReadNotFound() from None
    else:
        method = {'notes.put': book.put, 'notes.annotate': book.annotate}[op]
        result = method(**payload)
    return dict(result, source='private_notes')
