"""Per-turn restrictions for explicit journal lookups. These flags can only narrow access."""
from dataclasses import dataclass
import re

from . import journal_input, language_scope


@dataclass(frozen=True)
class Scope:
    readonly: bool = False
    # None allows ordinary reads. An empty set allows no private result.
    limited_to: frozenset[str] | None = None

    @property
    def limited(self):
        return self.limited_to is not None

    def combine(self, other):
        allowed=self.limited_to if other.limited_to is None else other.limited_to
        if self.limited and other.limited:
            allowed=self.limited_to & other.limited_to
        return Scope(self.readonly or other.readonly,allowed)

    def restrict_read(self, request):
        """Apply after validation, before selecting the owner directory or opening any store."""
        op=request["op"]
        if not self.limited or op in ("help","sources"):
            return None
        if op not in self.limited_to:
            if self.limited_to=={"thread"}:
                return "thread_summary_only"
            if self.limited_to:
                return "source_check_only"
            return "summary_only"
        if op in ("thread","audit"):
            request["detail"]="summary"
        elif op=="source":
            request["check_only"]=True
        return None

    def cue(self):
        if not self.limited:
            return "本轮经历工具只读。只查用户指定的记录，不提出写入。"
        if not self.limited_to:
            return "本轮经历工具只读，无法安全返回所需统计。不要打开原文或尝试其他查阅方式。"
        parts=["本轮经历工具只读。"]
        if "thread" in self.limited_to:
            parts.append("仅用 persona_journal thread，传已知的 id、question_of 和 detail=summary。"
                         "起点不明确时先确认指的是哪一问，不翻问答原文。统计覆盖整串。")
        if "audit" in self.limited_to:
            parts.append("用 persona_journal audit 和 detail=summary。只报本页统计，"
                         "沿用筛选条件传 cursor=next_cursor 翻页，不展示明细。")
        if "source" in self.limited_to:
            parts.append("用 persona_journal source，传已知的 id、entry_revision 和 check_only=true。"
                         "只报告核验状态，不打开其他原稿，不展示正文。")
        return "".join(parts)


_THREAD = re.compile(r"追问|问答|一路问|连续提问|[串组段]问题|问题链|(?<![a-z_])thread(?![a-z_])")
_SOURCE = re.compile(r"来源|出处|原稿|草稿|手记|素材|稿件|引用|关联|源文|原文|版本|source\b")
_BATCH = re.compile(r"(?:批量|一批|这批|所有|全部|逐条|集中|一组).{0,12}(?:核验|校验|核对|检查|排查|关联|来源|原稿)|"
                    r"(?:核验|校验|核对|检查|排查).{0,10}(?:一批|所有|全部|每条|这些)|audit\b")
_HISTORY = re.compile(r"经历|记录|历史|话题|旧题|当时|过去|之前|原来|选择|决定|预期|自评|复盘|回访|"
                      r"回答|答复|答案|回应|问题|提问|修订|更正|persona_journal|answer_history")
_ONLY = r"(?<!不)(?<!不是)(?<!别)(?<!不要)(?:只|仅仅?)(?:是|想要|需要|希望|打算|想|需|要)?"
_VIEW = re.compile(_ONLY+r"(?:给我|帮我|让我)?(?:看(?!过|见)|查|读|翻|回看|回顾|检索|找|列|调出|核对|核验|校验|检查|"
                   r"展示|显示|浏览|统计|数一数|确认|了解|知道|报|追溯|比较|对照|查询|复核|核实)|"
                   r"(?:查一下|看看|看一下|核对一下|列出|只读)(?:就行|就好|即可)|只读(?:模式|查阅)")
_TOTAL = r"(?:统计|数量|汇总|数字|总数|总计|合计|计数|次数|条数|个数|报个数|数一数|多少|几[次项条个轮问处份])"
_COUNTS = re.compile(_ONLY+r"[^。！？!?\n]{0,32}?"+_TOTAL+"|"+_TOTAL+r"(?:即可|就行|就好)|"
                     r"(?:别|不要|不必|不用|无需|不|请勿|禁止)(?:再)?(?:列出|列|显示|展示|给出|返回|提供|看)"
                     r"(?:任何|具体|相关|每条|每个)?(?:明细|详情|编号|细节)")
