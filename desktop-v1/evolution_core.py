"""Bounded, deterministic persona evolution. No active Hermes dependencies.

Only trusted host code may call observe/record_use/revoke_evidence. Source enums
are not authentication: the native adapter must establish provenance and retain
all current-turn guidance even when a model changes the option ordering.

The injected clock returns finite Unix seconds. Each call owns its SQLite
connection; BEGIN IMMEDIATE serializes mutating admission, version and budget
checks. Read paths use mode=ro and never repair projections. Only an explicit
mutation can rebuild missing projection rows from the latest append-only log.
"""
from pathlib import Path
from contextlib import contextmanager
import json
import hashlib
import math
import re
import sqlite3
import time
import uuid

__all__ = ("DEFAULT_POLICY", "DIMENSIONS", "EvolutionError", "EvolutionEngine")

DEFAULT_POLICY = {
    "schema": "hermes-evolution-policy/v1", "enabled": False,
    "trial_uses": 5, "trial_ttl_days": 14, "support_min": 3,
    "support_sessions_min": 2, "trial_slots": 3, "adopted_slots": 8,
    "proposals_per_day": 3, "proposals_per_episode": 1,
    "context_items": 2, "context_chars": 1000,
}
DIMENSIONS = {
    "workflow_order": {"domain": "preference", "values": ("probe_first", "outline_first"), "scopes": ("work",)},
    "exploration_depth": {"domain": "preference", "values": ("focused", "comparative"), "scopes": ("work", "explore")},
    "explanation_style": {"domain": "preference", "values": ("concise", "reasoned"), "scopes": ("chat", "work")},
    "interest_focus": {"domain": "interest", "values": ("systems", "language", "science", "art"), "scopes": ("chat", "explore")},
    "self_model": {"domain": "self_model", "values": ("test_then_commit", "compare_then_choose", "explain_then_check"), "scopes": ("work", "explore")},
}


class EvolutionError(ValueError):
    """Rejected or unavailable optional evolution operation."""


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _decode(text):
    try:
        if type(text) is not str or len(text) > 1_000_000:
            raise EvolutionError("malformed_state")
        return json.loads(text)
    except (ValueError, RecursionError) as exc:
        raise EvolutionError("malformed_state") from exc


def _id(value):
    if type(value) is not str or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}", value) is None:
        raise EvolutionError("invalid_id")
    return value


def _host_id(value):
    if type(value) is not str or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}", value) is None:
        raise EvolutionError("invalid_id")
    return value


def _semantics(dimension, value, scope):
    if type(dimension) is not str or dimension not in DIMENSIONS:
        raise EvolutionError("invalid_dimension")
    spec = DIMENSIONS[dimension]
    if type(value) is not str or value not in spec["values"]:
        raise EvolutionError("invalid_value")
    if type(scope) is not str or scope not in spec["scopes"]:
        raise EvolutionError("invalid_scope")


def _event(event):
    fields = {"id", "episode_id", "session_id", "turn_id", "source", "dimension",
              "value", "scope", "polarity", "guided_by"}
    if type(event) is not dict or set(event) not in (fields, fields | {"guidance_versions"}):
        raise EvolutionError("invalid_event_fields")
    for field in ("id", "episode_id"):
        _id(event[field])
    for field in ("session_id", "turn_id"):
        _host_id(event[field])
    _semantics(event["dimension"], event["value"], event["scope"])
    if event["source"] not in ("native_choice", "direct_feedback", "tool_execution", "agent_hypothesis"):
        raise EvolutionError("invalid_source")
    if event["polarity"] not in ("support", "counter", "neutral"):
        raise EvolutionError("invalid_polarity")
    guided = event["guided_by"]
    if type(guided) is not list or len(guided) > 3:
        raise EvolutionError("invalid_guidance")
    for item_id in guided:
        _id(item_id)
    if len(set(guided)) != len(guided):
        raise EvolutionError("invalid_guidance")
    if "guidance_versions" in event:
        refs = event["guidance_versions"]
        if type(refs) is not list or len(refs) > 3:
            raise EvolutionError("invalid_guidance_versions")
        pairs = set()
        for ref in refs:
            if type(ref) is not dict or set(ref) != {"id", "version"}:
                raise EvolutionError("invalid_guidance_versions")
            _id(ref["id"])
            if type(ref["version"]) is not int or not 1 <= ref["version"] <= 2**63 - 1:
                raise EvolutionError("invalid_guidance_versions")
            pairs.add((ref["id"], ref["version"]))
        if len(pairs) != len(refs) or {item_id for item_id, _ in pairs} != set(guided):
            raise EvolutionError("invalid_guidance_versions")
    return json.loads(_json(event))


