"""Owner-scoped experiments. Only these fixed suggestions can enter context automatically."""
from dataclasses import dataclass

DAY = 86400
TRIAL_DURATION = 14 * DAY
KEPT_DURATION = 30 * DAY
TRIAL_VISITS = 3
# activity, observed action, optional access switch, cue. No saved prose is interpolated.
METHODS = {
    "check_work": ("technical_work", "check.passed", None,
                   "可以用与改动相符的检查核实结果，分清已覆盖和未核实的部分。"),
    "read_material": ("exploration", "material.read", "material",
                      "可先读一份感兴趣的本地素材，带着具体疑问再决定是否深入。"),
    "open_draft": ("creative_work", "studio.open", "studio",
                   "如果这次在续写，可以先回到原稿，看看哪一处还值得保留。"),
    "read_notes": ("exploration", "notes.read", "notes",
                   "如果你想接着上次的问题，可以主动回看相关手记，再决定是否换个方向。"),
}


@dataclass(frozen=True)
class Offer:
    topic: str
    cycle: int
    revision: int
    method: str
    phase: str

    @property
    def cue(self):
        lead = "你曾决定保留一种做法。" if self.phase=="kept" else "有一种自己的做法还在试用。"
        return lead + METHODS[self.method][3] + "由你取舍，尊重本轮范围，不扩张权限。"


def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS practice_v1(
        id TEXT, cycle INTEGER, method TEXT NOT NULL, started REAL, kept REAL,
        PRIMARY KEY(id,cycle))""")
    db.execute("""CREATE TABLE IF NOT EXISTS practice_visits_v1(
        id TEXT, cycle INTEGER, session BLOB, episode BLOB UNIQUE, stamp REAL, acted INTEGER,
        PRIMARY KEY(id,cycle,session))""")
    db.execute("CREATE INDEX IF NOT EXISTS practice_by_cycle ON entries(id,cycle,revision)")
    db.execute("CREATE INDEX IF NOT EXISTS practice_by_session ON practice_visits_v1(session,stamp,id,cycle)")
    db.execute("CREATE INDEX IF NOT EXISTS practice_entry_sessions ON entries(id,cycle,session,revision)")


def available(db):
    return bool(db and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='practice_v1'").fetchone())


def matched(method, facts):
    return (METHODS[method][1] in facts and
            not (method=="check_work" and "check.failed" in facts))


# Both the topic total and its individual history rows must use exactly the same
# predicate. Keep session keys inside SQLite. A prompt at the same instant counts.
_SIGNALS = """
    SELECT e.revision,e.session,e.effect,COALESCE(o.method_origin,'unknown') AS origin,
           (e.op IN ('start','revise') OR e.effect='supports') AS positive,
           NOT EXISTS(SELECT 1 FROM practice_visits_v1 v JOIN practice_v1 shown USING(id,cycle)
               WHERE v.session=e.session AND v.stamp<=e.stamp AND shown.method=:method) AS independent,
           EXISTS(SELECT 1 FROM json_each(e.facts) WHERE value=:action) AS tried,
           (:method='check_work' AND EXISTS(
               SELECT 1 FROM json_each(e.facts) WHERE value='check.failed')) AS failed
    FROM entries e LEFT JOIN choice_origins_v1 o USING(episode) WHERE e.id=:topic AND e.cycle=:period AND e.op IN ('start','revise','revisit')