_REFUSE = r"(?:别|不|不要|不想|不能|不需要|无需|不用|不必|禁止|请勿)(?:再|给我)?"
_BODY = r"(?:原文|正文|内容|原稿|全文|原句|原始文字)"
_NO_TEXT = re.compile(_REFUSE+
                      r"(?:显示|展示|发|返回|回显|引用|贴出|贴|给出|提供|列出|复述|打开|读|看|调出|暴露|输出|展开|摘录)"
                      r"(?:任何|具体|完整|对应|原始|相关|这份|那份|问题|答案|答复|问答|追问|回答|来源|稿件|的){0,3}"
                      r"(?:原文|正文|内容|原稿|全文|问答|回答|问题)|"
                      +_REFUSE+r"(?:把|给出|任何|具体|完整|显示|直接)?"+_BODY+"|"
                      +_BODY+r"(?:就)?"+_REFUSE+r"(?:显示|展示|发|返回|引用|贴|复述|给我|输出|展开)|"
                      r"(?:一个字|一行字|一句话)都?"+_REFUSE+r"(?:贴|发|显示|展示|复述|输出)")
_ONLY_CHECK = re.compile(_ONLY+r"(?:做|需要)?(?:核验|校验|核对|检测|验证|检查|复核|核实)|"
                         +_ONLY+r".{0,16}(?:(?:核验|核对|校验|验证|来源)(?:结果|状态)|是否一致|是否吻合|是否匹配)")
_NO_CHANGE = re.compile(r"(?:禁止|不要|别|不许|不必|不|请勿)(?:再|做|作)?"
                        r"(?:修改|更改|改变|改动|改写|改|动|更正|修订|更新|写入|变动|保存|添加|新增|补充)"
                        r"(?:任何|已有|原有|这条|那条|以前的|之前的|我的|原来的)?"
                        r"(?:经历|内容|记录|原文|回答|答复|答案|选择|判断|话题|历史|自评|数据)|"
                        +_REFUSE+r"(?:做|作|进行)?(?:任何)?(?:修改|改动|更正|变更)(?:[，,。；;！？!?\n]|$)")


def classify(message):
    request=journal_input.read(message)
    scope=_original(request)
    if not request.complete or not request.text or request.text.startswith("/"):
        return scope
    return scope.combine(language_scope.lookup(request.text, Scope))


def _original(message):
    """Extract bounded directives only. Full quoted examples and slash commands have no effect."""
    request=journal_input.read(message)
    if not request.complete:
        return Scope(True,frozenset())
    text=request.text
    if not text or text.startswith("/"):
        return Scope()
    text=re.sub(r"[ \t\u3000]+","",text.lower())
    thread=bool(_THREAD.search(text))
    counts=bool(_COUNTS.search(text))
    batch=bool(_BATCH.search(text) or (counts and re.search(r"核验|校验",text) and not thread))
    source=bool(_SOURCE.search(text))
    history=bool(_HISTORY.search(text))
    hide=bool(_NO_TEXT.search(text))
    if not (thread or source or batch or history):
        if counts and re.search(r"(?:只|仅)(?:需|要|给|看|报|给出|告诉我)?(?:统计|数量|汇总|数字|总数)|"
                                r"(?:别|不要|不用)(?:列出|列|显示|展示|给出)(?:明细|编号)",text):
            return Scope(True,frozenset(("thread","audit")))
        return Scope()
    if counts or hide:
        allowed=set()
        if thread:
            allowed.add("thread")
        if batch or (counts and source and not thread):
            allowed.add("audit")
        if source and hide and not (batch or counts or thread):
            allowed.add("source")
        return Scope(True,frozenset(allowed))
    if (source or batch) and _ONLY_CHECK.search(text):
        return Scope(True,frozenset(("audit" if batch else "source",)))
    return Scope(bool(_VIEW.search(text) or _NO_CHANGE.search(text)))
