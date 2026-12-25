"""A dated pause stays paused. Query the settled head only, with the caller's clock."""
from math import isfinite

MAX_DAYS = 90
DAY = 86400


def valid(days):
    return type(days) is int and 1 <= days <= MAX_DAYS


def window(stamp, days, now=None):
    if not valid(days) or type(stamp) not in (int, float) or not isfinite(stamp):
        return None
    result = dict(days=days, review_after=stamp + days * DAY)
    if now is not None:
        result["due"] = now >= result["review_after"]
    return result


# Keep indefinite and legacy pauses out of the dated view. JSON booleans are not integers.
_PROJECTION = """SELECT e.id,e.stamp,t.category,
    CASE WHEN json_type(e.words,'$.days')='integer' THEN json_extract(e.words,'$.days') END AS days
    FROM topics t JOIN entries e ON t.id=e.id AND t.revision=e.revision
    WHERE t.phase='paused' AND e.op='pause'"""


def current(db, topic, now=None):
    if topic["phase"] != "paused":
        return None
    row = db.execute(_PROJECTION + " AND t.id=?", (topic["id"],)).fetchone()
    if row:
        return window(row["stamp"], row["days"], now)


def due(db, category, skip, now):
    rows = db.execute(_PROJECTION + " AND (? IS NULL OR t.category=?)", (category, category))
    for row in rows:
        if row["id"] in skip:
            continue
        info = window(row["stamp"], row["days"], now)
        if info and info["due"]:
            yield dict(id=row["id"], stamp=info["review_after"], deferral=info,
                       reason="review_due", signals={})
