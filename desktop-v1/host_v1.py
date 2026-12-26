"""v1.0.3 host adapter for the integrated personality plugin.

The gateway owns session identity. A GUI label or a tool argument never proves a turn.
"""
from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path
from threading import RLock


@dataclass(frozen=True)
class Claim:
    authority: object
    viewer: object
    home: Path
    session: str
    admission: str
    request: str
    epoch: int
    generation: int
    actors: tuple

    @property
    def store(self):
        return self.authority.persistence

    def live(self):
        return self.authority.sessions.get(self.session)

    def permits(self, *, executing=True, blocking=False):
        from gateway.session_ingress import viewer_turn, executing_admission
        from gateway.session_context import _SESSION_TURN_EVENT, bound_session_env, bound_session_key
        from gateway.session_display import admission_submission
        from hermes_cli import plugin_session
        from hermes_constants import get_hermes_home
        event = _SESSION_TURN_EVENT.get()
        live = self.live()
        if (not executing or executing_admission.get() is not True or viewer_turn.get() is not self.viewer
                or live is not self.viewer or self.authority is not plugin_session._turn_authority()
                or self.authority.retiring or self.authority.retired
                or self.authority.epoch != self.epoch or self.authority.executing.get(self.session) != self.generation
                or plugin_session.in_delegated_child(include_subprocesses=True)
                or plugin_session.fork_origin() or plugin_session.turn_origin() is not None
                or Path(get_hermes_home()).resolve() != self.home
                or bound_session_env("HERMES_SESSION_ID") != self.session or bound_session_key() != live.route
                or event is None or event.internal or event.message_id != self.admission
                or admission_submission(event).get("submission_id") != self.request):
            return False
        lock = live.event_stream.lock
        if not lock.acquire(blocking=blocking):
            return False
        try:
            stamp = live.event_stream.execution
            return (self.admission not in live.settling and self.admission not in live.shown
                    and stamp == {"authority_epoch": self.epoch, "execution_generation": self.generation,
                                  "admission_id": self.admission}
                    and len(self.actors) == len(live.subscribers) == 1
                    and all(live.subscribers.get(key) is actor for key, actor in self.actors))
        finally:
            lock.release()


def bound_claim(home, session):
    from gateway.session_context import _SESSION_TURN_EVENT
    from gateway.session_display import admission_submission
    from gateway.session_ingress import viewer_turn
    from hermes_cli.plugin_session import _turn_authority
    event = _SESSION_TURN_EVENT.get()
    viewer = viewer_turn.get()
    authority = _turn_authority()
    if event is None or viewer is None or authority is None:
        return None
    request = admission_submission(event).get("submission_id")
    if not request or request.startswith(("hosted:", "onboarding-opening:")):
        return None
    with viewer.event_stream.lock:
        stamp = viewer.event_stream.execution or {}
        generation = stamp.get("execution_generation")
        if type(generation) is not int:
            return None
        claim = Claim(authority, viewer, home, session, event.message_id, request, authority.epoch,
                      generation, tuple(viewer.subscribers.items()))
    return claim if claim.permits() else None


class Context:
    """Restore legacy correlation fields only from an actual running v1 viewer turn."""
    def __init__(self, original):
        self.original = original
        self.turns = OrderedDict()
        self.lock = RLock()

    def __getattr__(self, name):
        return getattr(self.original, name)

    def register_hook(self, name, callback, **options):
        if name not in ("pre_llm_call", "post_llm_call"):
            return self.original.register_hook(name, callback, **options)

        def wrapped(**values):
            from gateway.session_context import _SESSION_TURN_EVENT
            from gateway.session_ingress import admission_author
            from .behavior_native import _trusted_native_source
            key = tuple(values.get(k) for k in ("session_id", "task_id", "turn_id"))
            if not all(type(v) is str and 0 < len(v) <= 512 for v in key):
                return {}
            if not _trusted_native_source(values):
                return {}
            author = admission_author.get()
            event = _SESSION_TURN_EVENT.get()
            if "turn_author" in values and values["turn_author"] != author:
                return {}
            if author is not None and (type(author) is not dict or author.get("is_bot") is not False):
                return {}
            identity = (event.message_id, values.get("platform"), author)
            with self.lock:
                if name == "pre_llm_call":
                    if (values.get("parent_session_id", "absent") not in (None, "")
                            or str(values.get("sender_id", "")).startswith("bot:")):
                        return {}
                    self.turns.setdefault(key, (identity, values.get("sender_id", ""), id(event)))
                    while len(self.turns) > 128:
                        self.turns.popitem(last=False)
                ticket = self.turns.get(key)
                if not ticket or ticket[0] != identity or ticket[2] != id(event):
                    return {}
            values.update(turn_author=author, parent_session_id="", sender_id=ticket[1])
            return callback(**values)
        return self.original.register_hook(name, wrapped, **options)

    def finish(self, **values):
        key = tuple(values.get(k) for k in ("session_id", "task_id", "turn_id"))
        with self.lock:
            self.turns.pop(key, None)


def register(ctx):
    from . import evolution_native, openchoice_native, experience
    from .expressions import register_dialogue
    bridge = Context(ctx)
    base = evolution_native.register(bridge)
    if base is not None:
        runtime = experience.register(bridge, base)
        openchoice_native.register(bridge, base, receipt=runtime.observed_private)
        register_dialogue(bridge, base, runtime.language)
        ctx.register_hook("post_llm_call", bridge.finish)
