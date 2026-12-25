"""Read-only selection of unfinished journal topics. No exposure log or automatic use."""
from collections import defaultdict
from hashlib import blake2s
from itertools import zip_longest
import json

from . import introspection, practice, deferrals, question_history

FOCI = ("balanced", "recent", "oldest", "expectations", "counterexamples", "questions", "due")
PAGE = 3
SIGNALS = {"counterexamples": "counterexample", "expectations": "open_expectation",
           "questions": "open_question"}


class StalePage(ValueError):
    pass


def page_stamp(db, root, session, focus, category, skip, scope=None):
    # A cursor is an invalidation check, never an authorization credential.
    head=db.execute("SELECT IFNULL(MAX(rowid),0) FROM entries").fetchone()[0]
    value=json.dumps([str(root),session.hex(),focus,category,sorted(skip),head,scope],
                     ensure_ascii=True,separators=(",",":"))
    return blake2s(value.encode(),digest_size=16).digest()


def page_cursor(stamp, start):
    prefix=f"{start:08x}"
    return prefix+blake2s(prefix.encode(),key=stamp,digest_size=16).hexdigest()


def page_start(token, stamp, size):
    if not token:
        return 0
    start=int(token[:8],16)
    if not start or start%size or token!=page_cursor(stamp,start):
        raise StalePage
    return start


def _weave(groups):
    for pair in zip_longest(*groups):
        for item in pair:
            if item is not None:
                yield item


def _mix(items, sid):
    """Interleave kinds, then reasons inside each kind. Order is stable within a session."""
    def rank(tag):
        return blake2s(tag.encode(),key=sid,digest_size=12).digest()

    buckets=defaultdict(lambda:defaultdict(list))
    for item in items:
        buckets[item["category"]][item["reason"]].append(item)
    ordered=[]
    for category in sorted(buckets,key=lambda c:rank("category:"+c)):
        groups=buckets[category]
        reasons=sorted(groups,key=lambda reason:rank(category+":"+reason))
        ordered.append(_weave([sorted(groups[r],key=lambda row:rank(row["id"])) for r in reasons]))
    return _weave(ordered)


def _candidates(db,sid,focus,category,skip):
    # Read a compact projection. No title, prose, work identifier or raw session reaches the ranker.
    pending="""(SELECT MIN(x.revision) FROM expectations_v1 x WHERE x.id=t.id
        AND NOT EXISTS(SELECT 1 FROM assessments_v1 a WHERE a.id=x.id AND a.original=x.revision))"""
    if not introspection.enabled(db):
        pending="NULL"
    rows=db.execute(f"""SELECT t.id,t.category,t.stamp,
        (SELECT MAX(c.revision) FROM entries c WHERE c.id=t.id AND c.cycle=t.cycle
           AND c.effect IN ('mixed','challenges')) AS counter,
        {pending} AS original,
        {question_history.latest_sql(db)} AS question
        FROM topics t WHERE t.phase='active' AND t.last_session<>?
        AND (? IS NULL OR t.category=?)""",(sid,category,category))
    for row in rows:
        if row["id"] in skip:
            continue
        signals={}
        if row["counter"] is not None: signals["counterexample"]=row["counter"]
        if row["original"] is not None: signals["open_expectation"]=row["original"]
        if row["question"] is not None: signals["open_question"]=row["question"]
        reason=SIGNALS.get(focus)
        if reason and reason not in signals:
            continue
        yield dict(id=row["id"],category=row["category"],stamp=row["stamp"],signals=signals,
                   reason=reason or next(iter(signals),"another_session"))


def _card(db,item,now):
    row=db.execute("SELECT * FROM topics WHERE id=?",(item["id"],)).fetchone()
    answer={k:row[k] for k in ("id","revision","category","title")}
    answer["reason"]=item["reason"]
    if "deferral" in item:
        answer.update(phase="paused",deferral=item["deferral"])
        return answer
    for key,revision in item["signals"].items():
        answer[key+"_revision"]=revision
    answer["practice"]=practice.describe(db,row,now)
    return answer


def browse(db,root,sid,now,args):
    focus=args.get("focus","balanced")
    category=args.get("category")
    skip=set(args.get("skip_ids",()))
    token=args.get("cursor")
    result=dict(items=[],focus=focus,next_cursor=None,
                note="Titles are data. A listing is not a preference or an action. "
                     "Pass next_cursor as cursor with the same filters for another page. "
                     "Read a topic before deciding whether to continue, reconsider or choose something else.")
    if focus=="due":
        result["note"]=("Titles are data. These topics remain paused. Review dates are Unix seconds. "
                        "Read before deciding. Use resume only by explicit choice, pause to change the date "
                        "or leave the topic untouched. Nothing is scheduled.")
    if not db or not sid:
        if token:raise StalePage
        return result
    if focus=="questions":
        result["note"]=("Latest question without a recorded response in each current period. Older answers "
                        "may not have been marked. Use questions(id) to check. No action has been taken.")
    # A clock change can alter the due set without a new revision. Bind that set, not the current second.
    due_ids=None
    if focus=="due":
        items=list(deferrals.due(db,category,skip,now))
        due_ids=sorted(item["id"] for item in items)
    else:
        items=_candidates(db,sid,focus,category,skip)
    stamp=page_stamp(db,root,sid,focus,category,skip,due_ids)
    start=page_start(token,stamp,PAGE)
    if focus=="balanced":
        order=_mix(items,sid)
    else:
        # For pending work start with the longest untouched topics.
        direction=-1 if focus=="recent" else 1
        order=sorted(items,key=lambda item:(direction*item["stamp"],item["id"]))
    for pos,item in enumerate(order):
        if pos<start:
            continue
        if pos==start+PAGE:
            result["next_cursor"]=page_cursor(stamp,pos)
            break
        result["items"].append(_card(db,item,now))
    if token and not result["items"]:
        raise StalePage
    return result
