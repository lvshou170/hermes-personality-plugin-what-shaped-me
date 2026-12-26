"""Bounded native evolution adapter; no import-time I/O or model calls."""
from __future__ import annotations

from pathlib import Path


def source_matches(values, snapshot):
    """Match native task-local bindings; a bare viewer ContextVar is insufficient."""
    if type(values) is not dict or type(snapshot) is not dict:
        return False
    if (snapshot.get("viewer") is not True or snapshot.get("executing") is not True
            or snapshot.get("delegated") is not False):
        return False
    route, session_id, turn_id = snapshot.get("route"), values.get("session_id"), values.get("turn_id")
    if (type(route) is not str or not route or route != snapshot.get("bound_route")
            or type(session_id) is not str or not session_id
            or type(turn_id) is not str or not turn_id
            or session_id != snapshot.get("context_session_id")):
        return False
    author = snapshot.get("author")
    if author is None:
        return True
    if type(author) is not dict or author.get("is_bot") is not False:
        return False
    identity, name = author.get("id"), author.get("name")
    for value in (identity, name):
        if value is not None and (type(value) is not str or not value.strip()
                                  or len(value) > 200 or value != value.strip()
                                  or any(ord(char) < 32 for char in value)):
            return False
    return bool(identity or name) and not (identity or "").startswith("bot:")


def _native_source_snapshot():
    """Read installed source contracts; absent/changed contracts fail closed."""
    from contextvars import Context, ContextVar
    from agent.delegation_context import is_delegated_child_process_context
    from gateway.session_ingress import viewer_turn, executing_admission, admission_author
    from gateway.session_context import bound_session_key, _SESSION_ID, _UNSET
    from tools.approval_context import is_viewer_turn_with_approver
    if __package__:
        from .behavior_native import _eligible_viewer_submission
    else:
        from behavior_native import _eligible_viewer_submission
    # Read-only compatibility seam for the installed task-local binding. The
    # legacy get_session_env accessor can borrow another task's process env.
    if (type(_SESSION_ID) is not ContextVar or _SESSION_ID.name != "HERMES_SESSION_ID"
            or type(_UNSET) is not object or Context().run(_SESSION_ID.get) is not _UNSET):
        raise ValueError("changed_native_session_binding_contract")
    context_session_id = _SESSION_ID.get()
    live = viewer_turn.get()
    return {"viewer": _eligible_viewer_submission() and is_viewer_turn_with_approver(),
            "executing": executing_admission.get(),
            "delegated": is_delegated_child_process_context(), "route": getattr(live, "route", ""),
            "bound_route": bound_session_key(),
            "context_session_id": context_session_id if type(context_session_id) is str else "",
            "author": admission_author.get()}


def trusted_turn(values, *, home, active_home, profile, active_profile, human_viewer):
    """Admit only a root local human-viewer turn, with native per-turn fields.

    ``human_viewer`` must come from the native gateway admission accessor, never
    kwargs supplied by a model or a message-body claim. Explicit ``None`` author
    is acceptable only in that already-authenticated viewer context.
    """
    if (human_viewer is not True or profile != "default" or active_profile != profile
            or Path(home).resolve() != Path(active_home).resolve() or type(values) is not dict):
        return False
    if any(key not in values for key in ("session_id", "turn_id", "platform",
                                        "parent_session_id", "turn_author")):
        return False
    if values["platform"] not in ("desktop", "cli", "local"):
        return False
    if values["parent_session_id"] not in (None, ""):
        return False
    for key in ("session_id", "turn_id"):
        value = values[key]
        if (type(value) is not str or not value or len(value) > 200
                or value != value.strip() or any(ord(char) < 32 for char in value)):
            return False
    sender = values.get("sender_id", "")
    if type(sender) is not str or sender.startswith("bot:"):
        return False
    author = values["turn_author"]
    if author is None:
        return True
    if type(author) is not dict or author.get("is_bot") is not False:
        return False
    identity, name = author.get("id"), author.get("name")
    for value in (identity, name):
        if value is not None and (type(value) is not str or not value.strip()
                                  or len(value) > 200 or value != value.strip()
                                  or any(ord(char) < 32 for char in value)):
            return False
    return bool(identity or name) and not (identity or "").startswith("bot:")


