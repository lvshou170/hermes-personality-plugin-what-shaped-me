"""Bounded JSON input with unique keys."""
import json
def unique(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs): raise ValueError('ambiguous_object')
    return obj


def decode(raw, limit):
    if type(raw) is not str or len(raw)>limit: return None
    return json.loads(raw,object_pairs_hook=unique)
