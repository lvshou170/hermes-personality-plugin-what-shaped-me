"""Local, explicit author notes for one caller-isolated workbook."""
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
import json


class PageNotFound(KeyError):
    """A read found no committed page at its storage snapshot."""


class VersionConflict(ValueError):
    """Expected page version did not match (0 means absent)."""

    def __init__(self, expected, actual):
        self.expected, self.actual = expected, actual
        super().__init__(f"expected version {expected}, current {actual}")


def _string(field, value, *, allow_empty=False):
    if type(value) is not str or (not allow_empty and not value):
        raise ValueError(f"invalid {field}")
    value.encode("utf-8")  # Reject unpaired surrogates before starting a transaction.


def _version(value, minimum):
    if type(value) is not int or value < minimum:
        raise ValueError(f"version must be an integer >= {minimum}")


class Notebook:
    def __init__(self, db_path, *, transaction=None):
        self._transaction = transaction
        self._path = Path(db_path).absolute()

    @contextmanager
    def _session(self, page, mode):
        if mode == "ro":
            try:
                self._path.stat()
            except FileNotFoundError:
                raise PageNotFound(page) from None
        elif mode != "rwc" and not self._path.exists():
            raise KeyError(page)
        uri = self._path.as_uri() + "?mode=" + mode
        with closing(sqlite3.connect(uri, uri=True, isolation_level=None)) as db, db:
            db.execute("BEGIN" if mode == "ro" else "BEGIN IMMEDIATE")
            yield db

    def _write(self, page, mode, apply):
        with self._session(page, mode) as db:
            return self._transaction(db, apply) if self._transaction else apply(db)

    def put(self, page, text, expected=0):
        _string("page", page)
        _string("text", text, allow_empty=True)
        _version(expected, 0)
        if expected != 0 and not self._path.exists():
            raise VersionConflict(expected, 0)
        def apply(db):
            db.execute("CREATE TABLE IF NOT EXISTS pages (page TEXT PRIMARY KEY, version INTEGER NOT NULL, text TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS notes (page TEXT NOT NULL, version INTEGER NOT NULL, start INTEGER NOT NULL, end INTEGER NOT NULL, quote TEXT NOT NULL, text TEXT NOT NULL)")
            row = db.execute("SELECT version FROM pages WHERE page=?", (page,)).fetchone()
            actual = row[0] if row else 0
            if expected != actual:
                raise VersionConflict(expected, actual)
            version = actual + 1
            if row:
                # Archive the exact prior text and its annotations in the same CAS transaction.
                db.execute("CREATE TABLE IF NOT EXISTS page_history_v1 (page TEXT,version INTEGER,text TEXT,annotations TEXT,PRIMARY KEY(page,version))")
                previous = db.execute("SELECT text FROM pages WHERE page=?", (page,)).fetchone()[0]
                annotations = [dict(zip(("page","version","start","end","quote","text"), data))
                               for data in db.execute("SELECT page,version,start,end,quote,text FROM notes WHERE page=? AND version=? ORDER BY rowid",(page,actual))]
                db.execute("INSERT INTO page_history_v1 VALUES(?,?,?,?)", (page,actual,previous,json.dumps(annotations)))
                db.execute("DELETE FROM notes WHERE page=?", (page,))
                db.execute("UPDATE pages SET version=?, text=? WHERE page=?", (version, text, page))
            else:
                db.execute("INSERT INTO pages VALUES (?, ?, ?)", (page, version, text))
            return dict(page=page, version=version, text=text, annotations=[])
        return self._write(page, "rwc", apply)

    def read(self, page, version=None):
        if version is not None:
            _version(version, 1)
        _string("page", page)
        with self._session(page, "ro") as db:
            # An initial writer can have created the file but not committed its schema.
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='pages' COLLATE NOCASE").fetchone():
                raise PageNotFound(page)
            row = db.execute("SELECT version, text FROM pages WHERE page=?", (page,)).fetchone()
            if row is None:
                raise PageNotFound(page)
            if version is not None and version != row[0]:
                if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='page_history_v1' COLLATE NOCASE").fetchone():
                    raise PageNotFound(page)
                old = db.execute("SELECT text,annotations FROM page_history_v1 WHERE page=? AND version=?", (page,version)).fetchone()
                if old is None:
                    raise PageNotFound(page)
                return dict(page=page,version=version,text=old[0],annotations=json.loads(old[1]))
            db.row_factory = sqlite3.Row
            notes = db.execute("SELECT * FROM notes WHERE page=? AND version=? ORDER BY rowid", (page, row[0]))
            return dict(page=page, version=row[0], text=row[1], annotations=[dict(n) for n in notes])

    def annotate(self, page, version, quote, text):
        _string("page", page)
        _string("quote", quote)
        _string("text", text)
        _version(version, 1)
        def apply(db):
            row = db.execute("SELECT version, text FROM pages WHERE page=?", (page,)).fetchone()
            if row is None:
                raise KeyError(page)
            if version != row[0]:
                raise VersionConflict(version, row[0])
            original = row[1]
            start = original.find(quote)
            if not quote or start < 0:
                raise ValueError("quote must be nonempty and match the original exactly")
            if original.find(quote, start + 1) >= 0:
                raise ValueError("quote is ambiguous")
            note = dict(page=page, version=version, start=start, end=start + len(quote), quote=quote, text=text)
            db.execute("INSERT INTO notes VALUES (:page, :version, :start, :end, :quote, :text)", note)
            return note
        return self._write(page, "rw", apply)
