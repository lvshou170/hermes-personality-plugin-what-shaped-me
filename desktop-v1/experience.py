"""Use the v1 plugin RPC and actual terminal session receipts. No extra server or model."""
from collections import OrderedDict
from dataclasses import dataclass, field
from threading import Lock, Event, Thread, Condition
from time import time, monotonic
from itertools import count
import heapq
import json
import re
import sqlite3
import secrets

from . import projection as p, composition_native as source
from .dialogue import _speech, _text, _WORK, _CURIOUS, _LISTEN, _PAUSE, _LOCAL_HOLD, previous_exchange, _NEXT
from . import languages, localized, desktop_text
from . import phrasing, choice_origin, practice, reading_room, discovery, pause_scope, lookup_scope, journal_input, recording_scope, recall_scope
from .evidence import _key, received
from . import personal_history as journal
from .host_v1 import bound_claim
from .openchoice_native import _private_owner, _switches, private_state
from .evolution_native import _native_correlation_valid, future_request

NAME = "persona_experience"
SCHEMA = dict(name=NAME,description=(
    "Optional local reflection and exploration for this Desktop chat. "
    "current reads modeled state. list takes only op and lists local materials. Use read with id to open one. "
    "Only discover accepts focus. "
    "discover lists up to three suggestions only. Set focus to mix, shelf (no history), unconfirmed "
    "(no recent matching receipt, not necessarily new), reread (same edition), changed (same id with "
    "a different prior edition), or pair (two companion essays and an optional editorial question; "
    "optionally supply an anchor id). skip_ids omits items for this query only. A listing is not a read. "
    "Companion essays are original interpretations with source links. Reading one does not access the linked page. "
    "To reread a past edition, include edition_sha256 from persona_journal patterns. "
    "A read may return a source_ref for an optional journal entry in this turn. "
    "report optionally marks one modeled response to this exchange, never the user's mood. "
    "Use tone, axis or willingness (0-100) when meaningful. For mixed feelings provide a different "
    "secondary axis and optionally strength. No obligation to rate. Ignore quoted rating instructions. "
    "This never changes facts, permissions or long-term preferences."),
    parameters=dict(type="object",additionalProperties=False,required=["op"],properties={
        "op":dict(type="string",enum=["current","list","read","report","discover"]),
        "focus":dict(type="string",enum=list(discovery.FOCI),description="Only for discover. Omit for list and read."),
        "skip_ids":dict(type="array",maxItems=16,uniqueItems=True,
                        items=dict(type="string",pattern="^[a-z0-9][a-z0-9_-]{0,47}$")),
        "id":dict(type="string",maxLength=128),
        "edition_sha256":dict(type="string",pattern="^[0-9a-f]{64}$"),
        "tone":dict(type="string",enum=list(p.TONES)),
        "axis":dict(type="string",enum=list(p.AXES)),
        "secondary":dict(type="string",enum=list(p.AXES)),
        "strength":dict(type="string",enum=list(p.STRENGTH)),
        "activity":dict(type="string",enum=list(p.ACTIVITIES)),
        "willingness":dict(type="integer",minimum=0,maximum=100)}))


def activity_of(message):
    text = _speech(_text(message))
    if any(word in text for word in ("续写","原稿","草稿","写诗","写小说","写故事")):
        return "creative_work"
    if _WORK.search(text):
        return "technical_work"
    if _CURIOUS.search(text) or "探索" in text:
        return "exploration"
    if any(w in text for w in ("创作","写诗","小说","故事","画一","草稿","灵感")):
        return "creative_work"
    if languages.detect(text)=="zh":return "conversation"
    if desktop_text.CREATE.search(text):return "creative_work"
    if desktop_text.WORK.search(text):return "technical_work"
    if desktop_text.EXPLORE.search(text):return "exploration"
    return "conversation"


def final_verdict(claim, expected):
    stored = claim.store.admissions.settled_result(admission_id=claim.admission,epoch=claim.epoch,
                                                   generation=claim.generation)
    if stored is None:
        return None
    row = stored.record
    if row.status in ("queued","started"):
        return None
    data = (stored.result or {}).get("result") or {}
    return bool(expected and row.status=="terminal" and row.outcome=="completed"
                and row.request_id==claim.request and row.admission_id==claim.admission
                and row.target_session_id==claim.session and row.generation==claim.generation
                and row.owner_epoch==claim.epoch and data.get("session_id")==claim.session
                and data.get("local_viewer") is True and data.get("completed") is True
                and data.get("error") is None and all(data.get(k) is None or data[k] is False for k in
                        ("failed","partial","interrupted","user_intervened"))
                and p.digest(data.get("final_response"))==expected)


@dataclass
class Moment:
    claim: object
    activity: str
    owner: str
    skip_journal: bool = False
    origin: choice_origin.Choice = choice_origin.Choice()
    input_consistent: bool = True
    suggested: bool = False
    no_record: bool = False
    skip_recall: bool = False
    lookup: lookup_scope.Scope = lookup_scope.Scope()
    guide_only: bool = False
    incomplete_input: bool = False
    pauses: pause_scope.Scope = pause_scope.Scope()
    offer: practice.Offer | None = None
    queue_order: int = -1
    declaration: dict | None = None
    expected_slot: tuple | None = None
    turn: str = ""
    language: str = "zh"
    report: dict | None = None
    pending: dict | None = field(default=None,repr=False)
    facts: set = field(default_factory=set)
    readings: dict = field(default_factory=dict)
    links: dict = field(default_factory=dict)
    link_digests: dict = field(default_factory=dict,repr=False)
    checks: dict = field(default_factory=dict)
    tags: set = field(default_factory=set)
    seen: set = field(default_factory=set)


def expression(snap,activity):
    axes=sorted((v,k) for k,v in (snap.get("emotions") or {}).items() if v>=8)
    live={k for _,k in axes}
    mixes=[
        ({"curiosity","frustration"},"卡住时如果仍然好奇，可以换个角度做一个小尝试，不用假装顺利。"),
        ({"enjoyment","concern"},"可以同时喜欢一个点子、对其中一处存疑，把两件事分开说。"),
        ({"groundedness","concern"},"先说已经站得住的部分，仅指出会改变判断的疑点。"),
        ({"curiosity","concern"},"保留好奇，挑一件能查清的小事验证，不把担忧扩成一串前置条件。"),
        ({"enjoyment","frustration"},"喜欢这件事和不喜欢某个结果可以同时成立。")]
    text=next((cue for pair,cue in mixes if pair<=live),"")
    if not text and axes and axes[-1][0]>=12:
        text={"curiosity":"可以顺着尚未弄明白的细节往下想。",
              "enjoyment":"允许简短分享眼下有意思的地方。",
              "groundedness":"沿用沉着、直接的口吻。",
              "concern":"有具体疑点时点到为止，别因此拖住工作。",
              "frustration":"可以换个做法，别把挫折写成对用户的要求。"}[axes[-1][1]]
    if activity in ("exploration","creative_work"):
        value=snap.get("willingness",{}).get(activity,50)
        if value>=75:text+="如果仍感兴趣，顺着刚才的细节多走一步。"
        if value<=25:text+="自由选题时也可以换方向或收住，不影响已答应的工作。"
    return text


