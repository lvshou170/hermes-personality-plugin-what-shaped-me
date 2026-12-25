"""Verified shared references between active topics, on explicit request only."""
from contextlib import ExitStack
from dataclasses import dataclass
from hmac import compare_digest

from . import introspection, review_index, revisits, source_audit, source_integrity

PAGE = 4
PAIRS = ("same_source", "same_version", "different_versions")
FIELDS = {"notes": ("page", "version"), "studio": ("work", "revision"),
          "material": ("id", "edition_sha256")}


@dataclass(frozen=True, repr=False)
class _TurnProof:
    """Only the host can supply the observation behind a current-turn reference."""
    fields: dict
    digest: bytes

    def matches(self, link, body):
        return link == self.fields and compare_digest(self.digest, source_integrity.fingerprint(body))


def _stamp(db, root, session, args, kind):
    if not introspection.has(db, "entry_sources"):
        return None
    head = db.execute("SELECT IFNULL(MAX(rowid),0) FROM entry_sources").fetchone()[0]
    scope = [args.get("id"), args.get("entry_revision"), args.get("source_ref"), kind,
             args.get("source_pair", "same_source"), head]
    return revisits.page_stamp(db, root, session, "related", args.get("category"), (), scope)


def _anchor(db, args, allowed, current):
    from . import personal_history as journal
    if "source_ref" in args:
        journal.need(current is not None, "source_unavailable")
        observed, digest = current
        kind = observed["kind"]
        journal.need(kind in FIELDS and allowed(kind) and review_index.identity(kind, observed),
                     "source_unavailable")
        link = source_integrity.public_fields(observed)
        if kind in source_integrity.PRIVATE:
            journal.need(source_integrity.valid(digest), "source_unavailable")
            link["_proof"] = _TurnProof(dict(link), digest)
        return link
    journal.need(introspection.has(db, "entry_sources"), "source_unavailable")
    topic, rev = args["id"], args["entry_revision"]
    row = db.execute("""SELECT s.kind FROM entry_sources s JOIN topics t ON t.id=s.id
        WHERE s.id=? AND s.revision=? AND t.phase='active' AND s.revision<=t.revision""",
        (topic, rev)).fetchone()
    journal.need(row and type(row[0]) is str, "source_unavailable")
    kind = row[0].removesuffix(source_integrity.TAG)
    journal.need(kind in FIELDS and allowed(kind), "source_unavailable")
    link = journal._link(db, topic, rev)
    journal.need(review_index.identity(kind, link), "source_unavailable")
    if kind in source_integrity.PRIVATE:
        journal.need("_proof" in link, "source_unverified")
    return link


def _candidates(db, args, anchor, start):
    # Filter stored references before opening any original. Never compare title strings.
    kind = anchor["kind"]
    name, version = FIELDS[kind]
    tags = (kind, kind + source_integrity.TAG) if kind in source_integrity.PRIVATE else (kind,)
    tests = ["t.phase='active'", "s.id<>?", "s.revision<=t.revision",
             "s.kind IN (" + ",".join("?" for _ in tags) + ")",
             f"CASE WHEN json_valid(s.ref) THEN json_extract(s.ref,'$.{name}') END = ?"]
    params = [args.get("id", ""), *tags, anchor[name]]
    if "category" in args:
        tests.append("t.category=?")
        params.append(args["category"])
    pair = args.get("source_pair", "same_source")
    if pair != "same_source":
        operator = "=" if pair == "same_version" else "<>"
        tests.append(f"CASE WHEN json_valid(s.ref) THEN json_extract(s.ref,'$.{version}') END {operator} ?")
        params.append(anchor[version])
    return db.execute(f"""SELECT s.id, s.revision, t.category FROM entry_sources s
        JOIN topics t ON t.id=s.id JOIN entries e ON e.id=s.id AND e.revision=s.revision
        WHERE {" AND ".join(tests)} ORDER BY s.rowid DESC LIMIT ? OFFSET ?""",
        (*params, PAGE + 1, start)).fetchall()


def _relation(anchor, link):
    kind = anchor["kind"]
    expected = review_index.identity(kind, anchor)
    actual = review_index.identity(kind, link)
    if not actual or actual[0] != expected[0]:
        return None
    return "same_version" if expected[1] == actual[1] else "different_versions"


def run(root, args, session, allowed, materials, current):
    from . import personal_history as journal
    token = args.get("cursor")
    selected = []
    with journal.database(root) as db:
        anchor = _anchor(db, args, allowed, current)
        kind = anchor["kind"]
        stamp = _stamp(db, root, session, args, kind)
        journal.need(stamp is not None or not token, "stale_page")
        try:
            start = revisits.page_start(token, stamp, PAGE)
        except revisits.StalePage:
            raise journal.Invalid("stale_page") from None
        rows = _candidates(db, args, anchor, start) if stamp is not None else []
        journal.need(not token or rows, "stale_page")
        more = len(rows) > PAGE
        for topic, rev, category in rows[:PAGE]:
            try:
                link = journal._link(db, topic, rev)
            except journal.Invalid:
                continue
            pair = _relation(anchor, link)
            if not pair or args.get("source_pair", "same_source") not in ("same_source", pair):
                continue
            if kind in source_integrity.PRIVATE and "_proof" not in link:
                continue
            selected.append((dict(id=topic, entry_revision=rev, category=category, source_pair=pair), link))

    # One snapshot for both sides, no journal lock while opening a different store.
    verified = []
    with ExitStack() as stack:
        page = source_audit.Snapshots(root, materials, stack)
        def check(link):
            return journal.resolve(root, link, allowed, materials, check_only=True,
                                   page=page)["integrity"] in source_audit.OK
        try:
            journal.need(check(anchor), "source_unverified")
        except source_audit.PageLimit:
            raise journal.Invalid("too_large") from None
        for item, link in selected:
            journal.need(allowed(kind), "source_unavailable")
            try:
                if check(link):
                    verified.append((item, link))
            except source_audit.PageLimit:
                continue
            except journal.Invalid:
                journal.need(allowed(kind), "source_unavailable")

    # Fetch the title as of each verified entry. An intervening withdrawal invalidates the page.
    with journal.database(root) as db:
        journal.need(_stamp(db, root, session, args, kind) == stamp, "stale_page")
        journal.need(_anchor(db, args, allowed, current) == anchor, "stale_page")
        for item, link in verified:
            topic, rev = item["id"], item["entry_revision"]
            journal.need(journal._link(db, topic, rev) == link, "stale_page")
            item["title_at_entry"] = introspection.title_at(db, topic, rev)
    journal.need(allowed(kind), "source_unavailable")
    return dict(kind=kind, items=[item for item, _ in verified],
                incomplete=len(verified) != min(PAGE, len(rows)),
                next_cursor=revisits.page_cursor(stamp, start + PAGE) if more else None,
                note=("Verified links on active topics only. A starting topic is excluded. Titles are historical data. "
                      "Multiple entries may refer to the same topic. Incomplete means candidates were withheld. "
                      "Follow next_cursor even for an empty page. Use trace at entry_revision for context. "
                      "Shared references do not establish agreement, influence or user preference."))