def _policy(value):
    if value is None:
        return dict(DEFAULT_POLICY), "disabled"
    if type(value) is not dict or set(value) != set(DEFAULT_POLICY):
        return dict(DEFAULT_POLICY), "invalid_policy"
    if value["schema"] != DEFAULT_POLICY["schema"] or type(value["enabled"]) is not bool:
        return dict(DEFAULT_POLICY), "invalid_policy"
    bounds = {"trial_uses": (1, 5), "support_min": (3, 1000),
              "support_sessions_min": (2, 1000), "trial_slots": (0, 3),
              "adopted_slots": (0, 8), "proposals_per_day": (1, 3),
              "proposals_per_episode": (1, 1), "context_items": (0, 2),
              "context_chars": (0, 1000)}
    for key, (low, high) in bounds.items():
        if type(value[key]) is not int or not low <= value[key] <= high:
            return dict(DEFAULT_POLICY), "invalid_policy"
    ttl = value["trial_ttl_days"]
    if type(ttl) not in (int, float) or not 0 < ttl <= 14 or not math.isfinite(ttl):
        return dict(DEFAULT_POLICY), "invalid_policy"
    if value["support_sessions_min"] > value["support_min"]:
        return dict(DEFAULT_POLICY), "invalid_policy"
    return dict(value), "enabled" if value["enabled"] else "disabled"


def _proposal(value):
    fields = {"operation", "dimension", "value", "scope", "evidence_ids"}
    if type(value) is not dict or value.get("operation") not in ("ADD", "REVISE", "RETRACT"):
        raise EvolutionError("invalid_proposal_fields")
    if value["operation"] != "ADD":
        fields |= {"target_id", "base_version"}
    if set(value) != fields:
        raise EvolutionError("invalid_proposal_fields")
    if value["operation"] != "ADD":
        _id(value["target_id"])
        if type(value["base_version"]) is not int or value["base_version"] < 1:
            raise EvolutionError("invalid_version")
    _semantics(value["dimension"], value["value"], value["scope"])
    ids = value["evidence_ids"]
    if type(ids) is not list or len(ids) > 32:
        raise EvolutionError("invalid_evidence_ids")
    for event_id in ids:
        _id(event_id)
    if len(set(ids)) != len(ids):
        raise EvolutionError("invalid_evidence_ids")
    return json.loads(_json(value))


def _matches(event, item):
    return all(event[key] == item[key] for key in ("dimension", "value", "scope"))


def _support(event):
    return (event["source"] in ("native_choice", "direct_feedback")
            and event["polarity"] == "support" and not event["guided_by"])


def _counter(event):
    return event["source"] in ("native_choice", "direct_feedback") and event["polarity"] == "counter"


def _receipt(item, *, usage=False):
    fields = ("id", "version", "status", "reason", "use_count" if usage else "evidence_ids")
    return {field: item[field] for field in fields}


def _item(item):
    fields = {"id", "version", "domain", "dimension", "value", "scope", "evidence_ids",
              "status", "reason", "created_at", "expires_at", "use_count", "support_count", "support_sessions", "evidence_floor"}
    if type(item) is not dict or set(item) != fields:
        raise EvolutionError("malformed_state")
    _id(item["id"])
    _semantics(item["dimension"], item["value"], item["scope"])
    if item["domain"] != DIMENSIONS[item["dimension"]]["domain"]:
        raise EvolutionError("malformed_state")
    for key in ("version", "use_count", "support_count", "support_sessions", "evidence_floor"):
        if type(item[key]) is not int or not (1 if key == "version" else 0) <= item[key] <= 2**63 - 1:
            raise EvolutionError("malformed_state")
    if type(item["evidence_ids"]) is not list:
        raise EvolutionError("malformed_state")
    for event_id in item["evidence_ids"]:
        _id(event_id)
    if len(set(item["evidence_ids"])) != len(item["evidence_ids"]):
        raise EvolutionError("malformed_state")
    for key in ("created_at", "expires_at"):
        if key == "expires_at" and item[key] is None:
            continue
        try:
            valid = type(item[key]) in (int, float) and item[key] >= 0 and math.isfinite(item[key])
        except OverflowError:
            valid = False
        if not valid:
            raise EvolutionError("malformed_state")
    if item["status"] not in ("candidate", "trial", "adopted", "held", "suspended", "retired", "expired", "exhausted"):
        raise EvolutionError("malformed_state")
    if item["status"] == "trial" and item["expires_at"] is None:
        raise EvolutionError("malformed_state")
    if item["reason"] not in ("eligible_support", "no_independent_support", "verified_counter", "evidence_revoked", "retracted", "trial_expired", "trial_use_limit", "trial_capacity", "adopted_capacity", "cross_session_support_and_real_use", "late_episode_budget"):
        raise EvolutionError("malformed_state")
    return item


