"""One on-demand page of source checks. No titles, raw references, digests, bodies or writes."""
from contextlib import ExitStack, closing
import sqlite3

from . import introspection, revisits, source_integrity
from .openchoice_stance import _private_sqlite_path

PAGE = 8
NOTE_BYTES = 2 * 1024 * 1024
STUDIO_BYTES = 16 * 1024 * 1024
KINDS = ("notes", "studio", "material")
DETAIL = ("issues", "summary", "all")
STATUS = ("verified", "edition_matched", "legacy_unverified", "source_mismatch",
          "source_unavailable", "too_large")
OK = STATUS[:2]


class PageLimit(Exception):
    pass


class Snapshots:
    """Each needed store opens at most once per page, including on failure."""
    def __init__(self, root, materials, stack):
        self.root = root
        self.materials = materials
        self.stack = stack
        self.cache = {}
        self.errors = {}

    def _once(self, kind, load):
        if kind in self.errors:
            raise self.errors[kind]()
        if kind not in self.cache:
            try:
                self.cache[kind] = load()
            except PageLimit:
                self.errors[kind] = PageLimit
                raise
            except (OSError, ValueError, TypeError, LookupError, RecursionError, sqlite3.Error):
                self.errors[kind] = ValueError
                raise ValueError("source_unavailable") from None
        return self.cache[kind]

    def _notes(self):
        path = _private_sqlite_path(self.root/"notes.sqlite3")
        if not path.is_file():
            raise LookupError
        db = self.stack.enter_context(closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True, timeout=.35)))
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        return db

    def note(self, link):
        # Use the exact recorded version. Don't load comments or a different current body.
        page, version = link["page"], link["version"]
        if type(page) is not str or not page or type(version) is not int or not 0 < version < 2**63:
            raise ValueError
        db = self._once("notes", self._notes)
        head = db.execute("SELECT version FROM pages WHERE page=?", (page,)).fetchone()
        if not head:
            raise LookupError
        table = "pages" if version == head[0] else "page_history_v1"
        row = db.execute(f"""SELECT length(CAST(text AS BLOB)),
            CASE WHEN length(CAST(text AS BLOB))<=? THEN text END
            FROM {table} WHERE page=? AND version=?""", (NOTE_BYTES,page,version)).fetchone()
        if not row:
            raise LookupError
        if row[0] > NOTE_BYTES:
            raise PageLimit
        if type(row[1]) is not str:
            raise ValueError
        return dict(text=row[1], version=version)

    def studio(self):
        from . import inquiry_studio as studio
        def load():
            try:
                return studio._read(self.root/"studio", studio._private_path, max_bytes=STUDIO_BYTES)
            except studio.SnapshotLimit:
                raise PageLimit from None
        return self._once("studio", load)

    def cards(self):
        return self._once("material", lambda: {(r["id"],r["edition_sha256"]):r for r in self.materials()})


def _stamp(db, root, sid, args, kinds):
    link_head = db.execute("SELECT IFNULL(MAX(rowid),0) FROM entry_sources").fetchone()[0]
    scope = [kinds, args.get("source_kind"), args.get("id"), args.get("detail","issues"), link_head]
    return revisits.page_stamp(db, root, sid, "audit", args.get("category"), (), scope)


def _select(db, args, kinds, start):
    # The ninth row is a pagination sentinel. Do not resolve it.
    stored = {kind:kind for kind in kinds}
    stored.update({kind+source_integrity.TAG:kind for kind in kinds if kind in source_integrity.PRIVATE})
    fields = ["t.phase='active'", "s.revision<=t.revision", "s.kind IN ("+",".join("?" for _ in stored)+")"]
    params = list(stored)
    if "category" in args:
        fields.append("t.category=?")
        params.append(args["category"])
    if "id" in args:
        fields.append("t.id=?")
        params.append(args["id"])
    rows = db.execute(f"""SELECT s.id,s.revision,s.kind FROM entry_sources s
        JOIN topics t ON t.id=s.id JOIN entries e ON e.id=s.id AND e.revision=s.revision
        WHERE {" AND ".join(fields)} ORDER BY s.rowid DESC LIMIT ? OFFSET ?""",
        (*params, PAGE+1, start)).fetchall()
    return [(r["id"],r["revision"],stored[r["kind"]]) for r in rows]


def run(root, args, sid, allowed, materials):
    from . import personal_history as journal
    token = args.get("cursor")
    detail = args.get("detail","issues")
    requested = (args["source_kind"],) if "source_kind" in args else KINDS
    kinds = tuple(k for k in requested if allowed(k))
    journal.need(sid and kinds, "source_unavailable")
    result = dict(checked=0, counts={status:0 for status in STATUS}, detail=detail, items=[],
                  included_kinds=list(kinds), next_cursor=None,
                  note=("Counts cover this page of active-topic links only. One document may have multiple links. "
                        "An empty item list may have a next_cursor. Reuse filters and pass it as cursor. "
                        "No content returned. Legacy text cannot be verified. Never repair automatically."))
    selected = []
    with journal.database(root) as db:
        if not introspection.has(db,"entry_sources"):
            journal.need(not token, "stale_page")
            return result
        stamp = _stamp(db, root, sid, args, kinds)
        try:
            start = revisits.page_start(token, stamp, PAGE)
        except revisits.StalePage:
            raise journal.Invalid("stale_page") from None
        rows = _select(db, args, kinds, start)
        journal.need(not token or rows, "stale_page")
        if len(rows) > PAGE:
            result["next_cursor"] = revisits.page_cursor(stamp, start+PAGE)
        for topic, rev, kind in rows[:PAGE]:
            try:
                link = journal._link(db,topic,rev)
                if link["kind"] != kind:
                    link = None
            except journal.Invalid:
                link = None
            selected.append((topic,rev,kind,link))
    # Never hold the journal transaction while touching another store.
    with ExitStack() as stack:
        page = Snapshots(root,materials,stack)
        for topic, rev, kind, link in selected:
            journal.need(allowed(kind), "source_unavailable")
            status = "source_unavailable"
            if link is not None:
                try:
                    status = journal.resolve(root,link,allowed,materials,check_only=True,page=page)["integrity"]
                except PageLimit:
                    status = "too_large"
                except journal.Invalid as error:
                    if str(error) == "source_mismatch":
                        status = "source_mismatch"
            result["checked"] += 1
            result["counts"][status] += 1
            if detail == "all" or (detail == "issues" and status not in OK):
                result["items"].append(dict(id=topic,entry_revision=rev,kind=kind,integrity=status))
    with journal.database(root) as db:
        journal.need(introspection.has(db,"entry_sources") and
                     _stamp(db,root,sid,args,kinds) == stamp, "stale_page")
    journal.need(tuple(k for k in requested if allowed(k)) == kinds, "source_unavailable")
    return result