"""
_QUALIFIES = "positive AND independent AND origin IN ('open_invitation','no_observed_direction') AND tried AND NOT failed"
_TOTALS = f"""COUNT(DISTINCT CASE WHEN {_QUALIFIES} THEN session END),
              SUM({_QUALIFIES} AND effect='supports'), SUM(effect IN ('mixed','challenges'))"""
_SUMMARY = f"""WITH signals AS ({_SIGNALS}) SELECT {_TOTALS} FROM signals"""
_AT_REVISION = f"""WITH signals AS ({_SIGNALS} AND e.revision<=:cutoff)
                   SELECT {_TOTALS},MIN(revision),COUNT(*) FROM signals"""
# Rank qualifying actions in revision order across page boundaries. Restrict the
# scan to the sessions on the requested page, but include their earlier revisions.
_PAGE = f"""WITH signals AS ({_SIGNALS}
        AND e.revision<=:high AND e.session IN (
            SELECT session FROM entries WHERE id=:topic AND cycle=:period AND revision BETWEEN :low AND :high)),
    ranked AS (
        SELECT revision,effect,origin,positive,independent,tried,failed,
               MIN(CASE WHEN {_QUALIFIES} THEN revision END) OVER (PARTITION BY session) AS first_revision
        FROM signals)
    SELECT revision,effect,origin,positive,independent,tried,failed,first_revision
    FROM ranked WHERE revision BETWEEN :low AND :high"""

_REASONS = {
    "user_directed":"用户指定或建议了行动，保留经历，不增加未见同类指引的会话数。",
    "unknown":"无法核实选择来源，不增加未见同类指引的会话数。",
    "system_suggested":"本轮有系统选材建议，不增加未见同类指引的会话数。",
    "first_in_session":"当时的会话在这个周期首次符合条件，独立会话数增加一次。",
    "same_session":"同一会话在这个周期已计过一次，不重复增加。",
    "prompted":"按现有回执，同一会话中相同做法的提示时间不晚于本次操作，无法确认是独立尝试。",
    "missing_action":"没有记录到这项做法对应的操作。",
    "check_failed":"这次检查失败，不计为独立尝试。",
    "mixed_checks":"同一轮既有通过也有失败，不能只按通过计算。",
    "counterexample":"这条观察包含反例，需要重新考虑做法。",
    "open":"这次回访没有明确表示支持，暂不增加独立会话数。",
}


def _parameters(topic,period,method):
    return dict(topic=topic,period=period,method=method,action=METHODS[method][1])


def _reason(event):
    if event["effect"] in ("mixed","challenges"):
        return "counterexample"
    if event["failed"]:
        return "mixed_checks" if event["tried"] else "check_failed"
    if not event["tried"]:
        return "missing_action"
    if not event["positive"]:
        return "open"
    if not event["independent"] or event["origin"] == "plugin_prompt":
        return "prompted"
    if event["origin"] not in ("open_invitation","no_observed_direction"):
        return event["origin"] if event["origin"] in ("user_directed","system_suggested") else "unknown"
    return "first_in_session" if event["revision"]==event["first_revision"] else "same_session"


def _explain(db,topic,active,history,operation,cutoff=None):
    """Share reasons between contiguous read pages and sparse historical milestones."""
    page={item["revision"]:item for item in history
          if item[operation] in ("start","revise","revisit")
          and (cutoff is None or item["revision"]<=cutoff)}
    periods={item["period"] for item in page.values()}
    summary=None
    if cutoff is not None:
        # A pause or withdrawal might be the only milestone for this period.
        periods.add(active)
    for period in sorted(periods):
        found=db.execute("SELECT method FROM practice_v1 WHERE id=? AND cycle=?",
                         (topic,period)).fetchone()
        if not found or found["method"] not in METHODS:
            continue
        method=found["method"]
        params=_parameters(topic,period,method)
        if cutoff is not None and period==active:
            # Never use today's trial phase, adoption date or accumulated visit count.
            sessions,supports,counter,first,total=db.execute(
                _AT_REVISION,dict(params,cutoff=cutoff)).fetchone()
            if total:
                summary=dict(method=method,period=period,from_revision=first,through_revision=cutoff,
                             observations=total,independent_sessions=sessions,supported=bool(supports),
                             counterexamples=counter or 0,
                             basis="仅统计未见同类指引的操作，按目标周期和现有提示回执重算。汇总不限于列出的关键节点。"
                                   "提示时间相同或更早时不计为独立尝试。回执迟到或时钟变化可能影响判断。")
        revisions=[r for r,item in page.items() if item["period"]==period]
        if not revisions:
            continue
        for event in db.execute(_PAGE,dict(params,low=min(revisions),high=max(revisions))):
            if event["revision"] not in page:
                continue
            reason=_reason(event)
            # Repeating a successful action can establish support, even when it
            # cannot contribute a second distinct session.
            page[event["revision"]]["practice_evidence"]=dict(
                method=method,current_period=period==active,
                reason=reason,why=_REASONS[reason],adds_session=reason=="first_in_session",
                supports=event["effect"]=="supports" and reason in ("first_in_session","same_session"))
    return summary


def decorate(db,row,history):
    """Explain only a private read page. Do not surface the origin or timing of cues."""
    if row["category"]=="method" and history and available(db):
        _explain(db,row["id"],row["cycle"],history,"op")


def at_revision(db,topic,period,end,milestones):
    """Bound topic actions by revision, and use the method recorded for that cycle."""
    if available(db):
        return _explain(db,topic,period,milestones,"operation",end)
    return None


def describe(db, row, now):
    if not available(db):
        return None
    key = row["id"], row["cycle"]
    item = db.execute("SELECT * FROM practice_v1 WHERE id=? AND cycle=?",key).fetchone()
    if not item or item["method"] not in METHODS:
        return None
    # A fixed method can be shared by several topics. A cue can affect this action or
    # a later one in the session, but cannot invalidate a strictly earlier observation.
    # When timestamps tie we cannot establish independence. A counterexample still counts.
    sid_count, supports, counter = db.execute(_SUMMARY,_parameters(*key,item["method"])).fetchone()
    visits, acted = db.execute("SELECT COUNT(*),COALESCE(SUM(acted),0) FROM practice_visits_v1 WHERE id=? AND cycle=?",key).fetchone()
    start, kept = item["started"], item["kept"]
    if row["phase"]!="active":
        phase = row["phase"]
    elif counter:
        phase = "reconsider"
    elif start is None or not db.execute("SELECT 1 FROM verified_trials_v1 WHERE id=? AND cycle=?",key).fetchone():
        phase = "waiting"
    elif kept is not None:
        phase = "kept" if kept<=now<kept+KEPT_DURATION else "expired"
    elif not start<=now<start+TRIAL_DURATION:
        phase = "expired"
    elif visits>=TRIAL_VISITS:
        phase = "review"
    else:
        phase = "trial"
    return dict(method=item["method"],phase=phase,independent_sessions=sid_count,
                supported=bool(supports),offers=visits,acted_after_offer=acted)


def may_keep(db, row, sid, now):
    info = describe(db,row,now)
    if not info or info["phase"] not in ("trial","review"):
        return False
    return bool(db.execute("""SELECT 1 FROM practice_visits_v1
        WHERE id=? AND cycle=? AND acted=1 AND session<>? AND stamp<=?""",
        (row["id"],row["cycle"],sid,now)).fetchone())


def after_entry(db, entry, cycle, stamp):
    key = entry["id"],cycle
    if "practice" in entry:
        db.execute("INSERT INTO practice_v1 VALUES(?,?,?,NULL,NULL)", (*key,entry["practice"]))
    row = db.execute("SELECT * FROM topics WHERE id=?",key[:1]).fetchone()
    info = describe(db,row,stamp)
    if not info:
        return
    if info["phase"]=="waiting" and info["independent_sessions"]>=2 and info["supported"]:
        db.execute("INSERT OR IGNORE INTO verified_trials_v1 VALUES(?,?)",key)
        db.execute("UPDATE practice_v1 SET started=?,kept=NULL WHERE id=? AND cycle=?",(stamp,*key))
    if entry.get("keep"):
        db.execute("UPDATE practice_v1 SET kept=? WHERE id=? AND cycle=?",(stamp,*key))


def _eligible(db, sid, now, codes):
    # Mirror describe()'s two eligible phases before ranking. Never load titles, notes,
    # private text or supporting facts to make an automatic suggestion.
    placeholders=",".join("?" for _ in codes)
    return db.execute(f"""SELECT t.id,t.cycle,t.revision,p.method,p.kept
        FROM topics t JOIN practice_v1 p USING(id,cycle) JOIN verified_trials_v1 USING(id,cycle)
        WHERE t.phase='active' AND t.last_session<>? AND p.started IS NOT NULL
        AND p.method IN ({placeholders})
        AND ((p.kept IS NOT NULL AND p.kept<=? AND ?<p.kept+?)
             OR (p.kept IS NULL AND p.started<=? AND ?<p.started+?
                 AND NOT EXISTS (SELECT 1 FROM practice_visits_v1 v
                     WHERE v.id=t.id AND v.cycle=t.cycle LIMIT 1 OFFSET ?)))
        AND NOT EXISTS (SELECT 1 FROM entries e WHERE e.id=t.id AND e.cycle=t.cycle
            AND (e.session=? OR (e.op IN ('start','revise','revisit') AND e.effect IN ('mixed','challenges'))))
        AND p.method NOT IN (SELECT shown.method FROM practice_visits_v1 v
            JOIN practice_v1 shown USING(id,cycle) WHERE v.session=?)
        ORDER BY t.stamp DESC,t.id LIMIT 1""",
        (sid,*codes,now,now,KEPT_DURATION,now,now,TRIAL_DURATION,TRIAL_VISITS-1,sid,sid)).fetchone()


def offer(db, sid, activity, now, allowed, *, unsettled=()):
    if not available(db):
        return None
    codes=[code for code,(kind,_,gate,_) in METHODS.items()
           if kind==activity and code not in unsettled and (not gate or allowed(gate))]
    while codes:
        row=_eligible(db,sid,now,codes)
        if row is None:
            return None
        code=row["method"]
        gate=METHODS[code][2]
        if gate and not allowed(gate):
            # A permission can close during the query. Reconsider only the other
            # originally allowed methods. Never add a permission to this turn.
            codes.remove(code)
            continue
        phase="kept" if row["kept"] is not None else "trial"
        return Offer(row["id"],row["cycle"],row["revision"],code,phase)
    return None


def receipt(db, offer, sid, episode, stamp, facts):
    # Never charge a withdrawn, stale or interrupted offer to a later revision.
    row = db.execute("SELECT * FROM topics WHERE id=? AND cycle=? AND revision=?",
                     (offer.topic,offer.cycle,offer.revision)).fetchone()
    if row and (info:=describe(db,row,stamp)) and info["phase"]==offer.phase and info["method"]==offer.method:
        # Recheck inside the write transaction in case two topics were selected before
        # either of their receipts arrived. Preserve the original per-topic usage count.
        db.execute("""INSERT OR IGNORE INTO practice_visits_v1
                   SELECT ?,?,?,?,?,? WHERE NOT EXISTS (
                       SELECT 1 FROM practice_visits_v1 v JOIN practice_v1 shown USING(id,cycle)
                       WHERE v.session=? AND shown.method=?)""",
                   (offer.topic,offer.cycle,sid,episode,stamp,int(matched(offer.method,facts)),sid,offer.method))
