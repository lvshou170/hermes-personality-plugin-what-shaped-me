"""Attribution of observed actions, not a classifier of anyone's motives."""
from dataclasses import dataclass
import re
from . import choice_languages

UNKNOWN = "unknown"
USER = "user_directed"
OPEN = "open_invitation"
INCIDENTAL = "no_observed_direction"
PLUGIN = "plugin_prompt"
SUGGESTED = "system_suggested"
FREE = (OPEN, INCIDENTAL)
LABELS = (*FREE, UNKNOWN, USER, PLUGIN, SUGGESTED)


@dataclass(frozen=True)
class Choice:
    trigger: str = UNKNOWN
    topic: str = UNKNOWN
    methods: frozenset = frozenset()

    def method(self, code):
        if code=="read_material" and self.topic==SUGGESTED:
            return SUGGESTED
        if code in self.methods:
            return USER
        if self.trigger == UNKNOWN:
            return UNKNOWN
        return OPEN if self.trigger == "invitation" else INCIDENTAL


# Only task-related signals affect counting. An unrelated request is not an
# instruction to use every tool. A suggestion is evidence of influence, not a veto.
_ACTION = {
    "read_material": re.compile(r"阅读|选读|(?:读读|看看)(?:这|那|第|文章|材料|资料|《)|(?:请|想让|要|帮|给|让)?你(?:先|去|再|来|必须|帮我)?读(?!不)|[读看](?:一?[篇本]|点|下|一下|这|那|材料|文章|书|资料)|去读|^读|先读|重读|浏览|读\s*\S{1,32}(?:文章|资料)|\bread\b|\bbrowse\b",re.I),
    "read_notes": re.compile(r"(?:翻|读|看|开|查|找|回顾).{0,16}(?:手记|笔记|日记)|\b(?:notes?|journal)\b",re.I),
    "open_draft": re.compile(r"(?:翻|读|看|开|查|找|回顾).{0,16}(?:草稿|原稿|底稿)|\bdraft\b",re.I),
    "check_work": re.compile(r"验收|核验|检验|跑测|测试|复验|检查|验证|自检|校验|\b(?:check|verify|run tests?|test|pytest)\b",re.I),
}
_INVITE = re.compile(r"自[己由]|随你|随意|任你|由你|你[来挑选定]|去探索|去逛|散步|有兴趣|想[做看读选挑]|[挑选].{0,6}都行|you (?:choose|decide|pick)|your choice|freely",re.I)
_TARGET = re.compile(r"指定|点题|推荐|就这|这[一篇本份个条]|那[一篇本份个条]|第.{1,4}[篇本份个条]|"
                     r"围绕|关于|研究一下|以.{1,24}为题|限定|只能|必须|只[看读选]|按我|照我|"
                     r"https?://|《|[“「『]|(?:read|browse|open)\s+(?:the|this|that)\b|recommend",re.I)
_CARRY = re.compile(r"^(?:继续(?:吧|一下)?|还是那个|同上|再来|照旧|按刚才的|same again|continue)[。！!. ]*$",re.I)
_BARE_READ = re.compile(r"(?:读|阅读|去看|探索|研究|了解|看看)\s*(?!一?[点篇本下]|看|书|些|几|什么|任意|随|你|自己|材料|文章|资料|吧|都行|由你)[\w\u3400-\u9fff]{2,}",re.I)


def from_turn(payload, current, history=(), readings=(), suggested=False):
    """Read host input transiently. No model-provided attribution or stored text."""
    text = payload.get("text") if isinstance(payload,dict) else None
    if (type(text) is not str or not text.strip() or len(text)>131072 or current!=text
            or payload.get("attachments_v1") or not isinstance(history,(tuple,list))):
        return Choice()
    text = text.strip()
    if _CARRY.fullmatch(text) or choice_languages.CARRY.fullmatch(text):
        return Choice()
    invited = bool(_INVITE.search(text))
    directed = bool(_TARGET.search(text) or _BARE_READ.search(choice_languages.bare_subject(text)))
    lower = text.casefold()
    for card in readings:
        if any(str(card.get(k) or "").strip().casefold() in lower for k in ("id","title") if card.get(k)):
            directed = True
    methods = frozenset(code for code,rule in _ACTION.items() if rule.search(text))
    invited,directed,methods=choice_languages.extend(text,invited,directed,methods)
    if invited and not directed and re.search(r"要不要|自行决定是否|也可以不[读看选做]|whether",text,re.I):
        methods = frozenset()
    if directed and re.search(r"读|看(?:看|下|一眼)|[查翻]阅|\bread\b",text,re.I):
        methods = methods | {"read_material"}
    # A user selection in context can remain relevant when an implicit follow-up
    # reuses that very same material. A fresh explicit invitation can supersede it.
    if not invited and not directed:
        for item in history[-16:]:
            if not isinstance(item,dict) or item.get("role")!="user":
                continue
            prior = item.get("content")
            if type(prior) is not str or len(prior)>131072:
                return Choice()
            if any(str(c[k]).casefold() in prior.casefold() for c in readings for k in ("id","title") if c.get(k)):
                return Choice()
    trigger = "invitation" if invited else ("request" if directed or methods else "conversation")
    topic = USER if directed else (SUGGESTED if suggested else (OPEN if invited else INCIDENTAL))
    return Choice(trigger,topic,methods)


def initialize(db, write):
    # Legacy databases stay byte-identical on read. Old entries are never upgraded.
    tables = {
        "choice_origins_v1": "episode BLOB PRIMARY KEY, trigger TEXT, topic_origin TEXT, method_origin TEXT",
        "verified_trials_v1": "id TEXT, cycle INTEGER, PRIMARY KEY(id,cycle)",
    }
    for name, columns in tables.items():
        if write:
            db.execute(f"CREATE TABLE IF NOT EXISTS {name}({columns})")
        elif not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(name,)).fetchone():
            db.execute(f"CREATE TEMP TABLE {name}({columns})")


def save(db, episode, choice, offer, entry, cycle):
    row = db.execute("SELECT method FROM practice_v1 WHERE id=? AND cycle=?",
                     (entry["id"],cycle)).fetchone()
    code = entry.get("practice") or (row[0] if row else None)
    method = choice.method(code) if code else UNKNOWN
    topic = choice.topic
    if offer:
        if offer.method == code and method in FREE:
            method = PLUGIN
        if topic in FREE:
            topic = PLUGIN
    db.execute("INSERT INTO choice_origins_v1 VALUES(?,?,?,?)",(episode,choice.trigger,topic,method))