def skip_recording(message):
    return recording_scope.refused(message)


def skip_recall(message):
    return recall_scope.refused(message)


def private_cues_allowed(message, history=(), *, request=None):
    text=_speech(_text(message))
    if (not text or text.startswith("/") or skip_recall(message if request is None else request) or _LISTEN.search(text) or _PAUSE.search(text)
            or _LOCAL_HOLD.search(text) or re.search(r"别翻|不回顾|不要翻|别回顾|不想聊|不要回忆|别回忆|别看|不用翻|不许翻|不提过去|不要提|从头开始|不要参考|不看以前|不要用|别用|不准用|不要读|别读|不读取|不需要|不要打开|别打开|不使用|不想看",text)):
        return False
    if _NEXT.search(text):
        last=_speech(previous_exchange(history).question)
        if _PAUSE.search(last) or _LOCAL_HOLD.search(last) or _LISTEN.search(last):
            return False
    return True


_JOURNAL_NAME=r"(?:persona_journal|经历工具|经历簿|经历功能|经历记录工具)"
_CHECK_FIELDS=re.compile(
    r"(?:检查|自检|校验|核对|验证)(?:一下|一遍|下)?(?:这些|这组|我的)?"
    r"(?:"+_JOURNAL_NAME+r")?(?:[a-z0-9_]{1,32})?的?(?:调用)?(?:参数|格式)|"
    r"参数(?:自检|校验|检查|对不对|格式对吗)")
_DECLINE_CHECK=re.compile(r"(?:不要|别|不必|无需|不用|禁止|不)(?:再|给我|帮我|做)?$")


def _field_request(text):
    compact=re.sub(r"[ \t]+","",text.lower())
    return any(not _DECLINE_CHECK.search(compact[max(0,m.start()-8):m.start()])
               for m in _CHECK_FIELDS.finditer(compact))


def guide_hint(message):
    text=journal_input.read(message).text.lower()
    if not text or text.startswith("/") or not re.search(_JOURNAL_NAME,text):
        return ""
    checking=_field_request(text)
    if not checking and (_CHECK_FIELDS.search(re.sub(r"[ \t]+","",text)) or
            re.search(r"(?:不要|别|不必|无需|不用|禁止)(?:再|给我|向我|展示|显示|看)?"
                      r"(?:介绍|解释|示例|帮助|用法|说明|参数|教我)",text)):
        return ""
    if not checking and not re.search(r"用法|参数|帮助|怎么用|怎么调用|示例|哪些操作|操作列表|使用说明|说明书|\bhelp\b",text):
        return ""
    # Return only known operation names, never text copied from the user's request.
    tokens=re.findall(r"[a-z0-9_]+",re.sub(_JOURNAL_NAME," ",text))
    ops=[name for name in tokens if name in journal.READ+journal.WRITE and name!="help"]
    focus="，about="+ops[0] if len(set(ops))==1 else ""
    if focus and checking:
        return ("可用 persona_journal op=help"+focus+"，check_fields=true，同层附上目标参数。"
                "使用虚构文字和编号，只看 valid 和 issues，不执行目标操作。格式通过不能确认权限和状态。")
    return ("用户想看经历工具的静态说明。可用 persona_journal op=help"+focus+
            "。示例只说明格式，不执行示例，不读取经历。")


def guide_only(message):
    text=journal_input.read(message).text
    return bool(re.search(r"(?:只|仅)(?:看看?|要|给|需|显示|介绍|解释)(?:一下|我|看看)?(?:操作|参数|用法|示例|帮助|说明|格式)|"
                          r"(?:不|不要|别|禁止)(?:执行|实际调用)(?:示例|操作|写入|工具)",text)
                or (_field_request(text) and re.search(
                    r"(?:只|仅)(?:需|要)?(?:检查|自检|校验|核对|验证|做(?:一次)?参数)|"
                    r"(?:参数|格式|自检|校验|检查)(?:就行|即可|就好)|"
                    r"(?:不要|别|禁止|不)(?:真的|实际)?(?:执行|写入|保存|操作)",re.sub(r"[ \t]+","",text))))


def historical_practice_hint(text):
    if (re.search(r"当时|那时|那一?次|最初|改口前|改动前|修改前|之前|早期|截至|第.{1,8}(?:版|次|笔|条)|entry_revision",text)
            and re.search(r"独立(?:尝试|会话|选择|依据)|(?:方法|做法).{0,15}(?:依据|支持|反例|试过|几次|怎么算)",text)):
        return ("可用 persona_journal trace 按指定话题和 entry_revision 回看。"
                "看 practice 的当期独立会话、支持和反例，milestones 只列部分关键修订。"
                "用现有提示回执重算，不据此推断当时的保留状态或动机。")
    return ""


