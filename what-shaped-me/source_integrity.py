"""Bind a private source to the exact body observed, without copying that body into the journal."""
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest
import json
import secrets

PRIVATE = ("notes", "studio")
TAG = ":body-v1"
LEGACY_NOTE = ("This older link has no body check. Identifiers match, but the historical text is unverified. "
               "Do not treat it as proof of the original wording.")


def fingerprint(text):
    if type(text) is not str:
        raise ValueError("source_unavailable")
    return sha256(text.encode("utf-8")).digest()


def valid(value):
    return type(value) is bytes and len(value) == 32


def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS source_checks_v1(
        id TEXT NOT NULL, revision INTEGER NOT NULL, salt BLOB NOT NULL CHECK(length(salt)=16),
        digest BLOB NOT NULL CHECK(length(digest)=32), PRIMARY KEY(id,revision))""")


def _seal(topic, revision, link, salt, observed):
    address = json.dumps([topic, revision, link], ensure_ascii=True, sort_keys=True,
                         separators=(",", ":")).encode("ascii")
    return sha256(b"persona-source-v1\0" + salt + observed + address).digest()


def store(db, topic, revision, link, observed):
    """The tag makes a missing check distinguishable from a pre-upgrade link."""
    kind = link["kind"]
    if kind in PRIVATE:
        if not valid(observed):
            raise ValueError("source_unavailable")
        salt = secrets.token_bytes(16)
        db.execute("INSERT INTO source_checks_v1 VALUES(?,?,?,?)",
                   (topic, revision, salt, _seal(topic, revision, link, salt, observed)))
        kind += TAG
    db.execute("INSERT INTO entry_sources VALUES(?,?,?,?)",
               (topic, revision, kind, json.dumps(link, ensure_ascii=False)))


@dataclass(frozen=True, repr=False)
class Proof:
    topic: str
    revision: int
    salt: bytes
    digest: bytes

    def matches(self, link, body):
        actual = _seal(self.topic, self.revision, link, self.salt, fingerprint(body))
        return compare_digest(self.digest, actual)


def load(db, topic, revision, kind, link):
    """Return the check only to the internal reader. Do not infer a digest from a restored body."""
    plain = link.get("kind")
    if plain not in PRIVATE:
        if kind != plain or kind != "material":
            raise ValueError("source_unavailable")
        return None
    row = None
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='source_checks_v1'").fetchone():
        row = db.execute("SELECT salt,digest FROM source_checks_v1 WHERE id=? AND revision=?",
                         (topic, revision)).fetchone()
    if kind == plain and row is None:
        return None
    if (kind != plain + TAG or not row or type(row[0]) is not bytes or len(row[0]) != 16
            or not valid(row[1])):
        raise ValueError("source_unavailable")
    return Proof(topic, revision, row[0], row[1])


def public_fields(link):
    fields = {"notes": ("kind", "page", "version"), "studio": ("kind", "work", "revision"),
              "material": ("kind", "id", "edition_sha256")}
    return {key:link[key] for key in fields[link["kind"]]}
