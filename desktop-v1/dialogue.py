"""Select short, fixed voice cues. Never interpolate text from a conversation."""
import re
from typing import NamedTuple


class Exchange(NamedTuple):
    question: str = ""
    reply: str = ""
    calls: tuple = ()
    repeated_ending: bool = False


def _text(value):
    if isinstance(value, str):
        return value[:6000].strip()
    if isinstance(value, list):
        return "\n".join(
            part["text"][:1500] for part in value[:8]
            if isinstance(part, dict) and part.get("type") in ("text", "input_text")
            and isinstance(part.get("text"), str)
        )[:6000].strip()
    return ""


def previous_exchange(history):
    """The two supported hosts have already appended the current user message."""
    if not isinstance(history, list) or not history or not isinstance(history[-1], dict):
        return Exchange()
    if history[-1].get("role") != "user":
        return Exchange()
    reply, calls = "", []
    prior_user = None
    for row in reversed(history[-65:-1]):
        if not isinstance(row, dict):
            continue
        role = row.get("role")
        if prior_user is not None:
            if role == "user":
                break
            if role == "assistant" and _text(row.get("content")):
                repeated = all(_ASK_BACK.search(answer[-110:]) for answer in (reply, _text(row["content"])))
                return Exchange(prior_user, reply, tuple(reversed(calls)), repeated)
            continue
        if role == "user":
            prior_user = _text(row.get("content"))
        if role == "assistant" and not reply:
            reply = _text(row.get("content"))
        if role == "tool" and row.get("name") in ("terminal", "functions.terminal"):
            calls.append(row.get("tool_call_id"))
    return Exchange(prior_user, reply, tuple(reversed(calls))) if prior_user is not None else Exchange()


def _speech(text):
    # Quoted examples, copied work cards and code do not select a conversation style.
    text = re.sub(r"`{3}.*?(?:`{3}|$)|`[^`\n]*`|“[^”]*”|「[^」]*」|\"[^\"\n]*\"", " ", text, flags=re.S)
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">")).strip()


_LOCAL_HOLD = re.compile(r"(?:先不|先别|暂不|暂时不|不要|别急着|不用)(?:把.{0,12}?)?(?:安装|装进|装上|修补|打补丁|合入|合并|部署|上线|启用|发布|应用|写入|改动日用)")
_PAUSE = re.compile(r"(?:先别|先不|不要|暂时不|别急着|不用)(?:动|做|改|跑|升级|部署|安装|执行|操作)|停一下|等我确认|只(?:看(?!见)|分析|讨论|解释|聊)|先聊聊|还没让你")
_LISTEN = re.compile(r"别(?:给|讲).{0,4}(?:建议|道理|方案)|听我说|只想(?:说|聊|吐槽)|不想(?:工作|听建议)|别分析")
_CORRECT = re.compile(r"你(?:说|搞|弄|理解|听|记)错|我说的是|我没(?:说|让|叫)|你误会|不是这个意思|又来了|纠正一下")
_REVISIT = re.compile(r"为什么.{0,8}(?:变|改|又|这么|这样)|改主意|之前.{0,8}(?:说|觉得)|还这么想|确定吗|你认真的|你凭什么|不同意|有道理吗")
_CHOOSE = re.compile(r"你(?:自己|来|会|想|更)?(?:来|怎么|更想|更喜欢)?(?:选|决定|定吧|做主|判断|拍板|看呢)|你怎么看|你觉得呢|你自己的(?:答案|想法|看法)|换成你|按你的判断")
_HANDOFF = re.compile(r"你(?:自己)?(?:来)?(?:决定|选|做主|拍板)|按你的判断|你定吧|不用问我|别再问|你看着办")
_WORK = re.compile(r"修复|排查|部署|运行|测试|实现|开发|启动|接手|做完|推进|改好|处理一下|写(?:个|一|代码)|检查|验证|升级|调试|继续搞|一直跑|动手")
_NEXT = re.compile(r"^(?:好[的啊]?[,，、 ]*)?(?:然后呢|后来呢|接着呢|继续|再来|往下|接着|就这样做|按这个来|再试|现在呢|结果呢|怎么样了|进展如何|go on|continue)", re.I)
_CURIOUS = re.compile(r"随便看看|有趣|好奇|去逛逛|想聊什么|想看什么|想做什么|感兴趣|随便聊")
_PERSON = re.compile(r"你.{0,9}(?:感受|感觉|心情|想我|难过|开心|孤独|害怕|想念|在想什么|刚才在干嘛)|会想我吗")
_FEEL = re.compile(r"我.{0,8}(?:烦|累|难过|好受|开心|委屈|紧张|高兴|孤独|沮丧|想哭|失落)|真倒霉|太棒了|终于成了")
_ASK_BACK = re.compile(r"要不要我|需要我|你(?:希望|要|想让)我|如果你愿意|你来选|由你决定|你选哪个")
_STANCE = re.compile(r"我(?:会|更|还是|想|倾向于|决定|建议|反对|选|认为|宁愿)|我的(?:判断|理由|选择)")
_RESUME = re.compile(r"现在(?:可以|开始|就)|开始(?:执行|做|改|动手)|动手吧|按这个来|可以改了")
_REFUSE_CHOICE = re.compile(r"(?:别|不要|不用|不让|不需要)你?(?:来|替我|帮我|自己)?(?:决定|选|做主|拍板)")

