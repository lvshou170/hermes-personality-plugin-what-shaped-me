"""On-demand actions in the authenticated owner's private Desktop DM. No prompt producer."""
from collections import OrderedDict
from hashlib import sha256
import json
from pathlib import Path
import stat
from threading import Lock
from time import monotonic

from .evolution_native import _native_correlation_valid, _native_source_snapshot, source_matches, trusted_turn
from .inquiry_native import decode

OPS = {'notes': ('list','read','put','annotate','begin','receipt'), 'studio': ('list','open','new','append','revise','stop','begin','receipt'),
       'stance': ('list','offer','revise','correct','read','begin','receipt')}
NON_WRITES = ('read','open','list','begin','receipt')
READ_NOT_FOUND = {'notes': 'openchoice_page_not_found', 'stance': 'openchoice_stance_not_found'}
RECOVERY = (' For a distinct write intent use begin {} first, then keep its operation_id as a top-level field for that operation. '
            'Without an ID identical action and payload mean one intent, including in later turns. Never retry automatically. '
            'After reauthorization use read-only receipt: {operation_id} returns only the original receipt for that ID '
            '(scope=id_only); it does not verify a proposed write. Use {operation_id,op,payload} to verify the original '
            'plan (scope=verified_intent), or {op,payload} for an unkeyed write. private_write_intent_conflict means '
            'the key is bound to another plan; do not retry. not_recorded is a snapshot, not proof of failure.')
NOT_DISPATCHED = '{"ok":false,"error":"private_write_not_dispatched","automatic_retry":false}'
WITHHELD = '{"ok":false,"error":"private_write_outcome_withheld","automatic_retry":false}'
CONFLICT = '{"ok":false,"error":"private_write_intent_conflict","automatic_retry":false}'
HELP = {
    'notes': 'Explicit private notebook. list: optional offset, titles only. read: page and optional version; put: page,text,expected (0 for new); annotate: page,version,quote,text. Only read returns the selected page body.',
    'studio': 'Private workpad. list: {}; open: work; new: draft or question; append/revise: work,base_revision,body; stop: work,base_revision. List gives handles, not bodies.',
    'stance': 'Private revisable stance, not shared persona or a promise. list: optional offset, IDs only. Otherwise supply stance_id. read optionally history; offer kind=choice/user_view/attribution,text; revise action=choose/shelve/decline/withdraw, text/target_id/basis_ids as needed, optional reason. To note a consequence without changing the choice, revise action=reflect with choice_revision and text (private interpretation only, never independent evidence); correct target_id. Changes require current base_revision (0 for new).',
}
DENIED = '{"ok":false,"error":"openchoice_not_admitted"}'
INVALID = '{"ok":false,"error":"openchoice_invalid_action"}'


def _switches(base):
    """A local host-owned enablement input; absent/malformed/redirected means OFF."""
    home = base.home
    if (base.profile != 'default' or base.active_profile() != base.profile or not home.is_absolute()
            or str(home).startswith(('\\\\','//')) or '..' in home.parts or Path(base.active_home()) != home):
        return {}
    p = home/'openchoice'/'policy.json'
    for parent in (*reversed(p.parents),p):
        info = parent.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info,'st_file_attributes',0) & 1024:
            return {}
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        return {}
    with p.open('rb') as f:
        raw = f.read(513)
    if len(raw)>512:
        return {}
    v = decode(raw.decode('utf8'),512)
    return v if (type(v) is dict and set(v)=={'version',*OPS} and type(v['version']) is int
                 and v['version']==1 and all(type(v[k]) is bool for k in OPS)) else {}


def _origin_permits(claim):
    return claim.permits()


def private_state(home, owner):
    # Version-owned namespace; no lookup or fallback into the legacy directory.
    return home/'openchoice'/'private-s08-v2'/sha256(owner.encode('utf8')).hexdigest()


def _desktop_payload(payload):
    allowed = {'text','attachments_v1','surface_v1','display_v1'}
    if 'cli_turn_v1' in payload:
        batch = payload['cli_turn_v1']
        if type(batch) is not dict or set(batch) != {'clarify_batch'} or batch['clarify_batch'] is not True:
            return False
        allowed.add('cli_turn_v1')
    return not (set(payload) - allowed)