def explicit_feedback(message):
    """Accept a standalone, explicit statement. Quoted or partial matches do not count."""
    import re
    if type(message) is not str or len(message)>1024:
        return None
    from .desktop_text import feedback
    message=feedback(message)
    if message.startswith("成长反馈 {"):
        return message[len("成长反馈 "):]
    match=re.fullmatch(r"成长反馈[：: ]+ *(工作|聊天|探索)(?:时|中)?[，, ]*"
                       r"(?:我)?(喜欢|支持|希望|不喜欢|不支持|不希望|反对) *(?:你)?(.{1,20}?)[。！!]?",message)
    if not match:return None
    area,attitude,detail=match.groups()
    lookup={
        "先试再说":("workflow_order","probe_first"),"先动手试":("workflow_order","probe_first"),
        "先列提纲":("workflow_order","outline_first"),"先列计划":("workflow_order","outline_first"),
        "专注一条思路":("exploration_depth","focused"),"多做比较":("exploration_depth","comparative"),
        "简洁一点":("explanation_style","concise"),"简洁回答":("explanation_style","concise"),
        "讲清理由":("explanation_style","reasoned"),"解释原因":("explanation_style","reasoned"),
        "先验证再提交":("self_model","test_then_commit"),"比较后再选":("self_model","compare_then_choose"),
        "先解释再检查":("self_model","explain_then_check")}
    if detail not in lookup:return None
    from .evolution_core import DIMENSIONS
    dimension,value=lookup[detail]
    scope={"工作":"work","探索":"explore","聊天":"chat"}[area]
    if scope not in DIMENSIONS[dimension]["scopes"]:return None
    return dict(dimension=dimension,value=value,scope=scope,
                polarity="support" if attitude in ("支持","希望","喜欢") else "counter")


def future_request(message):
    """Only unquoted, standalone, future-scoped requests using the existing finite lexicon."""
    import re
    if type(message) is not str or len(message)>80:
        return None
    from .desktop_text import feedback
    message=feedback(message,future=True)
    match=re.fullmatch(r"(?:以后|今后|从今以后)[，, ]*(工作|聊天|探索)(?:时|的时候)[，, ]*"
                       r"(我希望你|希望你|请你|请?改[为成回]|请别再|请不要再|不要再|别再|请)(.{1,16}?)[。！!]?",message)
    if not match:return None
    area,stance,detail=match.groups()
    if detail.startswith("你") or not detail.isprintable():
        return None
    polarity="反对" if stance.endswith("再") else "希望"
    parsed=explicit_feedback("成长反馈："+area+"时我"+polarity+detail)
    if parsed is not None and "改" in stance:
        parsed["renew"]=True
    return parsed


def queue_request(tool_name, args, *, session_id):
    """Validate bounded shape; only native post-tool admission can commit it."""
    import copy

    def atom(value, limit=200):
        return (type(value) is str and 0 < len(value) <= limit and value == value.strip()
                and not any(ord(char) < 32 for char in value))

    denied = {"ok": False, "error": "invalid_evolution_request"}
    if not atom(session_id) or type(args) is not dict:
        return denied
    if not atom(args.get("dimension"), 64) or args.get("scope") not in ("chat", "work", "explore"):
        return denied
    if tool_name == "evolution_choose":
        if set(args) != {"dimension", "options", "scope"}:
            return denied
        options = args["options"]
        if (type(options) is not list or not 2 <= len(options) <= 4
                or not all(atom(value, 128) for value in options) or len(set(options)) != len(options)):
            return denied
    elif tool_name == "evolution_propose":
        required = {"operation", "dimension", "value", "scope", "evidence_ids"}
        optional = {"target_id", "base_version"}
        if not required.issubset(args) or set(args) - required - optional:
            return denied
        if args["operation"] not in ("ADD", "REVISE", "RETRACT") or not atom(args["value"], 128):
            return denied
        evidence = args["evidence_ids"]
        if (type(evidence) is not list or len(evidence) > 8
                or not all(atom(value) for value in evidence) or len(set(evidence)) != len(evidence)):
            return denied
        if args["operation"] == "ADD":
            if set(args) & optional:
                return denied
        elif (not optional.issubset(args) or not atom(args["target_id"])
              or type(args["base_version"]) is not int or args["base_version"] < 1):
            return denied
    else:
        return denied
    return {"ok": True, "state": "awaiting_native_admission", "request": copy.deepcopy(args)}


