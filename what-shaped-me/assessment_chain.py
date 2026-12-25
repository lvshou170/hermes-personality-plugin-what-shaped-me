"""Append-only follow-ups to a settled self-assessment. No rewriting of the first verdict."""

STAGES = ("latest", "first", "updated")


def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS assessment_updates_v1(
        id TEXT NOT NULL, revision INTEGER NOT NULL, original INTEGER NOT NULL,
        previous INTEGER NOT NULL, outcome TEXT NOT NULL
        CHECK(outcome IN ('met','partial','missed','unknown')),
        CHECK(original<previous AND previous<revision),
        PRIMARY KEY(id,revision), UNIQUE(id,previous))""")
    db.execute("""CREATE INDEX IF NOT EXISTS assessment_update_head
        ON assessment_updates_v1(id,original,revision DESC)""")


def available(db):
    return bool(db and db.execute("""SELECT 1 FROM sqlite_master
        WHERE type='table' AND name='assessment_updates_v1'""").fetchone())


def projection(db, stage="latest", *, topic=None, end=None):
    """One row per original prediction, including only the verdict visible at the cutoff."""
    params = []
    fields = "f.revision,f.outcome,NULL AS previous"
    join = ""
    updated = stage != "first" and available(db)
    if updated:
        fields = """COALESCE(u.revision,f.revision) AS revision,
                    COALESCE(u.outcome,f.outcome) AS outcome,u.previous"""
        bound = ""
        if end is not None:
            bound = "AND v.revision<=?"
            params.append(end)
        join = f"""LEFT JOIN assessment_updates_v1 u ON u.id=f.id AND u.revision=(
            SELECT v.revision FROM assessment_updates_v1 v
            WHERE v.id=f.id AND v.original=f.original AND v.revision>f.revision {bound}
            ORDER BY v.revision DESC LIMIT 1)"""
    where = []
    if stage == "updated":
        where.append("u.revision IS NOT NULL" if updated else "0")
    if topic is not None:
        where.append("f.id=?")
        params.append(topic)
    if end is not None:
        where.append("f.revision<=?")
        params.append(end)
    filters = "WHERE " + " AND ".join(where) if where else ""
    return (f"""SELECT f.id, f.original, f.revision AS first_revision, f.outcome AS first_outcome,
                {fields} FROM assessments_v1 f {join} {filters}""", params)


def can_extend(db, item):
    """Used at both proposal and settlement, under the topic revision check."""
    sql, values = projection(db, topic=item["id"])
    row = db.execute(f"""SELECT a.revision FROM ({sql}) a
        JOIN expectations_v1 x ON x.id=a.id AND x.revision=a.original
        JOIN entries e ON e.id=a.id AND e.revision=a.revision
        WHERE a.original=?""", (*values, item["review_of"])).fetchone()
    return bool(row and row["revision"] == item["previous_assessment"])


def exact(db, topic, revision):
    """A past receipt cannot acquire a verdict from a later follow-up."""
    sql, values = projection(db, topic=topic, end=revision)
    return db.execute(f"SELECT * FROM ({sql}) a WHERE a.revision=?", (*values, revision)).fetchone()


def history_fields(row):
    if row["previous"] is None:
        return {}
    return dict(first_assessment=row["first_revision"], first_outcome=row["first_outcome"],
                previous_assessment=row["previous"])


def append(db, item, revision):
    db.execute("""INSERT INTO assessment_updates_v1(id,revision,original,previous,outcome)
                  VALUES(?,?,?,?,?)""", (item["id"], revision, item["review_of"],
                                         item["previous_assessment"], item["outcome"]))