def _private_owner(claim, home, session):
    from gateway.config import Platform
    from gateway.session_policy import restore_policy
    live = claim.live()
    if (not _origin_permits(claim) or live is None or live.source.platform != Platform.LOCAL or live.source.chat_type != 'dm'
            or live.source.thread_id or claim.home != home or claim.session != session):
        return None
    # Creation policy is frozen even when the execution context has no cached policy.
    policy = restore_policy(claim.store.bindings.receipt(session).policy)
    if policy.source != 'gui' or policy.platform != 'desktop' or policy.safe_mode or policy.ignore_user_config:
        return None
    row = claim.store.admissions.get(admission_id=claim.admission)
    owner = live.source.user_id
    if (type(owner) is not str or not 0 < len(owner) <= 512 or row is None or row.status != 'started'
            or row.target_session_id != session or row.request_id != claim.request or row.principal_id != owner
            or row.owner_epoch != claim.epoch or row.generation != claim.generation
            or not _desktop_payload(row.payload)
            or (row.payload.get('display_v1') or {}).get('kind') == 'hidden'):
        return None
    with live.event_stream.lock:
        peers = tuple(live.subscribers.values())
        if (not peers or any(p.subject != owner or Path(p.profile_id) != home for p in peers)
                or not any({'session:approve','session:submit'} <= p.capabilities for p in peers)):
            return None
    return owner


def _receipt(family, op, result):
    if op in NON_WRITES:
        return result
    # Mutation receipts never send back an entire page, stance history or other private text.
    fields = {'notes': ('page','version','start','end','source'),
              'studio': ('work','revision','parent_revision','status','source','origin'),
              'stance': ('stance_id','revision','status','source')}[family]
    return {k:result[k] for k in fields if k in result}


