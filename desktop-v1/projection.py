"""Session-local, bounded state. No prompts, tool payloads or literal answers enter this store."""
from contextlib import closing
from hashlib import sha256
import sqlite3
from time import time

from . import composition_native as composition
from .behavior_core import load_policy
from .evidence import _key
from .openchoice_stance import _private_sqlite_path

AXES = ("curiosity", "enjoyment", "groundedness", "concern", "frustration")
HALF = (2400, 1800, 3600, 2700, 1800)
ACTIVITIES = ("conversation", "exploration", "creative_work", "technical_work")
TONES = ("brighter", "steady", "heavier")
ACTIONS = ("notes", "studio", "stance", "read", "choice", "proposal")
LIMIT = 96
STRENGTH = {"light":.12,"normal":.25,"strong":.40}


def enabled(home):
    folder = home/"behavior"
    return (composition._status_enabled(home)
            and all(not composition._linked(p) for p in (home,folder,folder/"policy.json"))
            and load_policy(folder/"policy.json")["enabled"] is True)


def database(home):
    return _private_sqlite_path(home/"behavior/panel-v1.sqlite")


def digest(text):
    return sha256(text.encode()).digest() if type(text) is str and text.strip() else None


def record(home, session, identity, activity, report, actions, now):
    if not enabled(home) or activity not in ACTIVITIES or not _key(session):
        return False
    path = database(home)
    stamp = float(now)
    value = report or {}
    items = ",".join(k for k in (*ACTIONS,"journal") if k in actions)
    with closing(sqlite3.connect(path, timeout=.4)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS moments (
                   id INTEGER PRIMARY KEY, episode BLOB UNIQUE, session BLOB, stamp REAL, activity TEXT,
                   tone TEXT, axis TEXT, willingness INTEGER, actions TEXT)""")
        db.execute("CREATE INDEX IF NOT EXISTS scope ON moments(session, stamp DESC)")
        # A side table keeps the v0.5 reader functional on rollback.
        db.execute("CREATE TABLE IF NOT EXISTS nuances (episode BLOB PRIMARY KEY,second TEXT, strength TEXT)")
        if not db.execute("INSERT OR IGNORE INTO moments(episode,session,stamp,activity,tone,axis,willingness,actions) "
                          "VALUES(?,?,?,?,?,?,?,?)", (identity,_key(session),stamp,activity,
                          value.get("tone"),value.get("axis"),value.get("willingness"),items)).rowcount:
            return False
        if value.get("secondary") or value.get("strength"):
            db.execute("INSERT INTO nuances VALUES(?,?,?)",(identity,value.get("secondary"),value.get("strength","normal")))
        db.execute("DELETE FROM moments WHERE session=? AND id NOT IN "
                   "(SELECT id FROM moments WHERE session=? ORDER BY stamp DESC,id DESC LIMIT ?)",
                   (_key(session),_key(session),LIMIT))
        db.execute("DELETE FROM moments WHERE stamp < ?", (stamp-90*86400,))
        db.execute("DELETE FROM nuances WHERE NOT EXISTS(SELECT 1 FROM moments WHERE moments.episode=nuances.episode)")
        return True


def snapshot(home, session, now=None):
    if not _key(session):
        return {"status":"draft"}
    if not enabled(home):
        return {"status":"off"}
    now = time() if now is None else now
    path = database(home)
    rows = []
    if path.exists():
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True,timeout=.18)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            modern=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='nuances'").fetchone()
            query=("second,strength FROM moments LEFT JOIN nuances USING(episode) " if modern
                   else "NULL,NULL FROM moments ")
            rows = db.execute("SELECT stamp,activity,tone,axis,willingness,actions,"+query+
                              "WHERE session=? AND stamp BETWEEN ? AND ? ORDER BY stamp,id LIMIT ?",
                              (_key(session),now-90*86400,now,LIMIT)).fetchall()
    check = composition.status_snapshot(home,session,now=now)
    result = dict(status="ready" if rows else "empty", samples=len(rows), reports=0,
                  happiness=None, emotions=None, willingness={}, history=[], activity=None,
                  checks={k:round(check[k],3) for k in ("engagement_delta","caution_delta") if k in check},
                  actions=dict.fromkeys((*ACTIONS,"journal"),0))
    delta, scores, last = 0., dict.fromkeys(AXES,0.), None
    def advance(seconds):
        nonlocal delta
        delta *= 2**(-seconds/3600)
        for key, half in zip(AXES,HALF):
            scores[key] *= 2**(-seconds/half)
    for stamp, activity, tone, axis, willingness, tags, second, strength in rows:
        if (activity not in ACTIVITIES or (tone is not None and tone not in TONES)
                or (axis is not None and axis not in AXES)
                or (second is not None and (second not in AXES or second==axis or not axis))
                or (strength is not None and strength not in STRENGTH)
                or (willingness is not None and (type(willingness) is not int or not 0<=willingness<=100))):
            raise ValueError("invalid projection")
        result["activity"] = activity
        if last is not None:
            advance(stamp-last)
        last = stamp
        names = [k for k in tags.split(",") if k in result["actions"]]
        for k in names:
            result["actions"][k] += 1
        if tone or axis or willingness is not None:
            result["reports"] += 1
        amount=STRENGTH[strength or "normal"]
        if tone:
            delta = max(-12.,min(12.,delta+amount*{"brighter":8,"heavier":-8,"steady":0}[tone]))
        if axis:
            scores[axis] = min(1.,scores[axis]+amount)
        if second:
            scores[second] = min(1.,scores[second]+amount*.75)
        if willingness is not None:
            result["willingness"][activity] = round(50+(willingness-50)*2**(-(now-stamp)/10800))
        result["history"].append(dict(time=int(stamp),activity=activity,axis=axis,secondary=second,tone=tone,actions=names,
                                      happiness=round(50+delta,1) if tone else None))
    if last is not None:
        advance(now-last)
    if any(row[2] for row in rows):
        result["happiness"] = round(50+delta,1)
    if any(row[3] for row in rows):
        result["emotions"] = {k:round(100*v) for k,v in scores.items()}
    result["history"] = result["history"][-24:]
    return result