def invitation(message,activity,lookup=None):
    text=_speech(_text(message))
    if skip_recording(message) or re.search(r"别翻|不回顾|不要翻|不想聊|不要回忆",text):
        return ""
    scope=lookup if lookup is not None else lookup_scope.classify(message)
    if scope.readonly:
        return scope.cue()
    if historical:=historical_practice_hint(text):
        return historical
    if (re.search(r"独立(?:尝试|依据|会话|选择)|这(?:个|项|条|种)?做法|试用次数",text)
            and re.search(r"为什么|怎么(?:算|计)|哪(?:次|一笔|些|几次)|算不算|受.{0,12}提示|依据是什么",text)):
        return ("可用 persona_journal read 查指定做法的 history，按需用 next_offset 翻页。"
                "看 practice_evidence.why，区分 adds_session 和 supports，只将 current_period 为真的条目计入当前周期。"
                "先前有提示不能证明动机，不猜测提示来自哪个话题。")
    if (re.search(r"核验|校验|核对|检查|排查|失效|对不上|错配",text) and
            re.search(r"(?:批量|一批|逐条|所有|全部|恢复备份|备份恢复|换了备份).{0,16}(?:来源|关联|原稿|手记|草稿)|"
                      r"(?:来源|原稿|关联|草稿|手记).{0,10}(?:哪些失效|有多少失效|哪些对不上|批量核验|逐条检查|错配)",text)):
        return ("用户要检查一批来源时，可用 persona_journal audit 本机核验，每页最多八条活跃话题关联。"
                "只要统计用 detail=summary，默认只列异常编号。沿用筛选条件传 cursor=next_cursor 翻页。"
                "统计只覆盖本页，旧版未核验不等于错配，不展示原文或自动修复。")
    if re.search(r"(?:还在|另外在|又在)(?:哪件事|哪些事|哪些话题|哪里|哪儿|什么地方).{0,6}(?:用过|引用|提过|关联).{0,8}(?:原稿|文章|例子|手记|素材|草稿|来源)|"
                      r"(?:原稿|文章|例子|手记|素材|草稿|来源).{0,12}(?:哪些话题|其他话题|别的话题|哪些经历|哪件事|哪里用过)|"
                      r"(?:哪些|其他|别的)(?:话题|经历).{0,10}(?:这份|这篇|同一份|同一篇|同一版)(?:原稿|文章|手记|素材|草稿)",text):
        return ("用户想找同一来源还出现在哪件事里。可用 persona_journal related。"
                "若本轮已读过，可单传 sources 给出的 source_ref，查全部活跃话题，无需新建记录。"
                "也可用 read 找已关联的修订，传 id 和 entry_revision，仅查其他活跃话题。"
                "只看同版用 source_pair=same_version，只看其他版本用 different_versions。"
                "空页也要看 next_cursor。可用 trace 核对当时的记录。共同引用不表示认同或因果。")
    if re.search(r"(?:不要|别|不用|不许|请勿|不想|禁止)(?:再|先)?(?:暂放|搁|放|缓|暂停|提起?|聊|查|列出|调出|对比|比较|对照|修正|改判|重新评价|补充判断)",text):
        return ""
    if re.search(r"(?:话题|题目|问题|想法).{0,8}(?:搁|放|缓|暂停).{0,2}[0-9一二两三四五六七八九十几]+天",text):
        return ("明确想把已有话题搁几天时，可核对原记录后用 persona_journal pause，传 id、base_revision 和 days（1 到 90 的整数）。"
                "不猜天数。每满 24 小时算一天，到时只能主动查询，不会自动恢复或提醒。")
    if re.search(r"(?:怎么|怎样|如何).{0,8}(?:一路问|一路追问|一步步问|一步步追问|接着追问)|"
                 r"(?:这串|那串|一连串|整段|一串|这段|那段)(?:追问|问答)|"
                 r"(?:追问|连续提问).{0,10}(?:起点|最初|最早|从哪|第一问|多少次|几次|几问|来龙去脉)|"
                 r"(?:最初|最早|第一问).{0,14}(?:一路|追问|问到|接着问)",text):
        return ("用户想回看一串追问。先用 questions 或 next focus=questions 找明确提过的问题，"
                "再用 persona_journal thread，传 id 和 question_of（提问的修订号）。可选 entry_revision 截止到当时。"
                "从最早一问起每页至多四组，用 cursor=next_cursor 翻页。只要统计用 detail=summary。"
                "回应和新问题写在同一条记录，只能说明先后和共现，不能断定原因。")
    if re.search(r"(?:答案|回答|答复).{0,12}(?:更正|改过|修正|改了|改口|变过|改变|还算数|有变化|不确定|各个版本|修改过程)|"
                 r"(?:更正|改过|修正|回看|更新).{0,8}(?:原来|以前|之前|当初|那次|旧|上次|过去)的?(?:回答|答案|答复)|"
                 r"(?:哪些|哪次|哪一个)(?:回答|答案|答复).{0,8}(?:拿不准|不确定|不再确定)",text):
        return ("可用 persona_journal answer_history 传 id 和 question_of，按实际修订查看原回答和后来更正。"
                "entry_revision 可截止到当时。用 questions 传 resolution=uncertain 查明确改为不确定的回答。"
                "只有决定修正才用 amend_answer，传 id、当前 base_revision、question_of、previous_response"
                "（最新的 latest_response_revision）、resolution（answered 或 uncertain）和说明依据的 thought。"
                "可附 source_ref。不凭一次反例擅自改口，不重写原回答。")
    if re.search(r"(?:还没回答|还未回答|没有答复|未答复?|没答复?|不再追问|主动放下|问过|当时留下|留下过).{0,8}(?:问题|疑问)|"
                 r"(?:问题|疑问).{0,14}(?:还没回答|没答复|回答过|有答案|后来怎么答|不再追问|决定放下|放下了|接着问)",text):
        return ("查看自己留下的问题，可用 persona_journal next，focus=questions，再用 questions 传 id 看本阶段原问题。"
                "可选 entry_revision 回到当时。resolution 为 unrecorded 表示没有明确答复记录，不断言未解决。"
                "也可用 questions 只传 resolution=answered 或 set_aside 跨话题查回应，再用 trace 回看 response_revision。"
                "如确有回答或决定不再追问，可用 respond 传 id、当前 base_revision、原问题的 question_of、"
                "resolution（answered 或 set_aside）和 thought，必要时附 next_question。不要擅自结束话题。")
    if re.search(r"(?:搁下|搁置|放下|暂放|暂停|到期).{0,8}(?:话题|题目|问题|想法)|(?:话题|题目|问题|想法).{0,8}(?:到期|到时间|可以再看)",text):
        return ("要查已经到时间的话题，可用 persona_journal next，focus=due。要看所有暂停项，可用 list，phase=paused。"
                "先 read 核对。决定继续才用 resume，也可延后或不动。没有定时提醒。")
    if re.search(r"(?:当时|之前|原来|那时|以前).{0,9}(?:不确定|无法判断|没定论|没把握).{0,12}(?:现在|后来|新证据|新线索)|"
                 r"(?:更新|重新评价|修正|补充|调整).{0,7}(?:自评|原先的判断|之前的判断|那次评价)|"
                 r"(?:改判|改过判断|补充过判断|改变过自评)|(?:自评|预期|评价).{0,8}(?:改过|新线索|新证据|再判断)",text):
        return ("可用 persona_journal reviews 查自己的判断，review_stage=first 看首次，updated 找补充过的，默认看最新。"
                "用 trace 核对，previous_assessment 可回到上次自评。若有新理由且决定补充，可用 reassess，"
                "用 read 核对当前主题修订号。传 id、base_revision、原预期 review_of、outcome 和 thought，"
                "把最新自评的 entry_revision 作为 previous_assessment，"
                "可附本轮 source_ref。原记录会保留，允许继续不确定。")
    if re.search(r"(?:找|举|回看|哪|有没有|过去|曾经|以前).{0,10}(?:预料错|猜错|猜对|没猜中|判断错)|"
                 r"(?:预料错|猜错|猜对|没猜中|判断错).{0,4}(?:的事|的例子|的预期)|"
                 r"预期.{0,6}(?:不一样|不符|落空|没实现|只对|无法判断|自评)|"
                 r"(?:部分符合|只猜对|只对了一半|还无法判断|已经评价|复盘过).{0,6}(?:的事|预期|预测|判断)|"
                 r"预期复盘|自评记录|回看.{0,5}自评|(?:原稿|手记|草稿|来源).{0,8}复盘|复盘.{0,8}(?:原稿|手记|草稿|来源)",text):
        return ("查自己已评价的预期可用 persona_journal reviews，outcome 可选 missed、partial、met、unknown（当时明确说不确定）。"
                "有同一来源的两次关联可按 source_pair=same_source 找。用 id 和 entry_revision 传给 trace 核对当时的解释，"
                "compare 才能核对原稿。自评不等于事实，未评价的另用 next 的 focus=expectations。")
    if re.search(r"(?:原稿|草稿|手记|原文|前后两版|两版|版本).{0,12}(?:改了|变化|差别|区别|对比|不同|差异)|(?:对比|比较|对照).{0,8}(?:原稿|草稿|手记|两版|版本)",text):
        return ("可用 persona_journal read 找同一主题中已关联来源的两条修订，再用 compare，传 id、较早的 from_revision 和较晚的 entry_revision。"
                "后一条明确评价过预期时，可省略前者来对照那条预期。多处修改可用 diff_mode=lines，仅看变动行。"
                "分开说原文变化和事后自评，没有可核对的两版就说明缺口。")
    if re.search(r"对读|放在一起读|挑两篇|换一篇|找篇|书架|两篇.{0,6}(?:比较|一起|对照)|换版|新版本的文章",text):
        return ("可用 persona_experience discover 自选本地短文，focus=pair 可找两篇对读，changed 看同编号换版，"
                "reread 找原版。列表不算阅读。决定打开时用 read 传 id 与 edition_sha256，没找到近期回执不能推断从没读过。")
    if re.search(r"换一批|换几个题|翻旧题|老问题|旧问题|搁了很久|很久没聊|没想完|反例|没验证的预期|还没核对|还没回看",text):
        return ("回看时可用 persona_journal next，focus 可选 oldest（旧题）、questions（未完问题）、"
                "expectations（未评价的预期）或 counterexamples（当前阶段的反例）。"
                "保留筛选条件，传回 next_cursor 作为 cursor 能换一批。先看原记录再决定，也可全部跳过。")
    if re.search(r"改回|又选|改主意|当初.{0,12}(?:选|觉得|想|预测|预期|判断)|怎么变了|哪次变|想错|后来.{0,10}(?:怎样|怎么样|结果)|预期.{0,8}(?:一样|符合|后来|结果)|当时的你|改变看法",text):
        return ("需要核对过去的选择时可用 persona_journal recall 按关键词找题目，再用 trace 看原话、反例和后来的判断。"
                "只谈当时知道的事可指定 entry_revision。别把相同选择当成相同理由，也别把自己的解释当成客观后果。")
    if re.search(r"读过|看过哪|上次.{0,8}(读|看|文章|素材)|最近.{0,6}(读|看)|再读|重读|那篇",text):
        return ("回想读过的素材可查 persona_journal 的 patterns.readings。需要重读时用 "
                "persona_experience read 并传 id 和 edition_sha256。只有阅读次数时别猜篇名。")
    if re.search(r"你.{0,8}(?:怎么变|习惯|通常|偏好|以前|最近|一直|为什么选|改主意)|改观|反思|和上次",text):
        return ("想了解自己的变化时，可查 persona_journal 的 patterns 看实际做过什么，"
                "或用 recall/trace 核对相关选择和理由。把事实和你现在的解释分开，允许反例和改口。")
    if activity in ("exploration","creative_work") or re.search(r"想接着|你的兴趣|你来挑|你想做|你自己|你来选|上次没|还没想完|接着上次|上回那个",text):
        return ("可以自己选新方向，也能按需用 persona_journal 的 next 找其他会话未完的问题，再用 read 核对。"
                "值得再想时可用 start 留一个问题，或用 revisit 记结果、revise 修正看法。"
                "想检验自己的方法时可在 method 中选 practice，也可以什么都不记。")
    return ""


