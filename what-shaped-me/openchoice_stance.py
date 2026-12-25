"""Explicit, single-user private stance journal; labels are not authentication."""
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3
import stat


_SCHEMA = """CREATE TABLE IF NOT EXISTS events (
    stance TEXT NOT NULL, revision INTEGER NOT NULL, entry TEXT NOT NULL,
    PRIMARY KEY (stance, revision)) WITHOUT ROWID"""


_ID = re.compile(r"[A-Za-z0-9_-]{1,80}")


class StanceNotFound(ValueError):
    """A read found no committed stance at its storage snapshot."""


def _private_path(path, kind, *, error=ValueError):
    """Check trusted local paths without following existing aliases. Not a lock.

    The host must prevent concurrent hostile replacement via directory ACLs.
    Kept here so the stand-alone stance reader uses the same file policy.
    """
    p = Path(path)
    if not p.is_absolute() or p.anchor.startswith(('\\\\', '//')) or p == p.parent:
        raise error('a local absolute private directory is required')
    for part in p.parts[1:]:
        if part == '..' or part.endswith((' ', '.')) or ':' in part or getattr(os.path, 'isreserved', lambda _: False)(part):
            raise error('noncanonical private path')
    for component in (*reversed(p.parents), p):
        try:
            s = component.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(s.st_mode) or getattr(s, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise error('redirected private path')
        if component != p or kind == 'dir':
            if not stat.S_ISDIR(s.st_mode):
                raise error('not a private directory')
        elif not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
            raise error('not a private file')
    return p


def _private_sqlite_path(path, check=_private_path):
    db = check(path, 'file')
    for suffix in ('-journal', '-wal', '-shm'):
        check(db.with_name(db.name + suffix), 'file')
    return db


def _validate(op, p):
    if op not in ("stance.offer", "stance.read", "stance.revise", "stance.correct"):
        raise ValueError("unsupported_operation")
    if type(p) is not dict or type(p.get("stance_id")) is not str or not _ID.fullmatch(p["stance_id"]):
        raise ValueError("invalid_payload")
    required = {"stance_id"}
    optional = set()
    if op == "stance.read":
        optional.add("history")
        if type(p.get("history", False)) is not bool:
            raise ValueError("invalid_payload")
    elif op == "stance.offer":
        required.update(("kind", "text"))
        optional.add("base_revision")
        if p.get("kind") not in ("attribution", "user_view", "choice"):
            raise ValueError("invalid_payload")
    elif op == "stance.correct":
        required.update(("base_revision", "target_id"))
    else:
        required.update(("base_revision", "action"))
        action = p.get("action")
        if action == "reflect":
            required.update(("choice_revision", "text"))
            if type(p.get("choice_revision")) is not int or p["choice_revision"] < 1:
                raise ValueError("invalid_choice")
        elif action == "choose":
            required.add("text")
            optional.add("basis_ids")
        elif action == "decline":
            required.add("target_id")
        elif action == "shelve":
            optional.add("target_id")
        elif action != "withdraw":
            raise ValueError("invalid_payload")
        if action != "reflect":
            optional.add("reason")
            if "reason" in p and (type(p["reason"]) is not str or not p["reason"].strip() or len(p["reason"]) > 2048):
                raise ValueError("invalid_reason")
    if not required <= p.keys() <= required | optional:
        raise ValueError("invalid_payload")
    base = p.get("base_revision", 0)
    if type(base) is not int or base < 0:
        raise ValueError("invalid_payload")
    if "text" in p:
        text = p["text"]
        if type(text) is not str or not 0 < len(text) <= 4096 or not text.strip():
            raise ValueError("invalid_payload")
    if "target_id" in p and (type(p["target_id"]) is not str or not 0 < len(p["target_id"]) <= 128):
        raise ValueError("invalid_payload")
    refs = p.get("basis_ids", [])
    if (type(refs) is not list or len(refs) > 32
            or any(type(r) is not str or not 0 < len(r) <= 128 for r in refs)
            or len(set(refs)) != len(refs)):
        raise ValueError("invalid_payload")


def _view(stance, events, history):
    current = None
    attrs, views = {}, {}
    status = "open"
    for event in events:
        kind = event["kind"]
        if kind == "choice":
            status = "chosen"
            current = {"text": event["text"], "basis_ids": list(event.get("basis_ids", [])),
                       "revision": event["revision"]}
            if "reason" in event:
                current["reason"] = event["reason"]
        elif kind == "reflection":
            if current and current["revision"] == event["choice_revision"]:
                current["latest_reflection"] = {"revision":event["revision"], "text":event["text"]}
        elif kind == "attribution":
            attrs[event["id"]] = {"id": event["id"], "text": event["text"]}
        elif kind == "user_view":
            views[event["id"]] = {"id": event["id"], "text": event["text"], "status": "pending"}
        elif kind in ("shelved", "declined", "withdrawn"):
            if "target_id" in event:
                views[event["target_id"]]["status"] = kind
            else:
                current, status = None, kind
        elif kind == "correction":
            target = event["target_id"]
            del attrs[target]
            if current and target in current["basis_ids"]:
                current["basis_ids"].remove(target)
    result = {"stance_id": stance, "revision": len(events), "current": current,
              "status": status, "attributions": list(attrs.values()), "user_views": list(views.values())}
    if history:
        result["history"] = events
    return result


def _entry(op, p, view):
    base = view["revision"]
    valid = {a["id"] for a in view["attributions"]}
    if op == "stance.offer" and p.get("kind") in ("attribution", "user_view"):
        return {"kind": p["kind"], "id": f"{view['stance_id']}@{base+1}", "text": p["text"]}
    if op == "stance.revise" and base:
        action = p.get("action")
        if action == "reflect":
            if not view["current"] or p["choice_revision"] != view["current"]["revision"]:
                raise ValueError("inactive_choice")
            return {"kind":"reflection", "choice_revision":p["choice_revision"], "text":p["text"]}
        if "target_id" in p and action in ("shelve", "decline"):
            if p["target_id"] not in {item["id"] for item in view["user_views"]}:
                raise ValueError("unknown_user_view")
            return {"kind": "shelved" if action == "shelve" else "declined", "target_id": p["target_id"]}
        if action in ("shelve", "withdraw"):
            return {"kind": "shelved" if action == "shelve" else "withdrawn"}
    if op == "stance.correct":
        if p.get("target_id") not in valid:
            raise ValueError("unavailable_basis")
        return {"kind": "correction", "target_id": p["target_id"]}
    if ((op == "stance.offer" and p.get("kind") == "choice" and not base)
            or (op == "stance.revise" and p.get("action") == "choose" and base)):
        refs = p.get("basis_ids", [])
        if any(ref not in valid for ref in refs):
            raise ValueError("unavailable_basis")
        return {"kind": "choice", "text": p["text"], "basis_ids": refs}
    raise ValueError("unsupported_operation")


def dispatch(op, payload, *, state_dir, intent=None):
    """Read or append to exactly one named stance. No default store or global lookup."""
    _validate(op, payload)
    stance = payload["stance_id"]
    root = _private_path(state_dir, "dir")
    path = _private_sqlite_path(root / "openchoice_stance_v1.sqlite3")
    reading = op == "stance.read"
    if reading:
        try:
            path.stat()
        except FileNotFoundError:
            raise StanceNotFound("unknown_stance") from None
    elif not path.exists():
        if op != "stance.offer":
            raise ValueError("unknown_stance")
        if payload.get("base_revision", 0) != 0:
            raise ValueError("stale_revision")
    if not reading:
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
    uri = path.as_uri() + ("?mode=ro" if reading else "?mode=rwc")
    with closing(sqlite3.connect(uri, uri=True)) as db, db:
        if not reading:
            db.execute("BEGIN IMMEDIATE")
            db.execute(_SCHEMA)
        else:
            db.execute("BEGIN")
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='events' COLLATE NOCASE").fetchone():
                raise StanceNotFound("unknown_stance")
        def apply(db):
            events = [json.loads(row[0]) for row in db.execute(
                "SELECT entry FROM events WHERE stance=? ORDER BY revision", (stance,))]
            if not events:
                if reading:
                    raise StanceNotFound("unknown_stance")
                if op != "stance.offer":
                    raise ValueError("unknown_stance")
            if reading:
                return _view(stance, events, payload.get("history", False))
            base = len(events)
            if payload.get("base_revision", 0) != base:
                raise ValueError("stale_revision")
            if op == "stance.offer" and payload["kind"] == "attribution" and any(
                    e["kind"] == "attribution" and e["text"] == payload["text"] for e in events):
                raise ValueError("duplicate_attribution")
            event = _entry(op, payload, _view(stance, events, False))
            if "reason" in payload:
                event["reason"] = payload["reason"]
            event["revision"] = base + 1
            db.execute("INSERT INTO events VALUES (?,?,?)", (stance, base + 1, json.dumps(event)))
            return _view(stance, [*events, event], False)
        return intent.sql(db, apply) if intent and not reading else apply(db)
