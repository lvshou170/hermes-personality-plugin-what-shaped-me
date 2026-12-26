"""Use verified checks for local, decaying expression only. Never set action policy."""
from contextlib import closing
from pathlib import Path
import sqlite3
from time import time

from . import behavior_core as core
from .behavior_native import _trusted_native_source
from .dialogue import compose, previous_exchange
from .evidence import Checks, _key


def snapshot(path, session, now, *, half_life=1800, limit=0.2):
    if not path.is_file():
        return {"available":False,"reason":"missing"}
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.1)) as db:
        rows = db.execute("SELECT outcome,stamp FROM checks WHERE session=? AND stamp BETWEEN ? AND ?",
                          (_key(session), now-86400, now)).fetchall()
    if not rows:
        return {"available":False,"reason":"no_recent_check"}
    def score(kind, amount):
        return min(limit, sum(amount * 2 ** ((stamp-now)/half_life) for name, stamp in rows if name == kind))
    return dict(available=True, source="verified_checks", updated_at=max(row[1] for row in rows),
                engagement_delta=score("passed",.08), caution_delta=score("failed",.10))


def settle(path, values, events, now):
    session = _key(values["session_id"])
    admission = _key(values["session_id"], values["task_id"], values["turn_id"])
    if not session or not admission or not events:
        return
    with closing(sqlite3.connect(path, timeout=0.2)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS visits (admission BLOB PRIMARY KEY, stamp REAL)")
        db.execute("CREATE TABLE IF NOT EXISTS checks (session BLOB, item BLOB, outcome TEXT, stamp REAL, PRIMARY KEY(session,item))")
        if not db.execute("INSERT OR IGNORE INTO visits VALUES(?,?)", (admission, now)).rowcount:
            return
        for key, value in events:
            db.execute("""INSERT INTO checks VALUES(?,?,?,?) ON CONFLICT(session,item) DO UPDATE SET
                          outcome=excluded.outcome,stamp=excluded.stamp
                          WHERE excluded.stamp>=checks.stamp""", (session,key,value,now))
        db.execute("DELETE FROM checks WHERE stamp < ?", (now-86400,))
        db.execute("DELETE FROM visits WHERE stamp < ?", (now-86400,))


def register_dialogue(ctx, base, languages=None):
    observations = Checks()
    folder = base.home / "behavior"
    database = folder / "verified-feedback-v1.sqlite"

    def enabled():
        if (Path(base.active_home()).resolve() != base.home or base.active_profile() != "default"
                or not folder.is_dir() or folder.resolve() != folder or database.resolve() != database):
            return None
        policy = core.load_policy(folder / "policy.json")
        return policy if policy["enabled"] else None

    def before(**values):
        if values.get("platform") not in ("local", "desktop", "cli") or not enabled():
            return {}
        if languages is not None:
            from .languages import command
            if command(values.get("user_message")):
                return {}
        previous = previous_exchange(values.get("conversation_history"))
        signal = observations.open_turn(values, previous.calls)
        cue = compose(values.get("user_message"), previous, signal)
        if not cue:
            return {}
        if languages is not None:
            from .evidence import _key
            from .dialogue import _text
            from . import desktop_text, phrasing
            lang=languages.current(_key(values.get("session_id") or ""))
            if lang!="zh":
                cue=desktop_text.dialogue(_text(values.get("user_message")),lang,previous)
            style=phrasing.cue(values.get("user_message"),lang)
            if style:
                cue+=" "+style
        return {"context": cue}

    def observe(**values):
        if values.get("tool_name") in ("terminal","functions.terminal") and _trusted_native_source(values):
            observations.observe(**values)

    def finish(**values):
        if not enabled():
            return {}
        # Only correlate final call IDs, never parse displayed stdout or user prose.
        calls = []
        for row in reversed((values.get("conversation_history") or [])[-128:]):
            if not isinstance(row, dict):
                continue
            if row.get("role") == "user":
                break
            if row.get("role") == "tool" and row.get("name") in ("terminal", "functions.terminal"):
                calls.append(_key(row.get("tool_call_id")))
        turn = _key(values.get("session_id"), values.get("task_id"), values.get("turn_id"))
        if not calls or None in calls or len(set(calls)) != len(calls):
            return {}
        with observations.lock:
            observations._expire()
            if turn not in observations.turns:
                return {}
            observed = observations.turns[turn][2]
            if any(c not in observed for c in calls):
                return {}
            events = [observed[c] for c in reversed(calls) if observed[c]]
        settle(database, values, events, time())
        return {}

    ctx.register_hook("pre_llm_call", before)
    ctx.register_hook("post_tool_call", observe)
    ctx.register_hook("post_llm_call", finish)
