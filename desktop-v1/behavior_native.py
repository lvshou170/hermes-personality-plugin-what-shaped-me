"""Trusted turn checks for the local Desktop adapter."""
def _trusted_local_turn(values):
    """Accept only explicit host-supplied per-turn provenance, never text/env.

    Presence is distinct from absence. An explicit None is an unattributed
    author, not proof of a user; the gateway viewer check is separate.
    """
    if "turn_author" not in values or "parent_session_id" not in values:
        return False
    if values["parent_session_id"] not in (None, ""):
        return False
    author = values["turn_author"]
    if author is None:
        return True
    if type(author) is not dict or author.get("is_bot") is not False:
        return False
    identity, name = author.get("id"), author.get("name")
    if any(value is not None and (not isinstance(value, str) or not value.strip() or len(value) > 200)
           for value in (identity, name)):
        return False
    return bool(identity or name) and not (identity or "").startswith("bot:")


def _eligible_viewer_submission():
    """Check the pinned host's submission of this exact event, not its text/display."""
    from gateway.session_context import _SESSION_TURN_EVENT
    from gateway.session_display import admission_submission
    from hermes_cli.plugin_session import fork_origin, turn_origin

    if fork_origin() or turn_origin() is not None:
        return False
    event = _SESSION_TURN_EVENT.get()
    if event is None or getattr(event, "internal", False):
        return False
    submission_id = admission_submission(event).get("submission_id")
    # session_onboarding routes its host-authored opening through normal viewer
    # transport. Hidden presentation alone does not describe who authored it.
    return (type(submission_id) is str and bool(submission_id)
            and not submission_id.startswith("onboarding-opening:"))


def _trusted_native_source(values):
    """Require the gateway's own viewer admission, including for CLI sessions."""
    from gateway.session_context import bound_session_env, bound_session_key
    from gateway.session_ingress import executing_admission, viewer_turn
    from hermes_cli.plugin_session import in_delegated_child

    if in_delegated_child(include_subprocesses=True):
        return False
    executing = executing_admission.get()
    viewer = viewer_turn.get()
    if executing is not True or viewer is None:
        return False
    session_id = values.get("session_id")
    route = bound_session_key()
    return (type(session_id) is str and bool(session_id) and bool(route)
            and route == getattr(viewer, "route", None)
            and session_id == bound_session_env("HERMES_SESSION_ID")
            and _eligible_viewer_submission())
