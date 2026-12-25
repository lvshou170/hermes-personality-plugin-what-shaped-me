"""Private, owner/family-local logical intents. A receipt is not an authorization."""
from hashlib import sha256
import json
import re
import secrets


FIELDS = {'notes': ('page','version','start','end','source'),
          'studio': ('work','revision','parent_revision','status','source','origin'),
          'stance': ('stance_id','revision','status','source')}


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=True, sort_keys=True, allow_nan=False,
                             separators=(',', ':')).encode('ascii')).hexdigest()


def operation_id(scope, family, nonce=None):
    nonce = nonce or secrets.token_hex(16)
    return nonce + '.' + digest(['private-id-v1',scope,family,nonce])


def valid_id(value, scope, family):
    return (type(value) is str and re.fullmatch(r'[0-9a-f]{32}\.[0-9a-f]{64}',value)
            and value == operation_id(scope,family,value[:32]))


class IntentConflict(ValueError):
    """This key is already bound to a different canonical write."""


class Intent:
    def __init__(self, op, payload, operation_id=None, *, permits=None):
        self.permits = permits
        self.source_digest = None
        self.replayed = False
        self.family = op.split('.')[0]
        self.binding = digest(['private-write-v1', op, payload])
        self.key = operation_id or self.binding

    def check(self):
        if self.permits is not None and not self.permits():
            raise PermissionError('private authorization expired')

    def summarize(self, result):
        if self.family == 'notes':
            result = dict(result, source='private_notes')
        return {k: result[k] for k in FIELDS[self.family] if k in result}

    def observe_body(self, text):
        # Kept in this call only. Receipt lookups and replays never mint a new observation.
        from .source_integrity import fingerprint
        self.source_digest = fingerprint(text)

    def replay(self, row):
        binding, receipt = row
        if binding != self.binding:
            raise IntentConflict()
        self.replayed = True
        self.source_digest = None
        return self.summarize(receipt)

    def sql(self, db, apply):
        self.check()
        if not db.in_transaction:
            raise RuntimeError('private writer transaction required')
        db.execute('CREATE TABLE IF NOT EXISTS openchoice_receipts_v1 (key TEXT PRIMARY KEY, binding TEXT NOT NULL, receipt TEXT NOT NULL) WITHOUT ROWID')
        row = db.execute('SELECT binding, receipt FROM openchoice_receipts_v1 WHERE key=?', (self.key,)).fetchone()
        if row:
            return self.replay((row[0],json.loads(row[1])))
        written = apply(db)
        result = self.summarize(written)
        if self.family == "notes":
            # For annotation, written["text"] is a comment. Capture the page inside this transaction.
            row = db.execute("SELECT text FROM pages WHERE page=? AND version=?",
                             (result["page"], result["version"])).fetchone()
            if row is not None:
                self.observe_body(row[0])
        db.execute('INSERT INTO openchoice_receipts_v1 VALUES (?,?,?)', (self.key,self.binding,json.dumps(result)))
        self.check()
        return result