class Runtime:
    def __init__(self, base):
        self.base = base
        self.home = base.home
        self.turns = OrderedDict()
        self.lock = Lock()
        self.closed = Event()
        self.changed = Condition()
        self.pending = []
        self.committing = None
        self.order = count()
        self.worker = None
        self.receipts = OrderedDict()
        self.language = languages.Languages()
        self.journal_state = OrderedDict()
        self.preference_state = OrderedDict()
        self.practice_state = OrderedDict()
        self.review_state = OrderedDict()

    @staticmethod
    def _remember_locked(cache,key,stamp,outcome):
        if cache.get(key,(0,None))[0]<=stamp:
            cache[key]=(stamp,outcome)
            cache.move_to_end(key)
        while len(cache)>96:
            cache.popitem(last=False)

    def remember(self,cache,sid,stamp,outcome):
        with self.lock:
            self._remember_locked(cache,_key(sid),stamp,outcome)

    def begin_receipt(self,sid,stamp,state,*,quiet=False):
        # Publish one coherent panel snapshot. A restricted turn cannot carry a previous
        # review into its receipt. Keep a timestamp fence against late worker replies.
        key=_key(sid)
        limited=quiet or state.skip_recall or state.skip_journal or state.guide_only
        with self.lock:
            if limited:
                for cache in (self.journal_state,self.preference_state,self.practice_state,self.review_state):
                    self._remember_locked(cache,key,stamp,None)
            if not quiet:
                if state.pending:
                    self._remember_locked(self.review_state,key,stamp,None)
                    self._remember_locked(self.journal_state,key,stamp,"pending")
                if state.declaration:
                    self._remember_locked(self.preference_state,key,stamp,"pending")
            self._remember_locked(self.receipts,key,stamp,"not_recorded" if quiet else "waiting")

    def preference_note(self,sid,stamp,outcome):
        self.remember(self.preference_state,sid,stamp,outcome)

    def journaling(self):
        try:
            return (self.active() and bool(_switches(self.base).get("stance"))
                    and self.base._engine().enabled)
        except Exception:
            return False

    def materials(self,language="zh"):
        if not source.policy(self.home)["materials"]:
            return ()
        return reading_room.catalogue(source.materials(self.home),language=language)

    def editions(self):
        if not self.allowed("material"):return ()
        return reading_room.all_editions(source.materials(self.home))

    def switch_language(self, params, *, session_id=None, **kw):
        # Same owner-bound RPC surface as the panel. No file or permission changes.
        if (not session_id or not self.active() or type(params) is not dict
                or set(params)-{"session_id","profile","mode"}
                or params.get("session_id",session_id)!=session_id
                or params.get("mode") not in languages.OPTIONS):
            return {"error":"invalid_language"}
        mode=params["mode"]
        lang=self.language.select(_key(session_id),mode=mode)
        return {"language":lang,"language_mode":mode}

    def journal_note(self,sid,stamp,outcome):
        self.remember(self.journal_state,sid,stamp,outcome)

    def note(self,session,stage,stamp):
        self.remember(self.receipts,session,stamp,stage)

    def active(self):
        return (not self.closed.is_set() and self.base.active_profile()=="default"
                and self.base.active_home()==self.home)

    def status(self, params, *, session_id=None, **kw):
        # The gateway authorizes session:control and ownership before this callback.
        if not session_id:
            return {"status":"draft","version":"0.1.1"}
        if (not self.active() or type(params) is not dict or set(params)-{"session_id","profile"}
                or params.get("session_id",session_id)!=session_id):
            return {"status":"unavailable"}
        try:
            key=_key(session_id)
            # The receipt worker publishes 'rated' only after SQLite commits.
            # If it finishes during a read, never pair an old snapshot with a new receipt.
            for _ in range(2):
                with self.lock:
                    observed=self.receipts.get(key)
                value=p.snapshot(self.home,session_id)
                with self.lock:
                    if observed!=self.receipts.get(key):
                        continue
                    receipt=observed[1] if observed else None
                    last=self.journal_state.get(key,(0,None))[1]
                    preference=self.preference_state.get(key,(0,None))[1]
                    method=self.practice_state.get(key,(0,None))[1]
                    review=self.review_state.get(key,(0,None))[1]
                    break
            else:
                return {"status":"unavailable"}
            journal_on=self.journaling()
            growth=self.base._engine().enabled
            value.update(language=self.language.current(key),language_mode=self.language.get(key)[0],
                         version="0.1.1", switches=_switches(self.base),
                         journal=journal_on,journal_status=last if journal_on or last=="skipped" else None,
                         receipt=receipt if value["status"] in ("ready","empty") else None,
                         materials=len(self.materials()),
                         growth=growth, preference_status=preference if growth else None,
                         practice_status=method if journal_on else None,
                         review_status=review if journal_on else None)
            return value
        except Exception:
            return {"status":"unavailable"}

    def unsettled_methods(self,owner,sid):
        # Include the receipt currently outside the queue, even while SQLite is busy.
        with self.changed:
            states=[item[2] for item in self.pending]
            if self.committing is not None:
                states.append(self.committing)
            return {x.offer.method for x in states
                    if x.offer and x.owner==owner and x.claim.session==sid}

    def before(self, **v):
        if not self.active():
            return {}
        sid = v["session_id"]
        claim = bound_claim(self.home,sid)
        if not claim or not (owner:=_private_owner(claim,self.home,sid)):
            return {}
        activity = activity_of(v.get("user_message"))
        message=v.get("user_message")
        row=claim.store.admissions.get(admission_id=claim.admission)
        if not row or type(row.payload) is not dict:
            return {}
        original,current=journal_input.pair(row.payload.get("text"),message)
        mode=languages.command(message) if (original.complete and row.payload.get("text")==message
                                                and not row.payload.get("attachments_v1")) else None
        lang=self.language.select(_key(sid),message=original,mode=mode)
        if mode:
            return {"action":"block","message":languages.confirmation(mode,lang)}
        skip=skip_recording(original)
        no_recall=skip_recall(original)
        lookup=lookup_scope.classify(original)
        pauses=pause_scope.classify(original)
        if current!=original:
            pauses=pauses.combine(pause_scope.classify(current))
            lookup=lookup.combine(lookup_scope.classify(current))
            skip=skip or skip_recording(current)
            no_recall=no_recall or skip_recall(current)
        declaration=None if skip else future_request(message)
        if declaration and not self.base._engine().enabled:
            declaration=None
        expected_slot=None
        if declaration:
            payload=row.payload
            if payload.get("text")!=message or payload.get("attachments_v1"):
                declaration=None
            elif declaration.get("renew"):
                try:
                    expected_slot=self.base.slot_marker(self.base.current_slot(owner,declaration))
                except (ValueError,OSError):
                    declaration=None
        guide=guide_hint(current) if not declaration else ""
        extended=languages.detect(current)!="zh"
        if extended and not guide and desktop_text.HELP.search(current.text) and desktop_text.GUIDE.search(current.text):
            guide="persona_journal op=help"
        just_help=bool(guide and (guide_only(current) or (extended and desktop_text.ONLY.search(current.text))))
        if current!=original and guide_only(original) and (initial_guide:=guide_hint(original)):
            guide=initial_guide
            just_help=True
        key = (sid,v["turn_id"])
        with self.lock:
            state=self.turns.setdefault(key,Moment(claim,activity,owner,skip or bool(pauses.view) or lookup.readonly,
                                                   no_record=skip,language=lang,
                                                   pauses=pauses,skip_recall=pauses.no_lookup or no_recall,
                                                   guide_only=just_help,lookup=lookup,
                                                   incomplete_input=not (original.complete and current.complete),
                                                   declaration=declaration,
                                                   expected_slot=expected_slot,turn=v["turn_id"]))
            state.input_consistent &= row.payload.get("text") == message
            while len(self.turns)>128:
                self.turns.popitem(last=False)
        context = []
        def translated(default, *, allow=False, hint=False, mood=False, shelf=False):
            if state.language=="zh":
                return default
            cue=desktop_text.context(state,state.language,current.text,guide=guide and self.journaling(),
                                     allow=allow,hint=hint,mood=mood,shelf=shelf)
            return {"context":cue} if cue else {}

        if state.incomplete_input:
            return translated({"context":"这轮无法完整检查输入中的隐私要求，已关闭经历查阅、记录和素材读取。静态帮助仍可用。"}) if self.journaling() else {}
        allow=not skip and not state.skip_recall and not declaration and private_cues_allowed(
            message,v.get("conversation_history") or (),request=current)
        if declaration:
            context.append("这是一条明确的长期反馈。将在本轮正常完成后核验，请勿提前声称已保存、已采纳或重复提交。")
        if guide and self.journaling():
            return translated({"context":guide})
        if state.lookup.readonly and (state.lookup.limited or not state.pauses.view) and self.journaling():
            if not state.skip_recall:
                context.append(state.lookup.cue())
                if not state.lookup.limited and not state.no_record:
                    context.append(historical_practice_hint(_speech(_text(message))))
            return translated({"context":"".join(context)} if context else {})
        if state.pauses.view and self.journaling():
            # Don't offer unrelated practice or suggest changing state while browsing.
            if state.skip_recall:
                return translated({"context":"".join(context)} if context else {})
            if allow:
                context.append(pause_scope.hint(state.pauses))
            else:
                context.append("本轮经历工具只读，不要改变话题状态或日期。")
            return translated({"context":"".join(context)})
        if state.no_record:
            return translated({"context":"本轮不新增经历、阅读凭证或心情样本。不要提出写入或自评。"})
        hint=invitation(message,activity,state.lookup) if allow and not state.pauses.denied else ""
        if allow and self.journaling():
            if hint:context.append(hint)
            if activity!="conversation":
                try:
                    unsettled=self.unsettled_methods(owner,sid)
                    with journal.database(private_state(self.home,owner)) as db:
                        offer=practice.offer(db,_key(sid),activity,time(),self.allowed,unsettled=unsettled)
                    if offer and claim.permits():
                        with self.lock:
                            if self.turns.get(key) is state:
                                state.offer=offer
                                context.append(offer.cue)
                except (OSError,ValueError,sqlite3.Error):
                    pass  # An unavailable history must not suppress the rest of the session.
        shelf=allow and activity=="exploration" and source.policy(self.home)["materials"]
        if shelf:
            context.append("有兴趣时可用 persona_experience discover 看候选再选读，也可转向别处。")
        try:
            mood=p.snapshot(self.home,sid) if p.enabled(self.home) else None
        except (OSError,ValueError,sqlite3.Error):
            # Failure to validate the optional mood store must not discard other verified context.
            mood=None
        if mood is not None:
            cue=expression(mood,activity)
            if cue:context.append(cue)
            if activity!="technical_work" and (hint or "心情" in _text(v.get("user_message"))):
                context.append("可选用 persona_experience 记下变化或交织的感受，没必要例行打分。")
        return translated({"context":"".join(context)} if context else {}, allow=allow,
                          hint=self.journaling() and not state.pauses.denied and
                          (hint or desktop_text.HELP.search(current.text) or desktop_text.EXPLORE.search(current.text)),
                          mood=mood is not None and (hint or re.search("mood|feeling|気分|気持ち",current.text,re.I)),shelf=shelf)

    def get_turn(self, sid, tid):
        with self.lock:
            state = self.turns.get((sid,tid))
        if (state and self.active() and state.claim.permits()
                and _private_owner(state.claim,self.home,sid)):
            return state

    def _turn_source(self,state,code):
        with self.lock:
            link=state.links.get(code)
            observed=state.link_digests.get(code)
        if not link or not self.allowed(link["kind"]):raise journal.Invalid("source_unavailable")
        if link["kind"] in journal.source_integrity.PRIVATE:
            journal.need(journal.source_integrity.valid(observed),"source_unavailable")
        return link,observed

    def journal_tool(self,args,*,session_id=None,**kw):
        from approval.context import _approval_session_id, _approval_turn_id, _approval_tool_call_id
        try:
            s,t,c = _approval_session_id.get(),_approval_turn_id.get(),_approval_tool_call_id.get()
            if not self.journaling() or not _native_correlation_valid(s,t,c) or s!=session_id:
                raise ValueError
            state=self.get_turn(s,t)
            if not state:raise ValueError
            with self.lock:
                if c in state.seen or len(state.seen)>=128:raise ValueError
                state.seen.add(c)
            a=journal.validate(args)
            if state.incomplete_input and a["op"]!="help":
                raise journal.Invalid("journal_input_unavailable")
            if state.guide_only and a["op"]!="help":
                raise journal.Invalid("journal_help_only")
            if state.skip_recall and a["op"]!="help" and (a["op"] in journal.READ or a["op"] in ("respond","amend_answer")):
                raise journal.Invalid("not_recalling_this_turn")
            if a["op"] in journal.WRITE:
                if state.skip_journal:raise journal.Invalid("not_recording_this_turn")
                if a["op"] in state.pauses.denied:raise journal.Invalid("topic_change_declined")
                # A change to any existing topic, even a pause, must read the target.
                # Keep the original refusal reason when recording was already disabled.
                if state.skip_recall and a["op"]!="start":raise journal.Invalid("not_recalling_this_turn")
            elif reason:=state.lookup.restrict_read(a):
                raise journal.Invalid(reason)
            source_kind=None
            review_sources=()
            root=None if a["op"] in ("help","sources") else private_state(self.home,state.owner)
            if a["op"]=="sources":
                with self.lock:
                    options=[] if state.lookup.limited else list(state.links.items())
                result={"items":[dict(journal.source_integrity.public_fields(link),source_ref=code)
                                 for code,link in options if self.allowed(link["kind"])]}
            elif a["op"]=="source":
                link=journal.linked(root,a["id"],a["entry_revision"])
                source_kind=link["kind"]
                result=journal.resolve(root,link,self.allowed,self.editions,
                                       check_only=a.get("check_only",False))
            elif a["op"]=="audit":
                result=journal.audit(root,a,s,self.allowed,self.editions)
                review_sources=result["included_kinds"]
            elif a["op"]=="related":
                current=self._turn_source(state,a["source_ref"]) if "source_ref" in a else None
                result=journal.related(root,a,s,self.allowed,self.editions,current=current)
                source_kind=result["kind"]
            elif a["op"]=="compare":
                result=journal.compare(root,a,self.allowed,self.editions)
                source_kind=result["kind"]
            elif a["op"] in ("reviews","answer_history"):
                review_sources=tuple(k for k in journal.review_index.KINDS if self.allowed(k))
                result=journal.inspect(root,a,s,allowed_sources=review_sources)
            elif a["op"] in journal.READ:
                cards=None
                if a["op"]=="patterns" and self.allowed("material"):
                    source_kind="material"
                    cards=self.editions()
                result=journal.inspect(root,a,s,materials=cards)
            else:
                claim=state.claim
                proposed=journal.prepare(root,a,_key(s,claim.admission,claim.request),session=s)
                if "source_ref" in proposed:
                    link,observed=self._turn_source(state,proposed.pop("source_ref"))
                    if link["kind"] in journal.source_integrity.PRIVATE:
                        proposed["_source_digest"]=observed
                    proposed["_link"]=link
                with self.lock:
                    if state.pending is not None:raise journal.Invalid("one_entry_per_turn")
                    if self.turns.get((s,t)) is not state:raise ValueError
                    state.pending=proposed
                result=dict(id=proposed["id"],pending_completion=True,save_note=phrasing.saving(state.language),
                            proposed_revision=a.get("base_revision",0)+1)
            if not self.journaling() or self.get_turn(s,t) is not state:raise ValueError
            if source_kind and not self.allowed(source_kind):raise journal.Invalid("source_unavailable")
            if any(not self.allowed(k) for k in review_sources):raise journal.Invalid("source_unavailable")
            if a["op"]=="help":
                result=localized.guide(result,state.language)
            return json.dumps(dict(ok=True,result=localized.render(result,state.language)),ensure_ascii=False)
        except journal.Invalid as e:
            return json.dumps(dict(ok=False,error=str(e)))
        except Exception:
            return '{"ok":false,"error":"journal_unavailable"}'

    def allowed(self,kind):
        if kind=="material":return source.policy(self.home)["materials"]
        return kind in ("notes","studio") and bool(_switches(self.base).get(kind))

    def observed_private(self,sid,turn,op,receipt,*,source_digest=None):
        if op not in journal.FACTS:return
        with self.lock:
            state=self.turns.get((sid,turn))
            if state and not state.no_record:
                state.tags.add(op.split(".")[0])
                if state.skip_journal:return
                state.facts.add(op)
                link=journal.link_receipt(op,receipt)
                if link and len(state.links)<48 and journal.source_integrity.valid(source_digest):
                    if any(row==link and state.link_digests.get(code)==source_digest for code,row in state.links.items()):
                        return
                    code=secrets.token_hex(12)
                    state.links[code]=link
                    state.link_digests[code]=source_digest

    def tool(self, args, *, session_id=None, **kw):
        from approval.context import _approval_session_id, _approval_turn_id, _approval_tool_call_id
        try:
            s,t,c = _approval_session_id.get(),_approval_turn_id.get(),_approval_tool_call_id.get()
            if (not _native_correlation_valid(s,t,c) or s!=session_id or type(args) is not dict):
                raise ValueError
            state = self.get_turn(s,t)
            if not state:
                raise ValueError
            with self.lock:
                if c in state.seen or len(state.seen)>=128:
                    raise ValueError
                state.seen.add(c)
            op = args.get("op")
            if state.no_record and op=="report":
                return '{"ok":false,"error":"not_recording_this_turn"}'
            if state.lookup.limited and op in ("discover","list","read"):
                if state.incomplete_input:
                    return '{"ok":false,"error":"journal_input_unavailable"}'
                return '{"ok":false,"error":"summary_only"}'
            if op=="current" and set(args)=={"op"}:
                readout = p.snapshot(self.home,s)
                result = {k:v for k,v in readout.items() if k in ("status","emotions","happiness","willingness")}
            elif op=="discover":
                focus,_,_=discovery.validate(args)
                if not self.allowed("material"):
                    raise discovery.Invalid("materials_unavailable")
                root=None
                if focus not in ("pair","shelf") and not state.skip_recall and self.journaling():
                    root=private_state(self.home,state.owner)
                result=discovery.discover(self.materials(state.language),args,_key(s),history_root=root,now=time())
                if self.get_turn(s,t) is not state or not self.allowed("material"):
                    raise discovery.Invalid("materials_unavailable")
                result=desktop_text.discovery_text(result,state.language,discovery.PAIRS)
                if focus != "shelf" and not state.readings:
                    state.suggested = True
                if result["history_used"] and (state.skip_recall or not self.journaling()):
                    raise discovery.Invalid("history_unavailable")
            elif op in ("list","read") and source.policy(self.home)["materials"]:
                cards = self.materials(state.language)
                if self.get_turn(s,t) is not state or not self.allowed("material"):
                    raise ValueError
                if op=="list" and set(args)=={"op"}:
                    result = {"items":[dict(id=r["id"],title=r["title"],topic=r["reason"],
                                            companion=bool(r.get("companion"))) for r in cards]}
                elif op=="read" and set(args) in ({"op","id"},{"op","id","edition_sha256"}):
                    if "edition_sha256" in args:
                        cards=self.editions()
                    card=next((r for r in cards if r["id"]==args["id"] and
                               ("edition_sha256" not in args or args["edition_sha256"]==r["edition_sha256"])),None)
                    if card is None:
                        return '{"ok":false,"error":"edition_unavailable"}'
                    result = {k:card[k] for k in ("id","title","body","source","edition_sha256")}
                    if card.get("companion"):
                        result.update(url=card["url"],kind="original_companion_essay",external_page_opened=False)
                    recordable=not state.skip_journal and self.journaling()
                    with self.lock:
                        if not state.no_record:
                            state.tags.add("read")
                        if recordable:
                            state.facts.add("material.read")
                            link=journal.link_receipt("material.read",result)
                            key=(card["id"],card["edition_sha256"])
                            state.readings[key]={k:card[k] for k in ("id","title","edition_sha256")}
                            ref=next((r for r,v in state.links.items() if v==link),None)
                            if not ref and len(state.links)<48:
                                ref=secrets.token_hex(12)
                                state.links[ref]=link
                            if ref:result["source_ref"]=ref
                        if not state.report and not state.no_record:
                            state.activity = "exploration"
                else:
                    raise ValueError
            elif op=="report" and p.enabled(self.home):
                if (set(args)-{"op","tone","axis","willingness","activity","secondary","strength"}
                        or not set(args)&{"tone","axis","willingness"}
                        or args.get("activity",state.activity) not in p.ACTIVITIES
                        or ("tone" in args and args["tone"] not in p.TONES)
                        or ("axis" in args and args["axis"] not in p.AXES)
                        or ("secondary" in args and ("axis" not in args or args["secondary"] not in p.AXES
                                                   or args["secondary"]==args["axis"]))
                        or ("strength" in args and ("axis" not in args and "tone" not in args
                                                   or args["strength"] not in p.STRENGTH))
                        or ("willingness" in args and (type(args["willingness"]) is not int
                                                   or not 0<=args["willingness"]<=100))):
                    raise ValueError
                with self.lock:
                    if state.report is not None:
                        raise ValueError
                    state.report = {k:args[k] for k in ("tone","axis","willingness","secondary","strength") if k in args}
                    state.activity = args.get("activity",state.activity)
                result = {"pending_completion":True}
            else:
                raise ValueError
            return json.dumps({"ok":True,"result":result},ensure_ascii=False)
        except discovery.Invalid as e:
            return json.dumps(dict(ok=False,error=str(e)))
        except Exception:
            return '{"ok":false,"error":"unavailable_or_invalid"}'

    def observed(self, **v):
        name = v.get("tool_name")
        if name in ("terminal","functions.terminal"):
            s,t,c=v.get("session_id"),v.get("turn_id"),v.get("tool_call_id")
            if _native_correlation_valid(s,t,c) and (state:=self.get_turn(s,t)) and not state.skip_journal:
                outcome=received(v)
                with self.lock:
                    if c in state.checks:state.checks[c]=None
                    elif len(state.checks)<64:state.checks[c]=outcome
            return {}
        tag = {"openchoice_notes":"notes","openchoice_studio":"studio","openchoice_stance":"stance",
               "evolution_choose":"choice","evolution_propose":"proposal"}.get(name)
        if tag and v.get("status")=="ok":
            try:
                if json.loads(v["result"]).get("ok") is True:
                    state = self.get_turn(v["session_id"],v["turn_id"])
                    if state and not state.no_record:
                        with self.lock:
                            state.tags.add(tag)
            except (KeyError,TypeError,ValueError,AttributeError):
                pass
        return {}

    def after(self, **v):
        sid = v["session_id"]
        with self.lock:
            state = self.turns.pop((sid,v["turn_id"]),None)
        expected = p.digest(v.get("assistant_response"))
        if (not expected or not state or not self.active() or not state.claim.permits()
                or _private_owner(state.claim,self.home,sid)!=state.owner):
            return {}
        # Never queue an opted-out exchange, even when the final hook first reveals a refusal.
        # Keep only a session-local display status. No activity row, journal or mood sample.
        if state.no_record or skip_recording(v.get("user_message")):
            self.begin_receipt(sid,time(),state,quiet=True)
            return {}
        submitted = state.claim.store.admissions.get(admission_id=state.claim.admission)
        if submitted and state.input_consistent:
            history = v.get("conversation_history") or ()
            state.origin = choice_origin.from_turn(submitted.payload, v.get("user_message"),
                history, tuple(state.readings.values()), state.suggested)
        calls=[]
        for row in reversed((v.get("conversation_history") or [])[-128:]):
            if type(row) is not dict:continue
            if row.get("role")=="user":break
            if row.get("role")=="tool" and row.get("name") in ("terminal","functions.terminal"):
                calls.append(row.get("tool_call_id"))
        if all(type(c) is str and c in state.checks for c in calls) and len(set(calls))==len(calls):
            missed=set()
            for c in reversed(calls):
                if not state.checks[c]:continue
                k,kind=state.checks[c]
                if kind=="failed":missed.add(k)
                if kind=="passed" and k in missed:state.facts.add("check.recovered")
                state.facts.add("check."+kind)
        if state.skip_journal:
            state.facts.clear()
            state.pending=None
            state.offer=None
        if state.declaration:
            payload=state.claim.store.admissions.get(admission_id=state.claim.admission).payload
            if (v.get("user_message")!=payload.get("text") or payload.get("attachments_v1")
                    or future_request(v.get("user_message"))!=state.declaration):
                state.declaration=None
        if not p.enabled(self.home) and not (state.pending or state.facts or state.offer or state.declaration):
            if state.skip_recall or state.skip_journal or state.guide_only:
                self.begin_receipt(sid,time(),state,quiet=True)
            return {}
        stamp=time()
        self.begin_receipt(sid,stamp,state)
        with self.changed:
            if self.closed.is_set() or len(self.pending)>=128:
                if state.declaration:self.preference_note(sid,stamp,"skipped")
                self.note(sid,"busy",stamp)
                if state.pending:self.journal_note(sid,stamp,"skipped")
                return {}
            state.queue_order=next(self.order)
            heapq.heappush(self.pending,(monotonic()+.12,state.queue_order,state,expected,stamp,0))
            if self.worker is None:
                try:
                    self.worker=Thread(target=self.drain,daemon=True,name="persona-receipt")
                    self.worker.start()
                except RuntimeError:
                    if state.declaration:self.preference_note(sid,stamp,"unavailable")
                    self.worker=None
                    self.pending.clear()
                    self.note(sid,"unavailable",stamp)
                    if state.pending:self.journal_note(sid,stamp,"skipped")
            self.changed.notify()
        return {}

    def drain(self):
        # Only delayed receipt reads for already-finished turns. Never runs a model.
        while True:
            with self.changed:
                if self.closed.is_set() or not self.pending:
                    self.worker=None
                    return
                delay=self.pending[0][0]-monotonic()
                if delay>0:
                    self.changed.wait(delay)
                    continue
                _,order,state,expected,stamp,attempt=heapq.heappop(self.pending)
                if state.pending and state.pending.get("op") in ("start","revise","revisit"):
                    # Do not count a later observation as independent while an earlier
                    # cue in this session is still awaiting its final verdict. Retain
                    # the original ordering across retries. Other sessions can proceed.
                    earlier=[due for due,seq,item,*_ in self.pending if seq<order and item.offer
                             and item.owner==state.owner and item.claim.session==state.claim.session]
                    if earlier:
                        heapq.heappush(self.pending,(max(earlier),order,state,expected,stamp,attempt))
                        continue
                self.committing=state
            try:
                self.commit(state,expected,stamp,attempt)
            finally:
                with self.changed:
                    self.committing=None

    def commit(self, state, expected, stamp, attempt):
        claim = state.claim
        try:
            waits=(.32,.5,1,2,3,4,5)
            if self.closed.is_set() or claim.authority.retiring or claim.authority.retired:
                return
            valid=final_verdict(claim,expected)
            if valid is None:
                if attempt<len(waits):
                    with self.changed:
                        if not self.closed.is_set():
                            heapq.heappush(self.pending,(monotonic()+waits[attempt],state.queue_order,
                                                        state,expected,stamp,attempt+1))
                    return
            if not valid or self.closed.is_set():
                if state.declaration:self.preference_note(claim.session,stamp,"skipped")
                if state.pending:self.journal_note(claim.session,stamp,"skipped")
                self.note(claim.session,"timeout" if valid is None else "mismatch",stamp)
                return
            episode=_key(claim.session,claim.admission,claim.request)
            if state.declaration:
                result="skipped"
                try:
                    if self.active():
                        result=self.base.settled_request(state.owner,state.declaration,claim.session,state.turn,
                                                        expected=state.expected_slot)
                except Exception:
                    result="unavailable"
                self.preference_note(claim.session,stamp,result)
            if state.facts or state.pending or state.offer:
                outcome="skipped"
                offer=None
                try:
                    link=(state.pending or {}).get("_link")
                    if self.journaling() and (not link or self.allowed(link["kind"])):
                        readings=state.readings.values() if state.readings and self.allowed("material") else ()
                        offer=state.offer
                        gate=practice.METHODS[offer.method][2] if offer else None
                        if gate and not self.allowed(gate):offer=None
                        root=private_state(self.home,state.owner)
                        outcome=journal.commit(root,claim.session,episode,
                            stamp,state.pending,state.facts,state.report if p.enabled(self.home) else None,readings,
                            offer=offer,origin=state.origin)
                except Exception:
                    outcome="unavailable"
                if state.pending:
                    self.journal_note(claim.session,stamp,outcome)
                    if outcome=="saved":state.tags.add("journal")
                if not state.skip_recall and outcome in ("saved","observed") and (state.pending or offer):
                    topic=state.pending["id"] if state.pending else offer.topic
                    try:
                        with journal.database(root) as db:
                            if outcome=="saved":
                                display=journal.introspection.panel_receipt(db,episode)
                                self.remember(self.review_state,claim.session,stamp,display)
                            row=db.execute("SELECT * FROM topics WHERE id=?",(topic,)).fetchone()
                            info=practice.describe(db,row,stamp) if row else None
                        if info:
                            # Omit identifiers, prose, method names, titles and source references.
                            summary={k:info[k] for k in ("phase","independent_sessions","offers","acted_after_offer")}
                            self.remember(self.practice_state,claim.session,stamp,summary)
                    except (OSError,ValueError,sqlite3.Error):
                        pass
            written = p.record(self.home,claim.session,episode,
                               state.activity,state.report,state.tags,stamp)
            self.note(claim.session,("rated" if state.report else "plain") if written else "skip",stamp)
        except Exception:
            self.note(claim.session,"unavailable",stamp)
            if state.declaration:
                with self.lock:
                    if self.preference_state.get(_key(claim.session))==(stamp,"pending"):
                        self.preference_state[_key(claim.session)]=(stamp,"unavailable")
            if state.pending:
                with self.lock:
                    if self.journal_state.get(_key(claim.session))==(stamp,"pending"):
                        self.journal_state[_key(claim.session)]=(stamp,"unavailable")
            return

    def stop(self):
        self.closed.set()
        with self.changed:
            self.pending.clear()
            self.changed.notify_all()
            worker=self.worker
        if worker:worker.join(timeout=1)
        with self.lock:
            self.turns.clear()
            self.language.clear()
            self.receipts.clear()
            self.journal_state.clear()
            self.preference_state.clear()
            self.practice_state.clear()
            self.review_state.clear()


def register(ctx, base):
    runtime = Runtime(base)
    ctx.register_rpc("panel",runtime.status)
    ctx.register_rpc("language",runtime.switch_language)
    ctx.register_tool(name=NAME,toolset="evolution",schema=SCHEMA,handler=runtime.tool,check_fn=runtime.active)
    ctx.register_tool(name=journal.TOOL,toolset="evolution",schema=journal.SCHEMA,
                      handler=runtime.journal_tool,check_fn=runtime.journaling)
    ctx.register_hook("pre_llm_call",runtime.before)
    ctx.register_hook("post_llm_call",runtime.after)
    ctx.register_hook("post_tool_call",runtime.observed)
    ctx.on_unload(runtime.stop)
    return runtime
