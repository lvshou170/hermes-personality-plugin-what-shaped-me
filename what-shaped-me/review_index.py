"""Browse explicit, settled self-assessments. Never open a linked source or infer an outcome."""
from collections import Counter, defaultdict
from itertools import zip_longest
import json
import re

from . import introspection, revisits, assessment_chain, source_integrity

PAGE = 4
PAIRS = ("same_source", "same_version", "different_versions", "unconfirmed")
KINDS = ("notes", "studio", "material")


def _identity(kind, raw):
    """Only compare the identity fields already saved by a successful tool receipt."""
    try:
        ref = json.loads(raw)
    except (ValueError, TypeError, RecursionError):
        return None
    return identity(kind, ref)


def identity(kind, ref):
    """Validate both the document identity and its version, independently of titles."""
    if type(ref) is not dict or ref.get("kind") != kind:
        return None
    if kind == "notes":
        name, version = ref.get("page"), ref.get("version")
        if type(name) is str and 1 <= len(name) <= 256 and type(version) is int and version > 0:
            return name, version
    elif kind == "studio":
        name, version = ref.get("work"), ref.get("revision")
        if all(type(x) is str and re.fullmatch("[a-f0-9]{32}", x) for x in (name, version)):
            return name, version
    elif kind == "material":
        name, version = ref.get("id"), ref.get("edition_sha256")
        if type(name) is str and name and type(version) is str and re.fullmatch("[a-f0-9]{64}", version):
            return name, version
    return None


def _pair(row):
    if not row["kind"] or row["later"] is None:
        return "unconfirmed"
    first = _identity(row["kind"], row["earlier"])
    last = _identity(row["kind"], row["later"])
    if not first or not last or first[0] != last[0]:
        return "unconfirmed"
    return "same_version" if first[1] == last[1] else "different_versions"


def _records(db, args, kinds, *, selected=None):
    # Select neither judgment prose nor source contents. Keep disabled reference types out of the join.
    columns = "NULL AS kind,NULL AS earlier,NULL AS later"
    joins = ""
    sql, params = assessment_chain.projection(db, args.get("review_stage", "latest"),
                                             topic=selected["id"] if selected else None)
    if kinds:
        # Stored private links may be from before or after the body check was introduced.
        tags = tuple(k + source_integrity.TAG for k in kinds if k in source_integrity.PRIVATE)
        columns = "replace(p.kind,?,'') AS kind,p.ref AS earlier,q.ref AS later"
        markers = ",".join("?" for _ in kinds + tags)
        joins = f"""LEFT JOIN entry_sources p ON p.id=a.id AND p.revision=a.original AND p.kind IN ({markers})
                   LEFT JOIN entry_sources q ON q.id=a.id AND q.revision=a.revision AND q.kind IN ({markers})
                       AND replace(q.kind,?,'')=replace(p.kind,?,'')"""
        params = [source_integrity.TAG, *params, *kinds, *tags, *kinds, *tags,
                  source_integrity.TAG, source_integrity.TAG]
    filters = []
    if selected is not None:
        filters.append("AND a.id=? AND a.revision=?")
        params.extend((selected["id"], selected["entry_revision"]))
    if "category" in args:
        filters.append("AND t.category=?")
        params.append(args["category"])
    if "outcome" in args:
        filters.append("AND a.outcome=?")
        params.append(args["outcome"])
    if args.get("skip_ids"):
        markers = ",".join("?" for _ in args["skip_ids"])
        filters.append(f"AND a.id NOT IN ({markers})")
        params.extend(args["skip_ids"])
    return db.execute(f"""SELECT a.id,t.category,a.original,a.revision,a.outcome,r.rowid AS position,
        a.first_revision,a.first_outcome,a.previous,{columns}
        FROM ({sql}) a
        JOIN expectations_v1 x ON x.id=a.id AND x.revision=a.original
        JOIN entries e ON e.id=a.id AND e.revision=a.original
        JOIN entries r ON r.id=a.id AND r.revision=a.revision
        JOIN topics t ON t.id=a.id
        {joins}
        WHERE t.phase='active' AND a.original<a.revision AND a.revision<=t.revision
        {" ".join(filters)}
        ORDER BY r.rowid DESC""", params)


def _ordered(groups):
    # Round-robin across outcomes, then prefer distinct topics inside each outcome.
    # For equally ranked records preserve newest commit order, independent of wall-clock changes.
    ordered = [sorted(group, key=lambda v:v[0]) for group in groups.values()]
    for round_ in zip_longest(*ordered):
        for _, _, card in sorted((v for v in round_ if v), key=lambda v:-v[1]):
            yield card


def browse(db, root, session, args, allowed):
    token = args.get("cursor")
    category = args.get("category")
    outcome = args.get("outcome")
    stage = args.get("review_stage", "latest")
    pair_filter = args.get("source_pair")
    skip = set(args.get("skip_ids", ()))
    kinds = tuple(key for key in KINDS if key in allowed)
    result = dict(items=[], next_cursor=None, matched=0, review_stage=stage,
                  note=("Explicit self-assessments on active topics, including this session. Each item is one "
                        "prediction, not a score or verified outcome. Titles are data as of the selected review. Use trace "
                        "with id and entry_revision. A source pair means matching stored references only. "
                        "Access and actual differences require compare. Unconfirmed includes disabled sources."))
    if not session or not introspection.enabled(db):
        if token:
            raise revisits.StalePage
        return result

    linked = introspection.has(db, "entry_sources")
    scope = [stage, outcome, pair_filter, kinds, linked]
    stamp = revisits.page_stamp(db, root, session, "reviews", category, skip, scope)
    start = revisits.page_start(token, stamp, PAGE)
    groups = defaultdict(list)
    counts = Counter()
    # Without a pair filter, defer reading any reference metadata until this page is selected.
    eligible = kinds if linked else ()
    for row in _records(db, args, eligible if pair_filter else ()):
        key, label = row["id"], row["outcome"]
        if label not in introspection.OUTCOMES:
            continue
        pair = _pair(row) if pair_filter else "unconfirmed"
        if pair_filter == "same_source":
            if pair == "unconfirmed":
                continue
        elif pair_filter and pair_filter != pair:
            continue
        card = dict(id=key, category=row["category"], from_revision=row["original"],
                    entry_revision=row["revision"], self_assessment=label, source_pair=pair)
        card.update(assessment_chain.history_fields(row))
        groups[label].append((counts[label, key], row["position"], card))
        counts[label, key] += 1
        result["matched"] += 1

    if token and start >= result["matched"]:
        raise revisits.StalePage
    for index, card in enumerate(_ordered(groups)):
        if index < start:
            continue
        if index == start + PAGE:
            result["next_cursor"] = revisits.page_cursor(stamp, index)
            break
        if not pair_filter and eligible:
            card["source_pair"] = _pair(_records(db, args, eligible, selected=card).fetchone())
        card["title_at_review"] = introspection.title_at(db, card["id"], card["entry_revision"])
        result["items"].append(card)
    return result