def register(ctx, base, receipt=None):
    from tools.registry import no_cache_check_fn, _note_verdict_expiry
    from approval.context import _approval_session_id, _approval_turn_id, _approval_tool_call_id
    from gateway.session_context import _SESSION_TURN_EVENT
    from .host_v1 import bound_claim
    from hermes_cli.plugin_session import _in_delegated_child
    lock, admissions = Lock(), OrderedDict()

    def pre(**values):
        try:
            flags = _switches(base)
            if not any(flags.get(k) for k in OPS):
                return {}
            if (values.get('platform') not in ('local','desktop') or _in_delegated_child() or not trusted_turn(
                    values, home=base.home, active_home=base.active_home(), profile=base.profile,
                    active_profile=base.active_profile(), human_viewer=source_matches(values,_native_source_snapshot()))):
                return {}
            event = _SESSION_TURN_EVENT.get()
            key = (values['session_id'],values['turn_id'])
            admitted = bound_claim(base.home,values['session_id'])
            if admitted is None or not _private_owner(admitted, base.home, values['session_id']):
                return {}
            with lock:
                admissions.setdefault(key,(event.message_id,monotonic(),set(),admitted))
                while len(admissions)>128:
                    admissions.popitem(last=False)
        except Exception:
            pass
        return {}

    def post(**values):
        with lock:
            admissions.pop((values.get('session_id'),values.get('turn_id')),None)
        return {}

    def install(family):
        @no_cache_check_fn
        def available():
            _note_verdict_expiry(0.0)
            try:
                return _switches(base).get(family) is True
            except (OSError,ValueError,TypeError,RuntimeError):
                return False

        def handle(args, *, session_id=None, **unused):
            writing = dispatched = False
            try:
                if (type(args) is not dict or not {'op','payload'} <= args.keys() <= {'op','payload','operation_id'}
                        or args['op'] not in OPS[family] or type(args['payload']) is not dict or 'state_dir' in args['payload']):
                    return INVALID
                action, payload = args['op'], args['payload']
                writing = action not in NON_WRITES
                denied = NOT_DISPATCHED if writing else DENIED
                if not writing and 'operation_id' in args:
                    return INVALID
                session,turn,call = _approval_session_id.get(),_approval_turn_id.get(),_approval_tool_call_id.get()
                if (not available() or session_id != session or not _native_correlation_valid(session,turn,call)
                        or _in_delegated_child() or not source_matches(dict(session_id=session,turn_id=turn),_native_source_snapshot())):
                    return denied
                claim = bound_claim(base.home,session)
                if claim is None or not (owner := _private_owner(claim,base.home,session)):
                    return denied
                with lock:
                    ticket = admissions.get((session,turn))
                    if (not ticket or not ticket[3].permits() or ticket[0] != claim.admission or monotonic()-ticket[1]>1800
                            or call in ticket[2] or len(ticket[2])>=256):
                        return denied
                    ticket[2].add(call)
                def current():
                    with lock:
                        if admissions.get((session,turn)) is not ticket or monotonic()-ticket[1]>1800:
                            return False
                    return (available() and claim.permits(executing=True,blocking=False)
                            and _private_owner(claim,base.home,session) == owner and _origin_permits(claim))
                from .openchoice_actions import PrivateReadNotFound, dispatch
                state = private_state(base.home,owner)
                op = family+'.'+action
                options = {}
                replay_conflicts = ()  # Ordinary reads do not load the receipt adapter.
                if writing or action in ('begin','receipt'):
                    from .openchoice_receipts import Intent, IntentConflict, operation_id, valid_id
                    replay_conflicts = (IntentConflict,)
                    if action == 'begin':
                        if payload: return INVALID
                    elif action == 'receipt':
                        keyed = 'operation_id' in payload
                        if keyed and not valid_id(payload['operation_id'],state.name,family):
                            return INVALID
                        if set(payload) == {'operation_id'}:
                            payload = {'key':payload['operation_id'], 'id_only':True}
                        elif (set(payload) in ({'op','payload'}, {'operation_id','op','payload'})
                              and payload['op'] in OPS[family] and payload['op'] not in NON_WRITES
                              and type(payload['payload']) is dict):
                            plan = Intent(family+'.'+payload['op'],payload['payload'],payload.get('operation_id'))
                            payload = {'key':plan.key}
                            if keyed:
                                options['intent'] = plan
                        else: return INVALID
                    else:
                        if 'operation_id' in args and not valid_id(args['operation_id'],state.name,family):
                            return INVALID
                        # Bind precisely the same JSON snapshot that reaches the store.
                        payload = json.loads(json.dumps(payload, allow_nan=False))
                        options['intent'] = Intent(op,payload,args.get('operation_id'),permits=current)
                if not current():
                    return denied
                dispatched = True
                try:
                    if action == 'begin':
                        result = {'operation_id':operation_id(state.name,family)}
                    else:
                        result = dispatch(op,payload,state_dir=state,**options)
                except replay_conflicts:
                    answer = CONFLICT
                except PrivateReadNotFound:
                    if action != 'read' or family not in READ_NOT_FOUND:
                        raise
                    answer = json.dumps({'ok':False,'error':READ_NOT_FOUND[family]})
                else:
                    answer = json.dumps({'ok':True,'result':_receipt(family,action,result)},ensure_ascii=False)
                if not current():
                    return WITHHELD if writing else DENIED
                if receipt and action not in ("begin","list","receipt") and json.loads(answer).get("ok") is True:
                    try:
                        if family in ("notes","studio"):
                            from .source_integrity import fingerprint
                            if writing:
                                intent = options["intent"]
                                if intent.replayed:
                                    return answer
                                digest = intent.source_digest
                            else:
                                digest = fingerprint(result["text" if family=="notes" else "body"])
                            receipt(session,turn,op,_receipt(family,action,result),source_digest=digest)
                        else:
                            receipt(session,turn,op,_receipt(family,action,result))
                    except Exception:
                        pass  # Never change an acknowledged workbook receipt.
                return answer
            except Exception:
                # Even commit() or serialization may fail after the real effect. No
                # exception text, operation key, target or result escapes this path.
                if writing:
                    return WITHHELD if dispatched else NOT_DISPATCHED
                return '{"ok":false,"error":"openchoice_unavailable_or_conflict"}'
        name = 'openchoice_'+family
        schema = dict(name=name,description=HELP[family]+RECOVERY,parameters=dict(type='object',additionalProperties=False,
            required=['op','payload'],properties={'op':{'type':'string','enum':list(OPS[family])},
            'operation_id':{'type':'string','description':'Reuse the original begin ID only for the same logical write.'},
            'payload':{'type':'object','description':HELP[family]}}))
        ctx.register_tool(name=name,toolset='evolution',schema=schema,handler=handle,check_fn=available)
    ctx.register_hook('pre_llm_call',pre)
    ctx.register_hook('post_llm_call',post)
    for family in OPS:
        install(family)