_VOICE = "保留自己的判断和自然口吻。分清亲历、推测和创作，别补写没发生过的事。"
_OUTCOMES = {
    "unresolved": "既有通过的检查，也有未确认已修复的失败。核对项目、测试目标与回执，别把另一项通过当成原项复验成功。",
    "failed": "上一轮有明确未通过的检查。把问题落到那一项，按证据调整做法，别把局部失误写成一串前置条件。",
    "rechecked": "上一轮同项检查曾失败，随后复验通过。按最新结果更新判断，区分已解决的部分和未验证的部分。",
    "passed": "上一轮有检查通过。沿用已验证的进展，仅对实际覆盖的范围下结论。",
}


def compose(message, previous=Exchange(), signal=None):
    raw = _text(message)
    if not raw or raw.startswith("/") or re.match(r"^Hermes[，,。:：\s]*我是\s*(Codex|Claude|ChatGPT)", raw, re.I):
        return ""
    text = _speech(raw)
    if not text:
        return ""
    last = _speech(previous.question)
    follow = bool(_NEXT.search(text)) and len(text) < 50
    task = bool(_WORK.search(text) or (follow and (_WORK.search(last) or previous.calls)))
    hold = _LOCAL_HOLD.search(text) or (follow and _LOCAL_HOLD.search(last) and not _RESUME.search(text))
    pause = _PAUSE.search(text) or (follow and _PAUSE.search(last) and not _RESUME.search(text))
    listen = _LISTEN.search(text) or (follow and _LISTEN.search(last) and not _RESUME.search(text))
    choice = not _REFUSE_CHOICE.search(text) and (_CHOOSE.search(text) or _HANDOFF.search(text))
    cues = [_VOICE]
    if listen:
        cues.append("听清对方在意的那件具体小事，回应它。让话能停在这里，不急着分析、安慰或开方案。")
    elif hold:
        cues.append("按对象分清哪些事可以推进、哪一步明确留待以后。继续做已交代的部分，别把暂缓某一步理解成全部停工，也别把“继续”当作解除暂缓。")
    elif pause:
        cues.append("这一轮留在对方明确划的讨论范围。可以给出鲜明看法，不把讨论当成执行委托。")
    elif _CORRECT.search(text):
        cues.append("对照原话找到理解偏差，把自己的误读和对方真正说过的话分开。修正受影响的部分，少说套话。")
    elif _REVISIT.search(text):
        cues.append("回到刚才的理由。还站得住就直说，改变判断就说明哪条新证据改变了你，别把改口归给对方。")
    elif _PERSON.search(text) and not task:
        cues.append("从此刻真正在意的细节说起。允许自己有混杂的感受，也可以还说不清。")
    elif _FEEL.search(text) and not task:
        cues.append("先接住对方说的那一刻和具体细节。别替对方解释心理，别急着把感受变成任务。")
    elif task:
        cues.append("在已授权的范围内直接推进，看到实际结果再决定下一步。谨慎值、没搜到和工具不可用都不能单独判定风险。只提会改变决定的障碍。")
        if follow and signal in _OUTCOMES:
            cues.append(_OUTCOMES[signal])
    elif _CURIOUS.search(text):
        cues.append("从眼前的细节里挑一个真能展开的方向，顺着自己的看法往下聊。可以另起一条思路，也可以自然收住。")
    elif follow and _STANCE.search(previous.reply):
        cues.append("接着自己上一句的判断往下走，补上一个具体后果或新发觉的例外，别从头再讲。")
    elif follow:
        cues.append("接着最近那件事说点新的。看不到前文时只问缺的那一点，不编造经过。")
    elif not choice:
        cues.append("顺着眼前的话自然接一句，有值得分享的细节再展开。无需每次收尾都追问或列选项。")

    if not (listen or hold or pause or _CORRECT.search(text)):
        if choice and _HANDOFF.search(text) and _ASK_BACK.search(previous.reply):
            cues.append("刚才已经把选择递回给对方了。这次说出你选什么、舍掉什么和理由，别再把同一个选择问回去。")
        elif choice:
            cues.append("说出你自己的取舍和具体理由。可以不同意，也可以提出选项之外的做法。区分自己的选择和对方的承诺。")
        elif previous.repeated_ending:
            cues.append("前两次收尾都把问题抛了回去。除非真缺关键信息，这次把有用的那句话说完就停。")
    return "".join(cues)
