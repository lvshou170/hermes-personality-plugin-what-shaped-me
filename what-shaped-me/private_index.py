"""Explicit, paginated page/stance discovery without exposing body or history."""
from contextlib import closing
import sqlite3


def index(root, family, payload):
    from .inquiry_studio import _private_path
    from .openchoice_stance import _private_sqlite_path
    offset = payload.get("offset", 0)
    if set(payload) - {"offset"} or type(offset) is not int or not 0 <= offset <= 100000:
        raise ValueError("invalid_offset")
    query = {
        "notes": ("notes.sqlite3", "SELECT page,version FROM pages ORDER BY page LIMIT 21 OFFSET ?", "page", "version"),
        "stance": ("openchoice_stance_v1.sqlite3",
                   "SELECT stance,MAX(revision) FROM events GROUP BY stance ORDER BY stance LIMIT 21 OFFSET ?",
                   "stance_id", "revision"),
    }
    name, sql, label, version = query[family]
    path = _private_sqlite_path(root/name, _private_path)
    rows = []
    if path.exists():
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True, timeout=0.2)) as db:
            rows = db.execute(sql, (offset,)).fetchall()
    return {"items": [{label:k, version:v} for k,v in rows[:20]],
            "next_offset": offset + 20 if len(rows) > 20 else None}
