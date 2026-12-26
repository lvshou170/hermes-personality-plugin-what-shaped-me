"""Turn-local limits for consulting paused topics. Interpret text only to restrict access."""
from dataclasses import dataclass
import re

from . import journal_input, language_scope


@dataclass(frozen=True)
class Scope:
    # A nonempty view keeps the whole journal read-only for this turn.
    view: str = ""
    denied: frozenset = frozenset()
    no_lookup: bool = False

    def combine(self, other):
        # A rephrased hook message must never cancel the original user's restriction.
        return Scope(self.view or other.view, self.denied | other.denied,
                     self.no_lookup or other.no_lookup)


_TOPIC = r"(?:话题|题目|主题|想法|问题|旧题|经历|清单|列表)"
_PAUSED = r"(?:暂停|暂放|暂缓|搁下|搁置|搁着|放一放|放下|到期|到时间|改期|延期)"
_NEAR = r"[^，,。；;！？!?\n]{0,16}"
_CONTEXT = re.compile(_TOPIC+_NEAR+_PAUSED+"|"+_PAUSED+_NEAR+_TOPIC+
                      r"|(?:暂停|暂放|搁置|到期)(?:项|清单|列表)|(?:phase=paused|focus=due)")
_DUE = re.compile(r"到期|到时间|focus=due")
_BROWSE = re.compile(r"翻看?|回看|看一看|看下|看看|查看|看一下|看一眼|先看|看[哪那有]|查|核对|列出|列一[列下]|显示|展示|浏览|调出|"
                     r"哪[些个一]|多少|几[个条项]|是否|有没有|怎么样|到(?:期|时间)了?[吗没]|(?:清单|列表|话题)呢")
_ONLY = re.compile(r"(?:只|仅)(?:是|想|要|需|需要|帮我|给我|让我|想要)?(?:查|看(?!过|到|见)|列|翻|回看|读|显示|展示|浏览|调出|了解|知道|确认|告诉|数|统计)|"
                   r"(?:看看|看一下|查一下|列出来?|看一眼|查查)(?:就好|即可|就行)|"
                   r"(?:不要|别|不许|请勿)(?:再)?(?:动(?:那|这|已|暂|搁|到期)|操作|做任何改动)|"
                   r"保持(?:现状|原样|不变)|(?:不|别|不要|不用|禁止|请勿)(?:再|做|作|有)?(?:动|改变|变更|修改|调整|改动)(?:任何|话题)?(?:状态|记录|内容|操作)?(?:[，。！？,!?；;]|$)")
_NEGATIVE = r"(?:不要|不想|禁止|不能|不用|无需|不必|不许|不准|请勿|别|不)(?:再|先|去|急着|自动|直接|随便)?"
_NO_LOOKUP = re.compile(_NEGATIVE+r"(?:查(?:看|询)?|翻看?|看|回看|列出|调出|浏览)(?:那些|之前|已|已经|所有|这批|这些)?"+_PAUSED)
_VERBS = {
    "resume": r"(?:恢复|重启|重新开始|继续|解除暂停)",
    "withdraw": r"(?:撤回|撤销|移除|删除)",
    "pause": r"(?:暂停|暂放|搁下|搁置|延后|推迟|改期|延期|续期|改(?:动|变)?(?:日期|时间|期限)|调整(?:日期|时间|期限)|放[一二两三四五六七八九十\d]+天)",
}
_COORDINATED = r"(?:(?:"+"|".join(_VERBS.values())+r")(?:或是?|或者|和|以及|、)){0,2}"
_REFUSALS = {op:re.compile(_NEGATIVE+r"(?:(?:把|将|给|对)[^，。！？,!?；;\n]{1,14}?)?"+_COORDINATED+verb)
             for op,verb in _VERBS.items()}
# A bare mention such as “可以恢复吗” is not evidence of a choice.
_CHOICE = re.compile(r"(?:确认|决定|确定|请|现在|立即|再|然后|我要|帮我|就)(?:把[^，。！？,!?；;\n]{1,14}?)?"
                     r"(?:恢复|撤回|继续|重新开始|改期|延后|推迟|暂停|暂放)|"
                     r"(?:恢复|撤回|继续)(?:那一条|这一条|它|这个话题|这条|那条)|"
                     r"(?:改成|改为|改期|延期|延后|推迟|暂放|暂停|再搁|再放|再缓)[一二两三四五六七八九十\d]+天")
_UNDECIDED = re.compile(r"是否|要不要|能不能|可不可以|有没有|考虑|再决定|要是|如果|[吗呢？?]|"
                        r"以后|之后|下[次轮回]|明[天早晚]|将来|回头|晚点|改天|到时候|等|过几天|先不|"
                        r"恢复[前时后]|会怎样|会怎么样|能否|是不是|先不决定")


def classify(message):
    request=journal_input.read(message)
    scope=_original(request)
    if not request.complete or not request.text or request.text.startswith("/"):
        return scope
    return scope.combine(language_scope.paused(request.text, Scope))


def _original(message):
    """Return only fixed flags, never user text, topic ids or permissions."""
    request=journal_input.read(message)
    if not request.complete:
        return Scope(no_lookup=True)
    text=request.text
    if not text or text.startswith("/"):
        return Scope()
    text=re.sub(r"[ \t\u3000]+","",text.lower())
    related=bool(_CONTEXT.search(text) or
                 (re.search(_PAUSED,text) and _ONLY.search(text) and re.search(r"恢复|撤回|改期",text)))
    if not related and not re.search(_TOPIC,text):
        return Scope()
    denied=frozenset(op for op,rule in _REFUSALS.items() if rule.search(text))
    if not related:
        return Scope(denied=denied)
    no_lookup=bool(_NO_LOOKUP.search(text))
    if not _ONLY.search(text):
        if not no_lookup and not _BROWSE.search(text):
            return Scope(denied=denied)
        # Independent clauses can ask for inspection followed by a specific change.
        for clause in re.split(r"[，,。；;！!\n]",text):
            if _CHOICE.search(clause) and not _UNDECIDED.search(clause) and not any(
                    pattern.search(clause) for pattern in _REFUSALS.values()):
                return Scope(denied=denied,no_lookup=no_lookup)
    return Scope("due" if _DUE.search(text) else "paused",denied,no_lookup)


def hint(scope):
    if scope.no_lookup:
        return ""
    if scope.view=="due":
        return "本轮经历工具只读。查到期话题可用 persona_journal next，focus=due。不要改变话题状态或日期。"
    if scope.view=="paused":
        return "本轮经历工具只读。查暂停清单可用 persona_journal list，phase=paused。不要改变话题状态或日期。"
    return ""