def _native_correlation_valid(session_id, turn_id, tool_call_id):
    return all(type(value) is str and 0 < len(value) <= limit
               and value == value.strip() and not any(ord(char) < 32 for char in value)
               for value, limit in ((session_id, 200), (turn_id, 200), (tool_call_id, 128)))


def _request_identity(request):
    """Immutable identity of an already validated, bounded request snapshot."""
    import json
    return json.dumps(request, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _guidance_ref(item_id, version):
    """Freeze an exact host-produced semantic ref; never guess or normalize."""
    import re
    if (type(item_id) is not str
            or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}", item_id) is None
            or type(version) is not int or not 1 <= version <= 2**63 - 1):
        raise ValueError("invalid_host_guidance_ref")
    return (item_id, version)


class NativeBridge:
    """Correlate native lifecycle admission and a real bounded-choice receipt.

    Engine injection in unit tests is an observation sink, not a substitute for
    the separate real SQLite/native integration acceptance tests.
    """

    def __init__(self, home, *, profile="default", engine_factory=None,
                 active_home=None, active_profile=None, is_viewer=None,
                 mode_classifier=None, clock=None):
        import threading
        import time
        from collections import OrderedDict
        self.home = Path(home)
        self.profile = profile
        self.clock = time.time if clock is None else clock
        if active_home is None:
            from hermes_constants import get_hermes_home
            active_home = get_hermes_home
        if active_profile is None:
            from hermes_cli.profiles import get_active_profile_name
            active_profile = get_active_profile_name
        self.active_home, self.active_profile = active_home, active_profile
        self.is_viewer = is_viewer  # Injectable unit seam; production always reads native bindings.
        self.engine_factory = engine_factory
        self.mode_classifier = mode_classifier
        self._lock = threading.RLock()
        self._admissions, self._responses = OrderedDict(), OrderedDict()

    def _viewer(self, values):
        try:
            if self.is_viewer is not None:
                return self.is_viewer() is True
            return source_matches(values, _native_source_snapshot())
        except Exception:
            return False

    def _engine(self, owner=None):
        if self.engine_factory is not None:
            return self.engine_factory(home=self.home, clock=self.clock)
        if __package__:
            from .evolution_core import EvolutionEngine
        else:
            from evolution_core import EvolutionEngine
        growth_home = self.home / "evolution"
        # Validate the original (unresolved) path before opening external policy.
        # Resolving first would erase a junction/symlink boundary.
        EvolutionEngine(home=growth_home, clock=self.clock)
        policy_path = growth_home / "policy.json"
        policy = None
        try:
            if policy_path.is_file():
                import json
                def unique_fields(pairs):
                    parsed = {}
                    for key, value in pairs:
                        if key in parsed:
                            raise ValueError("duplicate_policy_field")
                        parsed[key] = value
                    return parsed
                with policy_path.open("rb") as handle:
                    raw = handle.read(16385)
                if len(raw) > 16384:
                    raise ValueError("oversized_policy")
                policy = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
        except (OSError, ValueError, RecursionError):
            policy = {}
        if owner is not None:
            from .openchoice_native import private_state
            from .openchoice_stance import _private_sqlite_path
            growth_home = private_state(self.home,owner)/"growth-v1"
            _private_sqlite_path(growth_home/"evolution.sqlite3")
        return EvolutionEngine(home=growth_home, policy=policy, clock=self.clock)

    def settled_request(self, owner, declaration, session, turn, *, expected=None):
        """Called only after the exact originating viewer reply has settled."""
        import json
        import uuid
        engine=self._engine(owner)
        if not engine.enabled:
            return "off"
        declaration=dict(declaration)
        renew=declaration.pop("renew",False)
        if renew and expected!=self.slot_marker(self.current_slot(owner,declaration)):
            return "conflict"
        identity=json.dumps((session,turn))
        event=dict(id=str(uuid.uuid5(uuid.NAMESPACE_OID,identity+":future")),
                   episode_id=str(uuid.uuid5(uuid.NAMESPACE_OID,identity)),
                   session_id=session,turn_id=turn,source="direct_feedback",guided_by=[],**declaration)
        engine.observe(event)
        pairs={k:declaration[k] for k in ("dimension","scope","value")}
        slot=next((r for r in engine.status(limit=100)["items"] if
                   r["dimension"]==pairs["dimension"] and r["scope"]==pairs["scope"]),None)
        if declaration["polarity"]=="counter":
            return "suspended" if slot and slot["value"]==pairs["value"] and slot["status"]=="suspended" else "counter"
        if renew and slot and (not expected or expected[:2]!=self.slot_marker(slot)[:2]):
            return "conflict"
        if slot and (not renew or (slot["status"] in ("trial","adopted") and slot["value"]==pairs["value"])):
            return slot["status"] if slot["value"]==pairs["value"] else "conflict"
        proposal=dict(operation="ADD",evidence_ids=[event["id"]],**pairs)
        if slot:
            if slot["status"]=="retired":return "retired"
            proposal.update(operation="REVISE",target_id=slot["id"],base_version=slot["version"])
        result=engine.propose(proposal,session_id=session,turn_id=turn,renewed_by_owner=renew)
        return result["status"]

    @staticmethod
    def slot_marker(slot):
        if slot:
            return slot["id"],slot["version"],slot["status"]

    def current_slot(self,owner,declaration):
        state=self._engine(owner).status(limit=100)
        if not state["enabled"]:raise ValueError("growth_unavailable")
        return next((r for r in state["items"] if r["dimension"]==declaration["dimension"]
                     and r["scope"]==declaration["scope"]),None)

    def _scope(self, message):
        if self.mode_classifier is not None:
            return self.mode_classifier(message)
        if __package__:
            from .behavior_core import classify_mode, _turn_text
            return classify_mode(_turn_text(message), source="direct_user")
        return "chat"

    def pre(self, **values):
        import json
        try:
            with self._lock:
                if not trusted_turn(values, home=self.home, active_home=self.active_home(),
                                    profile=self.profile, active_profile=self.active_profile(),
                                    human_viewer=self._viewer(values)):
                    return {}
                from .host_v1 import bound_claim
                from .openchoice_native import _private_owner
                session_id, turn_id = values["session_id"], values["turn_id"]
                claim=bound_claim(self.home,session_id)
                owner=_private_owner(claim,self.home,session_id) if claim else None
                # An unverified desktop viewer must never inherit the older profile-wide ledger.
                if not owner and values.get("platform")!="cli":
                    return {}
                engine = self._engine(owner)
                if engine.status().get("enabled") is not True:
                    return {}
                existing = self._admissions.get((session_id, turn_id))
                if existing is not None:
                    if existing["owner"]!=owner or (owner and not existing["claim"].permits()):
                        return {}
                    # Recheck current gates above, but never renew or replace
                    # the first returned context, provenance, scope or receipts.
                    rendered = existing["context"]
                    return {"context": rendered} if rendered else {}
                scope = self._scope(values.get("user_message"))
                if scope not in ("chat", "work", "explore"):
                    return {}
                # Serialize first rendering with admission and return so a
                # concurrent pre cannot expose a different, unrecorded context.
                message=values.get("user_message")
                from . import journal_input
                from .experience import private_cues_allowed, skip_recording, skip_recall
                submitted=claim.store.admissions.get(admission_id=claim.admission).payload.get("text") if owner else message
                original,current=journal_input.pair(submitted,message)
                if (skip_recording(current) or (current!=original and skip_recording(original))
                        or future_request(message) is not None):
                    return {}
                rendered = (engine.render(scope, session_id=session_id, turn_id=turn_id)
                            if (original==current or not skip_recall(original))
                            and private_cues_allowed(message,values.get("conversation_history") or (),request=current)
                            and explicit_feedback(message) is None else "")
                refs = ()
                if rendered:
                    data = json.loads(rendered)
                    items = data["items"]
                    if type(items) is not list or len(items) > 2:
                        raise ValueError("invalid_rendered_guidance")
                    refs = tuple(_guidance_ref(item.get("id", item.get("item_id")), item["version"])
                                 for item in items)
                guided = tuple(dict.fromkeys(item_id for item_id, version in refs))
                feedback_claim = claim if owner and explicit_feedback(message) is not None else None
                self._admissions[(session_id, turn_id)] = {
                    "owner":owner,"claim":claim,
                    "feedback_claim": feedback_claim,
                    "scope": scope, "guided_by": guided, "guidance_versions": refs, "created": self.clock(),
                    "context": rendered, "receipts": set()}
                while len(self._admissions) > 128:
                    self._admissions.popitem(last=False)
                return {"context": rendered} if rendered else {}
        except Exception:
            return {}

    def handler(self, tool_name, args, *, session_id=None):
        import json
        return json.dumps(queue_request(tool_name, args, session_id=session_id), ensure_ascii=False)

    def on_tool(self, *, tool_name=None, args=None, result=None, session_id=None,
                turn_id=None, tool_call_id=None, status=None, **unused):
        import json
        import uuid
        if (tool_name not in ("evolution_choose", "evolution_propose")
                or not _native_correlation_valid(session_id, turn_id, tool_call_id)
                or type(args) is not dict or type(result) is not str):
            return {}
        if not self._viewer({"session_id": session_id, "turn_id": turn_id}):
            return {}
        key = (session_id, turn_id, tool_call_id)
        with self._lock:
            admission = self._admissions.get((session_id, turn_id))
            if key in self._responses or admission is None or status != "ok":
                return {}
            if self.clock() - admission["created"] > 1800:
                return {}
            # Replay protection belongs to the admission, not the evictable
            # response cache. Never recycle receipt slots within a live turn.
            if tool_call_id in admission["receipts"] or len(admission["receipts"]) >= 256:
                return {}
            try:
                pending = json.loads(result)
                valid = queue_request(tool_name, args, session_id=session_id)
                if not valid["ok"] or pending != valid or args["scope"] != admission["scope"]:
                    return {}
                args = valid["request"]  # Private validated data, never a caller-owned dict/list.
                request_identity = _request_identity(args)
                # Reserve before dispatch: even an unavailable/partial attempt
                # cannot repeat controller operations under the same host ID.
                admission["receipts"].add(tool_call_id)
                from .openchoice_native import _private_owner
                owner=admission["owner"]
                if owner and _private_owner(admission["claim"],self.home,session_id)!=owner:
                    return {}
                engine = self._engine(owner)
                if engine.status().get("enabled") is not True:
                    return {}
                if tool_name == "evolution_propose":
                    verdict = engine.propose(args, session_id=session_id, turn_id=turn_id)
                    response = json.dumps({"ok": True, **verdict}, ensure_ascii=False)
                    self._responses[key] = (tool_name, request_identity, response)
                    while len(self._responses) > 256:
                        self._responses.popitem(last=False)
                    return {}
                choice = engine.choose(args["dimension"], args["options"], args["scope"],
                                       session_id=session_id, turn_id=turn_id)
                refs = admission["guidance_versions"]
                choice_guided = choice.get("guided_by")
                if type(choice_guided) is not list:
                    raise ValueError("invalid_choice_guidance")
                if choice.get("item_id") is not None:
                    chosen_ref = _guidance_ref(choice["item_id"], choice["version"])
                    if choice_guided != [chosen_ref[0]]:
                        raise ValueError("inconsistent_choice_guidance")
                    refs = refs + (chosen_ref,)
                elif choice_guided or choice.get("version") is not None:
                    raise ValueError("incomplete_choice_guidance")
                refs = tuple(dict.fromkeys(refs))  # All branches, including an unguided baseline choice.
                guided = list(dict.fromkeys(item_id for item_id, version in refs))
                event_id = str(uuid.uuid5(uuid.NAMESPACE_OID, json.dumps(key) + ":choice"))
                event = {"id": event_id,
                         "episode_id": str(uuid.uuid5(uuid.NAMESPACE_OID, json.dumps(key[:2]))),
                         "session_id": session_id, "turn_id": turn_id,
                         "source": "native_choice", "dimension": args["dimension"],
                         "value": choice["value"], "scope": args["scope"],
                         "polarity": "support", "guided_by": guided}
                if refs:
                    event["guidance_versions"] = [{"id": item_id, "version": version}
                                                   for item_id, version in refs]
                engine.observe(event)
                use_result = None
                if choice.get("item_id") is not None:
                    use_result = engine.record_use(choice["item_id"], choice["version"],
                                                   session_id=session_id, turn_id=turn_id)
                response = json.dumps({"ok": True, **choice, "observation_id": event_id,
                                       "use_result": use_result}, ensure_ascii=False)
                self._responses[key] = (tool_name, request_identity, response)
                while len(self._responses) > 256:
                    self._responses.popitem(last=False)
            except Exception:
                return {}
        return {}

    def post(self, **values):
        """Consume explicit typed human feedback only, never a model's self-grade."""
        import json
        import uuid
        session_id, turn_id = values.get("session_id"), values.get("turn_id")
        if any(type(value) is not str for value in (session_id, turn_id)):
            return {}
        with self._lock:
            admission = self._admissions.pop((session_id, turn_id), None)
            for key in list(self._responses):
                if key[:2] == (session_id, turn_id):
                    del self._responses[key]
        if admission is None:
            return {}
        try:
            if not trusted_turn(values, home=self.home, active_home=self.active_home(),
                                profile=self.profile, active_profile=self.active_profile(),
                                human_viewer=self._viewer(values)):
                return {}
            message = values.get("user_message")
            declaration=explicit_feedback(message)
            if declaration is None:
                return {}
            def unique_fields(pairs):
                parsed = {}
                for key, value in pairs:
                    if key in parsed:
                        raise ValueError("duplicate_feedback_field")
                    parsed[key] = value
                return parsed
            # Bind feedback to the original visible, owner-submitted text. This is separate
            # from the assistant reply and the automatic growth settlement path.
            from .openchoice_native import _private_owner
            claim = admission.get("feedback_claim")
            if not claim or _private_owner(claim, self.home, session_id)!=admission["owner"]:
                return {}
            row = claim.store.admissions.get(admission_id=claim.admission)
            if row.payload.get("text") != message or row.payload.get("attachments_v1"):
                return {}
            feedback = (json.loads(declaration,object_pairs_hook=unique_fields)
                        if type(declaration) is str else declaration)
            if (type(feedback) is not dict or set(feedback) != {"dimension", "value", "scope", "polarity"}
                    or feedback.get("polarity") not in ("support", "counter")):
                return {}
            request = {"operation": "ADD", "evidence_ids": [],
                       **{key: feedback[key] for key in ("dimension", "value", "scope")}}
            if not queue_request("evolution_propose", request, session_id=session_id)["ok"]:
                return {}
            engine = self._engine(admission["owner"])
            if engine.status().get("enabled") is not True:
                return {}
            identity = json.dumps((session_id, turn_id))
            engine.observe({"id": str(uuid.uuid5(uuid.NAMESPACE_OID, identity + ":feedback")),
                            "episode_id": str(uuid.uuid5(uuid.NAMESPACE_OID, identity)),
                            "session_id": session_id, "turn_id": turn_id,
                            "source": "direct_feedback", **feedback, "guided_by": []})
        except Exception:
            return {}
        return {}

    def transform(self, *, tool_name=None, args=None, result=None, session_id=None, turn_id=None,
                  tool_call_id=None, status=None, **unused):
        import json
        if tool_name not in ("evolution_choose", "evolution_propose"):
            return None
        correlated = _native_correlation_valid(session_id, turn_id, tool_call_id)
        unavailable = json.dumps({"ok": False, "error": "growth_not_admitted_or_unavailable",
                                  "existing_behavior_unchanged": True})
        try:
            # Shape recognition must not depend on missing native metadata.
            # This sentinel only validates the envelope; it never admits a turn.
            expected = queue_request(tool_name, args, session_id="pending-shape-check")
            identity = _request_identity(expected["request"]) if expected["ok"] else None
            if correlated:
                with self._lock:
                    cached = self._responses.get((session_id, turn_id, tool_call_id))
                    if cached is not None:
                        return cached[2] if cached[:2] == (tool_name, identity) else unavailable
                    admission = self._admissions.get((session_id, turn_id))
                    if admission is not None and tool_call_id in admission["receipts"]:
                        return unavailable  # Evicted/failed receipts are never revived.
            if expected["ok"] and type(result) is str and json.loads(result) == expected:
                # The outer sequential registry executor suppresses inner post.
                # Commit on the same real transform receipt, before its result
                # is consumed; a later terminal post is deduplicated by host IDs.
                if correlated:
                    self.on_tool(tool_name=tool_name, args=expected["request"], result=result,
                                 session_id=session_id, turn_id=turn_id,
                                 tool_call_id=tool_call_id, status=status)
                    current = queue_request(tool_name, args, session_id="pending-shape-check")
                    identity = _request_identity(current["request"]) if current["ok"] else None
                    with self._lock:
                        cached = self._responses.get((session_id, turn_id, tool_call_id))
                        if cached is not None and cached[:2] == (tool_name, identity):
                            return cached[2]
                return unavailable
        except Exception:
            pass
        return None