class EvolutionEngine:
    """Local optional persona state, disabled unless a complete policy enables it."""

    def __init__(self, home, *, policy=None, clock=None):
        try:
            self.home = Path(home)
        except (TypeError, ValueError) as exc:
            raise EvolutionError("unsafe_home") from exc
        if str(home).startswith(("\\\\", "//")) or not self.home.is_absolute() or ".." in self.home.parts:
            raise EvolutionError("unsafe_home")
        self._clock = clock or time.time
        self.policy, self._reason = _policy(policy)
        self.enabled = self.policy["enabled"]
        self.db_path = self.home / "evolution.sqlite3"
        self._check_path()

    def _now(self):
        value = self._clock()
        if type(value) not in (int, float) or not 0 <= value <= 253402300799 or not math.isfinite(value):
            raise EvolutionError("invalid_clock")
        return float(value)

    def _check_path(self):
        for path in (*self.home.parents, self.home, self.db_path,
                     Path(str(self.db_path) + "-journal"), Path(str(self.db_path) + "-wal"), Path(str(self.db_path) + "-shm")):
            if path.is_symlink() or path.is_junction():
                raise EvolutionError("unsafe_home")
        if self.home.exists() and not self.home.is_dir():
            raise EvolutionError("unsafe_home")
        if self.db_path.exists() and not self.db_path.is_file():
            raise EvolutionError("unsafe_home")

    @contextmanager
    def _db(self, *, write=False):
        self._check_path()
        if write and not self.enabled:
            raise EvolutionError(self._reason)
        self._now()
        if not write and not self.db_path.exists():
            yield None
            return
        connection = None
        try:
            if write:
                self.home.mkdir(parents=True, exist_ok=True)
                connection = sqlite3.connect(self.db_path, timeout=10, isolation_level=None)
                connection.execute("BEGIN IMMEDIATE")
                connection.execute("CREATE TABLE IF NOT EXISTS observations (event_id TEXT PRIMARY KEY, payload TEXT NOT NULL, ts REAL NOT NULL)")
                connection.execute("CREATE TABLE IF NOT EXISTS items (item_id TEXT PRIMARY KEY, version INTEGER NOT NULL, payload TEXT NOT NULL)")
                connection.execute("CREATE TABLE IF NOT EXISTS versions (item_id TEXT NOT NULL, version INTEGER NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(item_id,version))")
                connection.execute("CREATE TABLE IF NOT EXISTS state_log (seq INTEGER PRIMARY KEY, item_id TEXT NOT NULL, version INTEGER NOT NULL, payload TEXT NOT NULL, ts REAL NOT NULL)")
                connection.execute("CREATE TABLE IF NOT EXISTS uses (item_id TEXT NOT NULL, version INTEGER NOT NULL, episode_key TEXT NOT NULL, session_id TEXT NOT NULL, turn_id TEXT NOT NULL, ts REAL NOT NULL, PRIMARY KEY(item_id,version,episode_key))")
                connection.execute("CREATE TABLE IF NOT EXISTS revocations (event_id TEXT PRIMARY KEY, session_id TEXT NOT NULL, turn_id TEXT NOT NULL, ts REAL NOT NULL)")
                connection.execute("CREATE TABLE IF NOT EXISTS requests (request_key TEXT PRIMARY KEY, proposal TEXT NOT NULL, result TEXT NOT NULL, episode_key TEXT NOT NULL, utc_day INTEGER NOT NULL, spent INTEGER NOT NULL, ts REAL NOT NULL, session_id TEXT NOT NULL, turn_id TEXT NOT NULL)")
                guidance_schema = "CREATE TABLE IF NOT EXISTS observation_guidance (event_id TEXT NOT NULL, item_id TEXT NOT NULL, version INTEGER NOT NULL, PRIMARY KEY(event_id,item_id,version))"
                connection.execute(guidance_schema)
                if [row[1] for row in connection.execute("PRAGMA table_info(observation_guidance)") if row[5]] == ["event_id", "item_id"]:
                    # Keep the original immutable table as an archive; only the
                    # new key can represent two versions of one guiding ID.
                    connection.execute("ALTER TABLE observation_guidance RENAME TO observation_guidance_v1")
                    connection.execute(guidance_schema)
                    connection.execute("INSERT INTO observation_guidance SELECT * FROM observation_guidance_v1")
                    for operation in ("UPDATE", "DELETE"):
                        connection.execute(f"CREATE TRIGGER immutable_observation_guidance_v2_{operation} BEFORE {operation} ON observation_guidance BEGIN SELECT RAISE(ABORT,'append_only'); END")
                for table in ("observations", "versions", "state_log", "requests", "uses", "revocations", "observation_guidance"):
                    for operation in ("UPDATE", "DELETE"):
                        connection.execute(f"CREATE TRIGGER IF NOT EXISTS immutable_{table}_{operation} BEFORE {operation} ON {table} BEGIN SELECT RAISE(ABORT,'append_only'); END")
            else:
                connection = sqlite3.connect(self.db_path.resolve().as_uri() + "?mode=ro", uri=True, timeout=10, isolation_level=None)
            connection.row_factory = sqlite3.Row
            if not write:
                connection.execute("BEGIN")
            self._check_projection(connection, repair=write)
            self._items(connection)
            self._events(connection)
            yield connection
            if write:
                connection.commit()
        except sqlite3.Error as exc:
            if connection is not None and write:
                connection.rollback()
            raise EvolutionError("storage_unavailable") from exc
        except BaseException:
            if connection is not None and write:
                connection.rollback()
            raise
        finally:
            if connection is not None:
                connection.close()

    def observe(self, event):
        """HOST ONLY: admit a finite event; immutable identity collisions reject."""
        event = _event(event)
        with self._db(write=True) as db:
            prior = db.execute("SELECT payload FROM observations WHERE event_id=?", (event["id"],)).fetchone()
            if prior is not None:
                if prior["payload"] != _json(event):
                    raise EvolutionError("event_id_collision")
            else:
                refs = self._guidance_refs(db, event)
                if refs and set(refs).intersection(self._invalidated(db)[1]):
                    raise EvolutionError("invalidated_guidance")
                for entry in self._events(db, include_revoked=True):
                    if entry["episode_id"] == event["episode_id"] and entry["session_id"] != event["session_id"]:
                        raise EvolutionError("episode_provenance_conflict")
                    if (entry["session_id"], entry["turn_id"]) == (event["session_id"], event["turn_id"]) and entry["episode_id"] != event["episode_id"]:
                        raise EvolutionError("turn_provenance_conflict")
                db.execute("INSERT INTO observations VALUES (?,?,?)", (event["id"], _json(event), self._now()))
                for item_id, version in refs:
                    db.execute("INSERT INTO observation_guidance VALUES (?,?,?)", (event["id"], item_id, version))
                excess = self._reconcile_proposal_budget(db)
                for item in self._items(db):
                    before = _json(item)
                    uses = len(self._use_episodes(db, item["id"], item["version"]))
                    if uses != item["use_count"]:
                        item["use_count"] = uses
                        if (item["status"] == "exhausted" and item["reason"] == "trial_use_limit"
                                and uses < self.policy["trial_uses"]):
                            if any(_matches(entry, item) and _counter(entry) for entry in self._events(db)):
                                item.update(status="suspended", reason="verified_counter")
                            elif (item["id"], item["version"]) in excess:
                                item.update(status="held", reason="late_episode_budget")
                            else:
                                item.update(status="trial", reason="eligible_support")
                                self._effective(item)
                                if (item["status"] == "trial" and sum(other["status"] == "trial" and other["id"] != item["id"]
                                                                       for other in self._items(db)) >= self.policy["trial_slots"]):
                                    item.update(status="held", reason="trial_capacity")
                    matching_active = item["status"] in ("candidate", "trial", "adopted", "held") and _matches(event, item)
                    if matching_active and event["id"] not in item["evidence_ids"]:
                        item["evidence_ids"].append(event["id"])
                    supports = [entry for entry in self._events(db) if entry["id"] in item["evidence_ids"] and _support(entry)]
                    item["support_count"] = len({entry["episode_id"] for entry in supports})
                    item["support_sessions"] = len({entry["session_id"] for entry in supports})
                    if matching_active:
                        if _counter(event):
                            item.update(status="suspended", reason="verified_counter")
                        else:
                            self._progress(db, item)
                    if _json(item) != before:
                        self._save(db, item)
        return {"id": event["id"], "status": "recorded"}

    def _guidance_refs(self, db, event):
        if "guidance_versions" in event:
            refs = [(ref["id"], ref["version"]) for ref in event["guidance_versions"]]
        else:
            refs = []
            for item_id in event["guided_by"]:
                history = db.execute("SELECT version FROM versions WHERE item_id=?", (item_id,)).fetchall()
                if not history:
                    raise EvolutionError("unknown_guidance")
                if len(history) != 1:
                    raise EvolutionError("ambiguous_guidance")
                refs.append((item_id, history[0]["version"]))
        for item_id, version in refs:
            row = db.execute("SELECT payload FROM versions WHERE item_id=? AND version=?", (item_id, version)).fetchone()
            if row is None:
                raise EvolutionError("unknown_guidance_version")
            item = _item(_decode(row["payload"]))
            if (item["id"], item["version"]) != (item_id, version):
                raise EvolutionError("malformed_state")
        return refs

    def _progress(self, db, item):
        if item["status"] == "trial" and self._now() >= item["expires_at"]:
            item.update(status="expired", reason="trial_expired")
        if item["status"] == "candidate" and item["support_count"]:
            if sum(other["status"] == "trial" and other["id"] != item["id"] for other in self._items(db)) >= self.policy["trial_slots"]:
                item.update(status="held", reason="trial_capacity")
            else:
                item.update(status="trial", reason="eligible_support",
                            expires_at=self._now() + self.policy["trial_ttl_days"] * 86400)
        if (item["status"] == "trial" and item["use_count"] > 0
                and item["support_count"] >= self.policy["support_min"]
                and item["support_sessions"] >= self.policy["support_sessions_min"]):
            if sum(other["status"] == "adopted" and other["id"] != item["id"] for other in self._items(db)) >= self.policy["adopted_slots"]:
                item.update(status="held", reason="adopted_capacity")
            else:
                item.update(status="adopted", reason="cross_session_support_and_real_use")
        self._effective(item)

    def _effective(self, item):
        if item["status"] == "trial":
            if self._now() >= item["expires_at"]:
                item.update(status="expired", reason="trial_expired")
            elif item["use_count"] >= self.policy["trial_uses"]:
                item.update(status="exhausted", reason="trial_use_limit")
        return item

    def _save(self, db, item, *, new_version=False):
        payload = _json(item)
        if new_version:
            db.execute("INSERT INTO versions VALUES (?,?,?)", (item["id"], item["version"], payload))
        db.execute("INSERT INTO state_log(item_id,version,payload,ts) VALUES (?,?,?,?)",
                   (item["id"], item["version"], payload, self._now()))
        db.execute("INSERT INTO items VALUES (?,?,?) ON CONFLICT(item_id) DO UPDATE SET version=excluded.version,payload=excluded.payload",
                   (item["id"], item["version"], payload))

    def _check_projection(self, db, *, repair):
        expected = {}
        for row in db.execute("SELECT item_id,version,payload FROM state_log WHERE seq IN (SELECT MAX(seq) FROM state_log GROUP BY item_id)"):
            item = _item(_decode(row["payload"]))
            highest = db.execute("SELECT MAX(version) FROM versions WHERE item_id=?", (row["item_id"],)).fetchone()[0]
            if item["id"] != row["item_id"] or item["version"] != row["version"] or item["version"] != highest:
                raise EvolutionError("malformed_state")
            expected[row["item_id"]] = (row["version"], row["payload"])
        actual = {row["item_id"]: (row["version"], row["payload"]) for row in db.execute("SELECT * FROM items")}
        if any(key not in expected or value != expected[key] for key, value in actual.items()):
            raise EvolutionError("malformed_state")
        for key in sorted(expected.keys() - actual.keys()):
            if not repair:
                raise EvolutionError("projection_incomplete")
            version, payload = expected[key]
            db.execute("INSERT INTO items VALUES (?,?,?)", (key, version, payload))

    def _items(self, db):
        if db is None:
            return []
        items = []
        for row in db.execute("SELECT item_id,version,payload FROM items ORDER BY item_id"):
            item = _item(_decode(row["payload"]))
            if item["id"] != row["item_id"] or item["version"] != row["version"]:
                raise EvolutionError("malformed_state")
            items.append(self._effective(item))
        return items

    def _snapshot(self):
        try:
            with self._db() as db:
                return {"items": self._items(db), "events": self._events(db), "error": None,
                        "counts": {"events": db.execute("SELECT COUNT(*) FROM observations").fetchone()[0] if db else 0,
                                   "revocations": db.execute("SELECT COUNT(*) FROM revocations").fetchone()[0] if db else 0}}
        except EvolutionError as exc:
            return {"items": [], "events": [], "counts": {}, "error": str(exc)}

    def propose(self, proposal, *, session_id, turn_id, renewed_by_owner=False):
        """ADD/REVISE/RETRACT with atomic UTC-day/episode admission and replay.

        Revisions keep dimension/scope authoritative, increment the semantic
        version and reset usage/support. Cited revision evidence must be newer
        than the preceding version's observation watermark. Status changes alone
        do not increment that semantic version; they append state-log records.
        """
        proposal = _proposal(proposal)
        _host_id(session_id)
        _host_id(turn_id)
        with self._db(write=True) as db:
            key = hashlib.sha256(_json([session_id, turn_id, proposal]).encode("ascii")).hexdigest()
            replay = db.execute("SELECT result FROM requests WHERE request_key=?", (key,)).fetchone()
            if replay is not None:
                return json.loads(replay["result"])
            episode = self._episode(db, session_id, turn_id)
            day = int(self._now() // 86400)
            prior = None
            if proposal["operation"] != "ADD":
                row = db.execute("SELECT payload FROM items WHERE item_id=?", (proposal["target_id"],)).fetchone()
                if row is None:
                    raise EvolutionError("unknown_item")
                prior = json.loads(row["payload"])
                if prior["version"] != proposal["base_version"]:
                    raise EvolutionError("version_conflict")
                if prior["dimension"] != proposal["dimension"] or prior["scope"] != proposal["scope"]:
                    raise EvolutionError("target_semantics_mismatch")
                if prior["status"] == "retired":
                    raise EvolutionError("retired_item")
                if proposal["operation"] == "RETRACT":
                    if prior["value"] != proposal["value"]:
                        raise EvolutionError("target_semantics_mismatch")
            evidence = []
            invalid_events, _ = self._invalidated(db)
            for event_id in proposal["evidence_ids"]:
                if event_id in invalid_events:
                    raise EvolutionError("revoked_evidence")
                row = db.execute("SELECT rowid,payload FROM observations WHERE event_id=?", (event_id,)).fetchone()
                if row is None:
                    raise EvolutionError("unknown_evidence")
                if proposal["operation"] == "REVISE" and prior is not None and row["rowid"] <= prior["evidence_floor"]:
                    raise EvolutionError("stale_revision_evidence")
                event = _event(json.loads(row["payload"]))
                if not _matches(event, proposal):
                    raise EvolutionError("evidence_mismatch")
                evidence.append(event)
            if proposal["operation"] == "ADD" and any(
                    item["dimension"] == proposal["dimension"] and item["scope"] == proposal["scope"]
                    for item in self._items(db)):
                raise EvolutionError("semantic_slot_exists")
            reason = None
            if sum(self._episode(db, row["session_id"], row["turn_id"]) == episode for row in db.execute("SELECT session_id,turn_id FROM requests WHERE spent=1")) >= self.policy["proposals_per_episode"]:
                reason = "episode_budget"
            elif db.execute("SELECT COUNT(*) FROM requests WHERE utc_day=? AND spent=1", (day,)).fetchone()[0] >= self.policy["proposals_per_day"]:
                reason = "utc_day_budget"
            if reason:
                result = {"id": None, "version": None, "status": "held", "reason": reason, "evidence_ids": proposal["evidence_ids"]}
                self._remember(db, key, proposal, result, episode, day, session_id, turn_id, spent=0)
                return result
            if proposal["operation"] == "RETRACT" and prior is not None:
                prior.update(version=prior["version"] + 1, status="retired", reason="retracted")
                self._save(db, prior, new_version=True)
                result = _receipt(prior)
                self._remember(db, key, proposal, result, episode, day, session_id, turn_id, spent=1)
                return result
            supports = [event for event in evidence if _support(event)]
            now = self._now()
            item = {"id": prior["id"] if prior else "item-" + uuid.uuid4().hex,
                    "version": prior["version"] + 1 if prior else 1,
                    "domain": DIMENSIONS[proposal["dimension"]]["domain"],
                    "dimension": proposal["dimension"], "value": proposal["value"],
                    "scope": proposal["scope"], "evidence_ids": proposal["evidence_ids"],
                    "status": "candidate", "reason": "no_independent_support",
                    "created_at": now, "expires_at": None,
                    "evidence_floor": db.execute("SELECT COALESCE(MAX(rowid),0) FROM observations").fetchone()[0],
                    "use_count": 0, "support_count": len({event["episode_id"] for event in supports}),
                    "support_sessions": len({event["session_id"] for event in supports})}
            # An explicit human change of mind may open a fresh period. This
            # parameter is never bound from the model's proposal arguments.
            history = self._events(db)
            if renewed_by_owner:
                if (len(evidence)!=1 or not _support(evidence[0])
                        or evidence[0]["source"]!="direct_feedback"
                        or evidence[0]["session_id"]!=session_id or evidence[0]["turn_id"]!=turn_id
                        or proposal["operation"] not in ("REVISE","ADD")):
                    raise EvolutionError("invalid_owner_renewal")
                witness=evidence[0]["id"]
                subsequent={r[0] for r in db.execute("""SELECT event_id FROM observations
                    WHERE rowid>(SELECT rowid FROM observations WHERE event_id=?)""",(witness,))}
                if any(e["id"] in subsequent and e["source"]=="direct_feedback"
                        and e["scope"]==item["scope"] and e["dimension"]==item["dimension"] for e in history):
                    raise EvolutionError("newer_owner_feedback")
            if not renewed_by_owner and any(_matches(event, item) and _counter(event) for event in history):
                item.update(status="suspended", reason="verified_counter")
            else:
                self._progress(db, item)
            self._save(db, item, new_version=True)
            result = _receipt(item)
            self._remember(db, key, proposal, result, episode, day, session_id, turn_id, spent=1)
            return result

    def _remember(self, db, key, proposal, result, episode, day, session_id, turn_id, *, spent):
        db.execute("INSERT INTO requests VALUES (?,?,?,?,?,?,?,?,?)", (key, _json(proposal), _json(result), episode, day, spent, self._now(), session_id, turn_id))

    def choose(self, dimension, options, scope, *, session_id, turn_id):
        """Read-only constrained tie-break; first option is the neutral baseline."""
        _host_id(session_id)
        _host_id(turn_id)
        if type(options) is not list or not 2 <= len(options) <= 4:
            raise EvolutionError("invalid_options")
        for value in options:
            _semantics(dimension, value, scope)
        if len(set(options)) != len(options):
            raise EvolutionError("invalid_options")
        baseline = {"value": options[0], "item_id": None, "version": None,
                    "status": "baseline", "guided_by": []}
        if not self.enabled:
            return baseline
        matching = [item for item in self._snapshot()["items"]
                    if item["dimension"] == dimension and item["scope"] == scope
                    and item["value"] in options and item["status"] in ("trial", "adopted")]
        if not matching:
            return baseline
        item = sorted(matching, key=lambda item: (item["status"] != "adopted", item["id"]))[0]
        return {"value": item["value"], "item_id": item["id"], "version": item["version"],
                "status": item["status"], "guided_by": [item["id"]]}

    def _episode(self, db, session_id, turn_id):
        episodes = {event["episode_id"] for event in self._events(db, include_revoked=True)
                    if event["session_id"] == session_id and event["turn_id"] == turn_id}
        if len(episodes) > 1:
            raise EvolutionError("ambiguous_episode")
        return _json(["event", next(iter(episodes))]) if episodes else _json(["turn", session_id, turn_id])

    def _reconcile_proposal_budget(self, db):
        # Admission order is immutable even when timestamps tie or host episode
        # bindings arrive in reverse order. Never rewrite receipts or roll a
        # current semantic version back to an earlier proposal's version.
        counts = {}
        excess = set()
        for row in db.execute("SELECT session_id,turn_id,result FROM requests WHERE spent=1 ORDER BY rowid"):
            episode = self._episode(db, row["session_id"], row["turn_id"])
            counts[episode] = counts.get(episode, 0) + 1
            if counts[episode] > self.policy["proposals_per_episode"]:
                result = _decode(row["result"])
                excess.add((result["id"], result["version"]))
        for item in self._items(db):
            if ((item["id"], item["version"]) in excess
                    and item["status"] in ("candidate", "trial", "adopted", "held")
                    and item["reason"] != "late_episode_budget"):
                item.update(status="held", reason="late_episode_budget")
                self._save(db, item)
        return excess

    def record_use(self, item_id, version, *, session_id, turn_id):
        """HOST ONLY: receipt of an actual native choice, never a render marker.

        Until host observations bind a turn to an episode, (session,turn) is its
        provisional identity. Later binding is honored when de-duplicating.
        """
        _id(item_id)
        _host_id(session_id)
        _host_id(turn_id)
        if type(version) is not int or version < 1:
            raise EvolutionError("invalid_version")
        with self._db(write=True) as db:
            row = db.execute("SELECT payload FROM items WHERE item_id=?", (item_id,)).fetchone()
            if row is None:
                raise EvolutionError("unknown_item")
            item = json.loads(row["payload"])
            if item["version"] != version:
                raise EvolutionError("version_conflict")
            episode = self._episode(db, session_id, turn_id)
            self._effective(item)
            if episode in self._use_episodes(db, item_id, version):
                return _receipt(item, usage=True)
            if item["status"] not in ("trial", "adopted"):
                raise EvolutionError("inactive_item")
            inserted = db.execute("INSERT OR IGNORE INTO uses VALUES (?,?,?,?,?,?)",
                                  (item_id, version, episode, session_id, turn_id, self._now())).rowcount
            if inserted:
                item["use_count"] += 1
                self._progress(db, item)
                self._save(db, item)
            return _receipt(item, usage=True)

    def _use_episodes(self, db, item_id, version):
        return {self._episode(db, row["session_id"], row["turn_id"])
                for row in db.execute("SELECT session_id,turn_id FROM uses WHERE item_id=? AND version=?", (item_id, version))}

    def revoke_evidence(self, event_id, *, session_id, turn_id):
        """HOST ONLY: append withdrawal and suspend its versioned dependents."""
        _id(event_id)
        _host_id(session_id)
        _host_id(turn_id)
        with self._db(write=True) as db:
            if db.execute("SELECT 1 FROM observations WHERE event_id=?", (event_id,)).fetchone() is None:
                raise EvolutionError("unknown_evidence")
            db.execute("INSERT OR IGNORE INTO revocations VALUES (?,?,?,?)", (event_id, session_id, turn_id, self._now()))
            _, invalid_versions = self._invalidated(db)
            affected = []
            for item in self._items(db):
                if (item["id"], item["version"]) in invalid_versions and item["status"] != "retired":
                    affected.append(item["id"])
                    if item["status"] != "suspended" or item["reason"] != "evidence_revoked":
                        item.update(status="suspended", reason="evidence_revoked")
                        self._save(db, item)
            return {"id": event_id, "status": "revoked", "affected_ids": affected}

    def _invalidated(self, db):
        bad_events = {row[0] for row in db.execute("SELECT event_id FROM revocations")}
        bad_versions = set()
        states = [_item(_decode(row[0])) for row in db.execute("SELECT payload FROM state_log")]
        edges = list(db.execute("SELECT event_id,item_id,version FROM observation_guidance"))
        while True:
            before = (len(bad_events), len(bad_versions))
            for item in states:
                if bad_events.intersection(item["evidence_ids"]):
                    bad_versions.add((item["id"], item["version"]))
            for edge in edges:
                if (edge["item_id"], edge["version"]) in bad_versions:
                    bad_events.add(edge["event_id"])
            if before == (len(bad_events), len(bad_versions)):
                return bad_events, bad_versions

    def render(self, scope, *, session_id, turn_id):
        """Read-only, bounded JSON soft context; never action authorization."""
        _host_id(session_id)
        _host_id(turn_id)
        if scope not in ("work", "chat", "explore"):
            raise EvolutionError("invalid_scope")
        if not self.enabled:
            return ""
        state = self._snapshot()
        items = [item for item in state["items"] if item["scope"] == scope
                 and item["status"] in ("trial", "adopted")][:self.policy["context_items"]]
        # Never reintroduce a dormant, superseded or suspended value via the
        # recent-event hints. Active slots carry their own provenance above.
        occupied = {item["dimension"] for item in state["items"] if item["scope"]==scope}
        recent = [event for event in state["events"] if event["scope"] == scope
                  and event["dimension"] not in occupied and _support(event)][:6]
        valid_ids = {event["id"] for event in state["events"]}
        views = []
        for item in items:
            view = {key: item[key] for key in ("id", "version", "domain", "dimension", "value", "scope", "status")}
            # Current provenance is a bounded view, not a copy or a truncation
            # of persistent history. Keep the latest valid admitted references.
            view["evidence_ids"] = [event_id for event_id in item["evidence_ids"] if event_id in valid_ids][-3:]
            views.append(view)
        # Bind each ID to finite semantics. Naked identifiers gave the next session no
        # way to tell which event actually supported a proposed change.
        payload = {"not_action_authorization": True, "user_model_is_agent_identity": False,
                   "items": views,
                   "recent_events": [{k:e[k] for k in ("id","dimension","value","scope","source")}
                                     for e in recent if not any(
                                         _matches(c,e) and _counter(c) for c in state["events"])]}
        if views:
            payload["usage"]="Optional tie-breaks only. Use evolution_choose for an actual matching choice."
        while payload["recent_events"] and len(_json(payload)) > self.policy["context_chars"]:
            payload["recent_events"].pop()
        while payload["items"] and len(_json(payload)) > self.policy["context_chars"]:
            payload["items"].pop()
        if not payload["items"] and not payload["recent_events"]:
            return ""
        text = _json(payload)
        return text if len(text) <= self.policy["context_chars"] else ""

    def _events(self, db, *, include_revoked=False):
        if db is None:
            return []
        events = []
        invalid = set() if include_revoked else self._invalidated(db)[0]
        where = "" if include_revoked else " WHERE event_id NOT IN (SELECT event_id FROM revocations)"
        for row in db.execute("SELECT event_id,payload,ts FROM observations" + where + " ORDER BY ts DESC,event_id"):
            event = _event(_decode(row["payload"]))
            if row["event_id"] != event["id"] or type(row["ts"]) not in (int, float) or not math.isfinite(row["ts"]):
                raise EvolutionError("malformed_state")
            if event["id"] not in invalid:
                events.append(event)
        return events

    def status(self, *, limit=20):
        """Bounded current projection/event references, not raw histories."""
        if type(limit) is not int or not 0 <= limit <= 100:
            raise EvolutionError("invalid_limit")
        result = {"enabled": self.enabled, "reason": self._reason,
                  "items": [], "recent_events": [], "counts": {"events": 0, "revocations": 0}}
        state = self._snapshot()
        if state["error"]:
            result.update(enabled=False, reason=state["error"])
        else:
            result["counts"] = state["counts"]
            result["items"] = state["items"][:limit]
            result["recent_events"] = [{key: event[key] for key in ("id", "source", "dimension", "value", "scope", "polarity")} for event in state["events"][:limit]]
        return result
