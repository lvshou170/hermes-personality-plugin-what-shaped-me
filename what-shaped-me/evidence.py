"""Short-lived, non-authoritative verification cues. Raw messages never enter the cache."""
from collections import OrderedDict
from hashlib import blake2s
import json
import re
from threading import Lock
from time import monotonic


def _key(*items):
    if not all(type(item) is str and 0 < len(item) <= 512 for item in items):
        return None
    return blake2s(json.dumps(items).encode(), digest_size=16).digest()


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def verdict(result, status, error_type, *, receipt=None):
    """Adapt Stage08 feedback's distinction between a command exit and an actual check."""
    if status != "ok" and (status != "error" or error_type != "tool_error"):
        return None
    if type(result) is str and len(result) <= 500_000:
        try:
            result = json.loads(result, object_pairs_hook=_unique)
        except (ValueError, RecursionError):
            return None
    if (type(result) is not dict or result.get("error", True) is not None
            or "status" in result or "session_id" in result
            or any(result.get(k) for k in ("blocked_by_policy", "sudo_auth_failed",
                                           "environment_recreated", "cwd_fallback"))):
        return None
    evidence = result.get("verification_evidence")
    code = result.get("exit_code")
    if (type(code) is not int or code < 0 or type(evidence) is not dict
            or evidence.get("scope") not in ("full", "targeted")):
        return None
    family = _key(evidence.get("kind"), evidence["scope"], evidence.get("canonical_command"))
    outcome = evidence.get("status")
    if family and ((code > 0 and outcome == "failed")
                or (code == 0 and outcome == "passed" and status == "ok")):
        # Stock 1.0.3 elides both the working tree and the target arguments.
        # A bare 'pytest' family is never an identity, even within one turn.
        target = evidence.get("target_digest_v1")
        if type(target) is str and re.fullmatch("[0-9a-f]{64}",target):
            return _key("target",family.hex(),target), outcome
        if receipt:
            return _key("unbound",receipt.hex()), outcome
        return None


def received(values):
    identity = _key(*(values.get(k) for k in ("session_id","task_id","turn_id","tool_call_id")))
    if identity:
        return verdict(values.get("result"),values.get("status"),values.get("error_type"),receipt=identity)
    return None


class Checks:
    """Correlate native observations with the last exchange in this host's history."""
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.turns = OrderedDict()
        self.lock = Lock()

    def _expire(self):
        cutoff = self.clock() - 1800
        while self.turns and next(iter(self.turns.values()))[0] < cutoff:
            self.turns.popitem(last=False)

    def open_turn(self, values, calls):
        session = _key(values.get("session_id"))
        turn = _key(values.get("session_id"), values.get("task_id"), values.get("turn_id"))
        if not turn:
            return None
        with self.lock:
            self._expire()
            if turn not in self.turns:
                self.turns[turn] = (self.clock(), session, {})
                while len(self.turns) > 128:
                    self.turns.popitem(last=False)
            if not calls:
                return None
            ids = [_key(call) for call in calls]
            if None in ids or len(set(ids)) != len(ids):
                return None
            # A missing native observation, mixed turns or a reused ID is ambiguous.
            matches = [events for other, (_, owner, events) in self.turns.items()
                       if session == owner and other != turn and any(i in events for i in ids)]
            if len(matches) != 1 or not all(i in matches[0] for i in ids):
                return None
            events = [matches[0][i] for i in ids]
        latest = {}
        repaired = False
        for event in events:
            if event:
                key, outcome = event
                repaired |= latest.get(key) == "failed" and outcome == "passed"
                latest[key] = outcome
        if "failed" in latest.values():
            if "passed" in latest.values():
                return "unresolved"
            return "failed"
        if latest:
            return "rechecked" if repaired else "passed"
        return None

    def observe(self, *, tool_name=None, result=None, status=None, error_type=None, **values):
        if tool_name not in ("terminal", "functions.terminal"):
            return
        turn = _key(values.get("session_id"), values.get("task_id"), values.get("turn_id"))
        call = _key(values.get("tool_call_id"))
        if not turn or not call:
            return
        item = received(dict(values,result=result,status=status,error_type=error_type))
        with self.lock:
            self._expire()
            if turn not in self.turns:
                return
            events = self.turns[turn][2]
            if call in events:
                if events[call] != item:
                    events[call] = None
            elif len(events) < 64:
                events[call] = item