def register(ctx, *, home=None, profile=None, active_home=None, active_profile=None,
             clock=None, engine_factory=None, is_viewer=None, mode_classifier=None):
    """Register optional growth alongside, never instead of, existing behavior."""
    if home is None:
        from hermes_constants import get_hermes_home
        home = get_hermes_home()
    if profile is None:
        from hermes_cli.profiles import get_active_profile_name
        profile = get_active_profile_name()
    if profile != "default":
        return None
    from tools.registry import _note_verdict_expiry, no_cache_check_fn
    bridge = NativeBridge(home, profile=profile, active_home=active_home,
                          active_profile=active_profile, clock=clock,
                          engine_factory=engine_factory, is_viewer=is_viewer,
                          mode_classifier=mode_classifier)
    for name, callback in (("pre_llm_call", bridge.pre), ("post_llm_call", bridge.post),
                           ("post_tool_call", bridge.on_tool), ("transform_tool_result", bridge.transform)):
        ctx.register_hook(name, callback)

    @no_cache_check_fn
    def available():
        # policy.json is outside the host config fingerprint: expire derived catalogs too.
        _note_verdict_expiry(0.0)
        try:
            return (Path(bridge.active_home()).resolve() == bridge.home
                    and bridge.active_profile() == profile
                    and bridge._engine().enabled)
        except Exception:
            return False

    catalogue = {"workflow_order": ("probe_first", "outline_first"),
                 "exploration_depth": ("focused", "comparative"),
                 "explanation_style": ("concise", "reasoned"),
                 "interest_focus": ("systems", "language", "science", "art"),
                 "self_model": ("test_then_commit", "compare_then_choose", "explain_then_check")}
    allowed_values = sorted({value for options in catalogue.values() for value in options})
    catalogue_text = "; ".join(key + "=" + "|".join(values) for key, values in catalogue.items())
    dimension = {"type": "string", "enum": list(catalogue), "description": catalogue_text}
    scope = {"type": "string", "enum": ["chat", "work", "explore"]}
    atom = {"type": "string", "minLength": 1, "maxLength": 200}
    schemas = [
        {"name": "evolution_choose", "description": "Choose between bounded low-risk options using owned trial/adopted preferences. Records a native choice, not task success, feelings or permission. First option is neutral baseline. No external action is executed.",
         "parameters": {"type": "object", "additionalProperties": False,
            "required": ["dimension", "options", "scope"],
            "properties": {"dimension": dimension, "scope": scope,
                "options": {"type": "array", "minItems": 2, "maxItems": 4, "uniqueItems": True,
                            "items": {"type": "string", "minLength": 1, "maxLength": 128, "enum": allowed_values}}}}},
        {"name": "evolution_propose", "description": "Propose a local persona delta from native event IDs. Controller owns validation, budgets and adoption. Only finite catalog values; not policy, identity principles, user portrait or authorization. REVISE/RETRACT require target_id and exact base_version.",
         "parameters": {"type": "object", "additionalProperties": False,
            "required": ["operation", "dimension", "value", "scope", "evidence_ids"],
            "properties": {"operation": {"type": "string", "enum": ["ADD", "REVISE", "RETRACT"]},
                "dimension": dimension, "scope": scope,
                "value": {"type": "string", "minLength": 1, "maxLength": 128, "enum": allowed_values},
                "evidence_ids": {"type": "array", "maxItems": 8, "uniqueItems": True, "items": atom},
                "target_id": atom, "base_version": {"type": "integer", "minimum": 1}}}},
    ]
    for schema in schemas:
        name = schema["name"]
        ctx.register_tool(name=name, toolset="evolution", schema=schema,
                          handler=lambda args, _name=name, **kw: bridge.handler(_name, args, session_id=kw.get("session_id")),
                          check_fn=available)
    return bridge
