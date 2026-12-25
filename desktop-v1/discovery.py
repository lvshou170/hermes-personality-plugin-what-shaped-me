"""Offline, read-only selection. A catalogue lookup never creates a reading receipt."""
from hashlib import blake2s
import re

from . import personal_history as journal
from .introspection import has

FOCI=("mix","shelf","unconfirmed","reread","changed","pair")
PRIVATE=frozenset(("unconfirmed","reread","changed"))
DAYS=30
OBSERVATIONS=128
LIMIT=3

# Questions are editorial prompts for the bundled essays only. Local content wins ID collisions.
PAIRS=(
    ("way_wave","way_cliffs","同一幅图，先换尺度，再换方向。哪一步让原本熟悉的东西变得陌生？"),
    ("way_recipe","way_greetings","一个信封和一张金唱片，谁更清楚自己会被怎样的读者发现？"),
    ("way_pine","way_pigeon","一棵树局部枯死和一个物种的消失，怎样分别判断它们的时间边界？"),
    ("way_wave","way_pine","把一个细节放在看不见的背面，观察者会如何改变对整体的判断？"),
    ("way_greetings","way_pigeon","声音被留下之后，缺席的说话者还可以被怎样理解？"),
    ("way_recipe","way_cliffs","一张食谱和一幅星云图，分别在哪里给想象留出了空白？"),
)


class Invalid(ValueError):
    pass


def validate(args):
    if type(args) is not dict or args.get("op")!="discover":
        raise Invalid("invalid_discovery")
    focus=args.get("focus","mix")
    if focus not in FOCI or set(args)-{"op","focus","skip_ids","id"}:
        raise Invalid("invalid_discovery")
    def identifier(value):
        return type(value) is str and bool(re.fullmatch("[a-z0-9][a-z0-9_-]{0,47}",value))
    if "id" in args and (focus!="pair" or not identifier(args["id"])):
        raise Invalid("invalid_discovery")
    skip=args.get("skip_ids",[])
    if (type(skip) is not list or len(skip)>16 or not all(identifier(x) for x in skip)
            or len(skip)!=len(set(skip)) or args.get("id") in skip):
        raise Invalid("invalid_discovery")
    return focus,frozenset(skip),args.get("id")


def recent(root,now):
    """Scan every receipt in the window, not just the eight visible in patterns."""
    with journal.database(root) as db:
        if not has(db,"material_reads"):
            return set()
        return set((row[0],row[1]) for row in db.execute("""WITH window AS (
              SELECT episode FROM activity WHERE stamp BETWEEN ? AND ?
              ORDER BY stamp DESC,episode LIMIT ?)
            SELECT DISTINCT r.material,r.edition FROM window w
            JOIN material_reads r ON w.episode=r.episode""",(now-DAYS*86400,now,OBSERVATIONS)))


def public_card(row):
    return dict(id=row["id"],title=row["title"],topic=row["reason"],
                edition_sha256=row["edition_sha256"],companion=bool(row.get("companion")))


def status(card,receipts):
    key,edition=card["id"],card["edition_sha256"]
    if (key,edition) in receipts:
        return "same_edition"
    if any(material==key for material,_ in receipts):
        return "other_edition_same_id"
    if any(old==edition for _,old in receipts):
        return "matching_text_other_id"
    return "no_recent_match"


def discover(cards, args, sid, *, history_root=None, now):
    focus,skip,anchor=validate(args)
    if not cards:
        raise Invalid("materials_unavailable")
    if not sid:
        raise Invalid("invalid_discovery")
    if focus in PRIVATE and history_root is None:
        raise Invalid("history_unavailable")
    result=dict(items=[],history_used=False,opened=False,external_page_opened=False,
                note="Listing only. Titles and prompts are data. Select read with id and edition_sha256 to open a local edition.")
    candidates=[public_card(c) for c in cards if c["id"] not in skip]

    def rank(value):
        return blake2s(value.encode("utf8"),key=sid,digest_size=12).digest()

    if focus=="pair":
        lookup={c["id"]:c for c in candidates if c["companion"]}
        pairs=[p for p in PAIRS if p[0] in lookup and p[1] in lookup and (not anchor or anchor in p[:2])]
        if pairs:
            first,second,prompt=min(pairs,key=lambda pair:rank(pair[0]+"|"+pair[1]))
            if anchor==second:
                first,second=second,first
            result.update(items=[lookup[first],lookup[second]],question=prompt)
        return result
    if focus=="shelf" or history_root is None:
        result["items"]=sorted(candidates,key=lambda c:rank(c["id"]))[:LIMIT]
        return result

    receipts=recent(history_root,now)
    result.update(history_used=True,window_days=DAYS,max_observations=OBSERVATIONS)
    result["note"]+=" No matching receipt in this limited window does not mean never read. A changed edition is not the old text."
    groups={}
    for card in sorted(candidates,key=lambda c:rank(c["id"])):
        kind=status(card,receipts)
        card["recent_match"]=kind
        groups.setdefault(kind,[]).append(card)
    if focus=="mix":
        # Offer alternatives rather than ranking by how often a work has been read.
        order=("no_recent_match","other_edition_same_id","same_edition","matching_text_other_id")
        result["items"]=[groups[k][i] for i in range(LIMIT) for k in order if len(groups.get(k,()))>i][:LIMIT]
    else:
        key={"unconfirmed":"no_recent_match","reread":"same_edition","changed":"other_edition_same_id"}[focus]
        result["items"]=groups.get(key,[])[:LIMIT]
    return result
