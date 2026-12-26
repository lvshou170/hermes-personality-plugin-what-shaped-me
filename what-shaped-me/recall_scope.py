"""Turn-local refusals to retrieve private journal history. Never grants read or write access."""
import re

from . import journal_input, language_scope

# Parse an action and its object together. A time adjective alone ("旧版本", "历史最高价")
# is not evidence that a private record was requested. Keep modifiers bounded and local.
_NEGATIVE = (r"(?:不要|请勿|切勿|勿|(?<![特分个识区差类])别|不许|不用|不必|不准|不能|不想|不希望|"
             r"不需要|不允许|禁止|不得|无需|没让|没有让|莫要|不愿意|(?:这[轮次回]|本[轮次])不)")
_ADVERB = r"(?:你|让你|再|先|去|帮我|给我|替我|特意|主动|自动|继续|另外|私下|偷偷|直接|单独|擅自|尝试|随便|重新)"
_STOP = _NEGATIVE+_ADVERB+r"{0,4}"
_FETCH = (r"(?:查阅|查看|查找|查询|查|调取|调用|调出|找出|找|翻看|翻阅|翻出|翻查|翻|打开|回看|"
          r"读取|读出|读|看|提取|提及|提起|检索|搜索|搜寻|参考|使用|利用|动用|借助|用|浏览|"
          r"访问|获取|展示|列出|引用|基于|依据|根据|结合|带入|追溯|重提|加载|唤起|依赖|回溯)")
_OWNER = r"(?:我们俩|我们|你自己|我自己|你们|你|我|双方|彼此|咱们|自己)(?:之间)?的?"
_TIME = (r"(?:之前|此前|从前|以前|过往|过去|先前|曾经|当时|上一次|上次|上回|上一轮|上轮|"
         r"刚才|昨日|昨天|原先|原来|老|以往|历史上|历史|旧有|旧|前面|早先|前几次|最近)的?")
_QUANTITY = r"(?:任何|所有|全部|一些|那些|这些|相关|已有|保存过|记下|记住|留下|存下|累积|存储|个人|私人|长期|私密)的?"
_PRIVATE = (r"(?:经历(?!过)|记忆(?!卡|棉|力|效应)|回忆|记录(?!片|仪|表格)|手记|日记|笔记|日志|档案|"
            r"阅读(?:历史|记录)|(?:对话|聊天|会话|沟通|交流|谈话|讨论)(?:的)?(?:历史|记录|内容|上下文)|"
            r"个人资料|个人偏好|历史记录|历史对话|历史消息|历史上下文|旧事|往事|前情|前文)")
_PAST_OBJECT = (r"(?:聊天|会话|对话|沟通|交流|谈话|讨论|消息|上下文|自评|判断|决定|选择|结论|"
                r"问题|疑问|问答|答案|答复|回答|话题|偏好|内容|资料|信息|数据|事(?:情)?|"
                r"说过的话|讲过的事|聊过的事|聊过的内容|看过的材料|说的|提过的|聊过的)")
_END = r"(?=一下|了|吧|哦|哈|啊|啦|呢|[，,。；;！!？?：:\n]|$)"
# An unqualified "历史" or "过去" can itself be an object at the end of a request.
_OBJECT = (r"(?:"+_OWNER+r")?(?:"+_QUANTITY+r")?(?:"
           +_TIME+r"(?:"+_OWNER+r")?(?:"+_QUANTITY+r")?(?:旧的?)?(?:"+_PRIVATE+"|"+_PAST_OBJECT+r")|"
           +_PRIVATE+r"|(?:历史|过去|以前|之前|过往|从前|旧的)"+_END+r")")
_DIRECT = re.compile(_STOP+r"(?:回忆|回顾|翻旧账|提过去|"+_FETCH+r"(?:一下|一遍|一查|一看)?"+_OBJECT+r")")
_REORDERED = re.compile(_STOP+r"(?:把|将|拿|从|在|用)"+_OBJECT+
                         r"(?:里面|中|里|拿来|拿去|当成|作为|用于|重新|给我|再|出来){0,3}"
                         r"(?:"+_FETCH+r"|带出来|提出来|拿出来|做参考|当依据|推断|判断)")
_FRONT = re.compile(_OBJECT+r"[，,]?(?:这[次轮]|本轮)?(?:就|都|也|请)?"+_STOP+
                    r"(?:回忆|回顾|"+_FETCH+r")(?:出来|起来|一下|了)?"+_END)
_IMPLICIT = re.compile(r"(?:不用|不再用|不使用|不参考|不调用|不读取)"+_OBJECT)
_SHORT = re.compile(r"(?:^|[，,。；;！!？?：:\n])(?:这轮|本轮|这次)?不(?:回忆|回顾|"+_FETCH+_OBJECT+r")")
_NEG_CHAR = re.compile(r"[不勿别禁止无没莫]")

# Retain the more specific questions, sources, review and deferral operations.
_SPECIAL = re.compile(_STOP+r"(?:"
    r"(?:查(?:看)?|翻(?:看)?|调出|列出|看|提起?)(?:你|你的)?(?:之前|曾经|当时)?的?(?:自评|预期复盘|复盘记录|猜错的事|预料错的事)|"
    r"(?:批量|逐条|集中)?(?:检查|校验|核验|核对|排查)(?:这些|全部|所有|一批|旧的)?(?:已?关联的)?(?:来源|原稿|关联记录|手记|草稿)|"
    r"(?:查(?:看)?|回看|调出|找|翻(?:看)?|列出|提起?)(?:那些|这次|这个|原来的|以前的|之前的|过去的|旧)?"
    r"(?:回答|答案|答复)(?:的)?(?:记录|变动|变化|更正|历史|修改过程|各个版本)|"
    r"(?:回看|查(?:看)?|追溯|找|翻(?:看)?|列出|调出|提起?)(?:这|那|以前的|之前的|过去的)?"
    r"(?:串|段|组|些|一串|整段|一连串)?(?:追问|连续提问|问答|问题的来龙去脉)|"
    r"(?:找|查(?:看)?|翻(?:看)?|列出|提起?|调出|回看)(?:那些|你|你自己)?(?:之前|以前|曾经|当时|还)?"
    r"(?:留下|问过|没答复?|未答复?|没有答复|还没回答|没回答|未回答|放下|不再追问|旧)的?(?:问题|疑问)|"
    r"(?:查找?|查看|找|翻看?|列出|提起?)(?:这份|这篇|这个|同一份?|同一篇)?(?:来源|原稿|草稿|手记|素材|文章|例子)?"
    r"(?:还在|关联的?|相关的?|引用过的?)?(?:其他|其它|别的|哪些|哪件|哪里)(?:话题|经历|地方|事|用过|引用过)|"
    r"(?:查(?:看)?|翻(?:看)?|看|提(?:起)?|列出|调出)(?:那些|已经|之前)?(?:到期|搁下|暂停|暂放|搁置)的?(?:话题|题目|想法|问题|记录|清单))"
)


def refused(message):
    request=journal_input.read(message)
    if not request.complete:
        return True
    text=request.text
    if (language_scope.refuses(text, write=False) or
            (request.spaced and language_scope.refuses(request.spaced, write=False))):
        return True
    negative=_NEG_CHAR.search(text)
    if not negative:
        return False
    # No pattern starts more than one short object before the first negation. This
    # prevents an expensive scan of a long, ordinary prefix with a restriction at its end.
    start=max(0,negative.start()-64)
    return any(rule.search(text,start) for rule in
               (_DIRECT,_REORDERED,_SPECIAL,_SHORT,_IMPLICIT,_FRONT))
