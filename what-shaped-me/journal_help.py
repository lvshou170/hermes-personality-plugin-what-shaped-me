"""Static operation guide. No profile, model, filesystem, private receipts or dispatch."""
from copy import deepcopy

# All IDs are intentionally synthetic. A form pairs a minimal example with its optional fields.
TOPIC = "0" * 24
REF = "f" * 24
REV = dict(id=TOPIC,base_revision=4)
ENTRY = dict(id=TOPIC,entry_revision=3)
QUESTION = dict(id=TOPIC,question_of=1)
GROUPS = {
    "找旧记录": ("list","next","recall","read","trace","patterns"),
    "写下或暂放": ("start","revisit","revise","pause","resume","withdraw"),
    "预期与自评": ("reviews","reassess"),
    "问题与回应": ("questions","thread","respond","answer_history","amend_answer"),
    "核对出处": ("sources","source","audit","related","compare"),
    "使用说明": ("help",),
}


def form(required=None, optional=""):
    return (required or {}, tuple(optional.split()))


def entry(title, forms, rules, *examples):
    return title, forms, rules, examples


GUIDE = {
    "help": entry("查看静态说明与自检参数", [form(optional="about check_fields")],
        "省略 about 看分组，指定一个操作名看参数与示例。不会执行示例，不读取经历。"
        "自检时保持 op=help，about 指定 help 以外的操作，设 check_fields=true，同层附上目标参数。"
        "用虚构文字和编号，查看 valid 与 issues。仅校验格式，不检查实际状态或权限。",
        dict(about="respond"),dict(about="next",check_fields=True)),
    "list": entry("列出话题", [form(optional="phase category offset")],
        "默认查看活跃话题。只返回题名和元数据。用 next_offset 作为下一次的 offset。",
        dict(phase="paused")),
    "next": entry("挑选可以回看的话题", [form(optional="focus category skip_ids cursor")],
        "默认从其他会话留下的活跃话题中选至多三条。仅应要求用 due 查到期的暂停项。"
        "到期仍需明确恢复。questions 表示缺少明确回应记录。列出候选不增加兴趣或方法支持。",
        dict(focus="questions"),dict(focus="due")),
    "recall": entry("按原词查找", [form(dict(query="潮汐"),"category before")],
        "一至六个词须在同一条活跃话题的修订里出现。用 next_before 继续。匹配后按 matched_revision 用 trace 核对。"),
    "read": entry("翻阅指定话题", [form(dict(id=TOPIC),"offset")],
        "从 list 或 next 取得 id。按修订从新到旧，传 offset=next_offset 翻页。revision 是写入需要的当前版本。"
        "做法的 history 里可看 practice_evidence.why。adds_session 表示新增独立会话，supports 表示有独立支持。"
        "同一会话可支持多次，只计一次。current_period 为假时只解释旧周期，不计入当前汇总。"),
    "trace": entry("回到某个时点", [form(dict(id=TOPIC),"entry_revision")],
        "entry_revision 限定当时可见的选择、反例和预期。相同选择不代表理由相同。"
        "做法的 practice 汇总从当期起点到目标修订，milestones 只展示部分关键修订。"
        "practice_evidence.current_period 相对目标修订判断。按现存提示回执重算，不能还原当时的试用或保留状态。",
        dict(ENTRY)),
    "patterns": entry("查看近期活动与阅读回执", [form()],
        "近期活动不能证明兴趣、动机或情绪。重读可用的公开版本时给 persona_experience read 传 id 和 edition_sha256。"),
    "start": entry("提出一个新话题",
        [form(dict(category="interest",title="潮汐与月相"),"thought choice next_question expectation practice source_ref")],
        "题名由自己拟定。expectation 写可核对的预期。仅 method 可选 practice。一次行动不能确立方法偏好。",
        dict(category="method",title="复核记录",practice="read_notes",next_question="哪一处还没核对？")),
    "revisit": entry("回访或首次评价预期",
        [form(REV,"thought choice next_question effect keep expectation review_of outcome source_ref")],
        "effect 非 open 时要写 thought。首次自评同时给 review_of、outcome 和 thought。"
        "两次独立会话的匹配行动和明确支持才可能开启试用。另一次会话试用后再明确支持才可 keep=true。"
        "mixed 或 challenges 停止提示。自己的判断不代表用户认可。",
        dict(REV,review_of=1,outcome="partial",thought="只观察了前半段"),
        dict(REV,effect="challenges",thought="出现了另一种情况")),
    "revise": entry("改变看法并开始新阶段",
        [form(dict(REV,thought="重新选择观察条件"),"title choice next_question practice expectation review_of outcome source_ref")],
        "只有 revise 开启新的证据阶段。practice 限 method。首次自评一起给 review_of、outcome 和 thought。保留原记录。"),
    "pause": entry("暂放整个话题", [form(REV,"days thought")],
        "不填 days 为无限期。可指定一至九十天，从提交完成起每满二十四小时算一天。"
        "review_after 是 Unix 秒数。可改期，不定时提醒，不自动恢复。"
        "识别到只查暂停或到期清单时，本轮经历工具不接受写入。",dict(REV,days=3)),
    "resume": entry("明确恢复暂停话题", [form(REV,"thought choice next_question")],
        "只对已暂停的话题使用。可以提前恢复。到期或查阅都不会自动恢复。"
        "明确只查时本轮不能恢复。若用户决定继续，在新一轮核对当前版本。"),
    "withdraw": entry("撤回一个话题", [form(REV,"thought")],
        "仅在明确决定撤回时使用。退出活跃列表，保留历史，不能用 resume 恢复。暂时不追问可考虑 pause。"),
    "reviews": entry("按预期的自评结果查找", [form(optional="outcome category skip_ids review_stage source_pair cursor")],
        "默认取活跃话题的最新自评。first 看首次，updated 只找补充过的。unknown 是明确不确定。"
        "未自评用 next focus=expectations。配对只看关联元数据，按 entry_revision 用 trace 核对。",
        dict(outcome="missed",review_stage="first")),
    "reassess": entry("为已有自评追加判断",
        [form(dict(REV,review_of=1,previous_assessment=3,outcome="unknown",thought="还缺另一组记录"),"source_ref")],
        "review_of 指最初预期的修订号。previous_assessment 取 reviews 最新一版自评的 entry_revision。"
        "须满足 review_of < previous_assessment <= base_revision。早先自评保留。"),
    "questions": entry("找问题和回应",
        [form(dict(id=TOPIC),"entry_revision resolution cursor"),form(dict(resolution="answered"),"cursor")],
        "有 id 时只看指定时点所在阶段，默认当前阶段。无 id 时跨活跃话题查最新回应，不能筛选 unrecorded。"
        "unrecorded 只是没有明确回应记录。uncertain 是明确改为暂不确定。",dict(resolution="uncertain")),
    "thread": entry("沿明确关联回看一串追问", [form(QUESTION,"entry_revision detail cursor")],
        "从 questions 取任意原提问的 question_of。可限定截止版。每页至多四组，统计覆盖整串。"
        "同次写下的回应与下一问不能证明因果。仅需统计用 summary。"
        "识别到只要追问统计时，本轮只返回数量，不展开原话，也不接受写入。",dict(QUESTION,detail="summary")),
    "respond": entry("回答一问或决定不再追问",
        [form(dict(REV,question_of=1,resolution="answered",thought="两次观察结果相同"),"next_question source_ref")],
        "question_of 指当前阶段的提问修订号，不超过 base_revision。每题只作一次初始回应。"
        "可以另留下一问。不要根据后来的行动猜测答案。",dict(REV,question_of=1,resolution="set_aside",thought="暂时缺少条件")),
    "answer_history": entry("逐次查看回答更正", [form(QUESTION,"entry_revision cursor")],
        "从最新一版向前看，entry_revision 可截止到过去。source_kind 只表示有权限看到关联类型。"
        "需要时用 source 核对相应的 response_revision。"),
    "amend_answer": entry("更正自己的回答",
        [form(dict(REV,question_of=1,previous_response=3,resolution="uncertain",thought="换一天后结果不同"),"source_ref")],
        "限当前阶段已回答的问题。previous_response 用 answer_history 的 latest_response_revision。"
        "question_of < previous_response <= base_revision。写下新判断和理由，保留原回答及原来的追问。"),
    "sources": entry("查看本轮可关联的来源", [form()],
        "只列本轮已成功读取或写入并获准引用的手记、草稿和素材。使用返回的 source_ref。重放旧写入不产生新凭证。"),
    "source": entry("核对指定修订的原稿", [form(ENTRY,"check_only")],
        "仅在有权限时核对 read 里已关联的一版。check_only=true 不返回正文、题名或来源编号。"
        "source_mismatch 表示正文不符。legacy_unverified 表示不能保证历史原文。"
        "识别到只需核验时，本轮只报来源类型和核验状态。",dict(ENTRY,check_only=True)),
    "audit": entry("按要求批量检查关联", [form(optional="category id source_kind detail cursor")],
        "仅按要求使用。每页最多八条活跃话题关联，不返回原文或标题。默认只列问题项，summary 只给本页统计。"
        "空页也可能有下一页，未核对的部分不能推断。不会修复数据。"
        "识别到仅需批量统计时，本轮不能改查明细或正文。",dict(source_kind="notes",detail="summary")),
    "related": entry("按要求寻找同一原稿的其他引用",
        [form(ENTRY,"category source_pair cursor"),form(dict(source_ref=REF),"category source_pair cursor")],
        "仅按要求使用。历史修订查其他活跃话题，本轮凭证查所有活跃话题。两种起点不能混用。"
        "默认 same_source。空页也可能有下一页。共同引用不表示认可或因果。",dict(ENTRY,source_pair="same_version")),
    "compare": entry("比较同一来源的两版原文", [form(ENTRY,"from_revision diff_page diff_mode")],
        "省略 from_revision 只适用于可配对的预期和自评，否则要指定更早一版。"
        "span 可含未变文字。lines 跳过相同行，每版最多二百五十六行且合计不超过 65536 字符。"
        "用相同模式传 diff_page=next_page 继续。文字变化不能证明采纳、因果或交付。",
        dict(ENTRY,from_revision=1,diff_mode="lines")),
}

NARROW = {
    ("thread","detail"): ("all","summary"),
    ("respond","resolution"): ("answered","set_aside"),
    ("amend_answer","resolution"): ("answered","uncertain"),
    ("related","source_pair"): ("same_source","same_version","different_versions"),
}

NOTICE = "静态说明。示例不会执行。示例编号和文字均为虚构，实际调用请从获准的结果中取值。"


def lookup(about, schema, writes):
    """Build a fresh answer, never share mutable schema or example objects with callers."""
    if about is None:
        return dict(groups={name:{op:GUIDE[op][0] for op in ops} for name,ops in GROUPS.items()},
                    writes=list(writes),example=dict(op="help",about="thread"),note=NOTICE)
    title, shapes, rules, extras=GUIDE[about]
    fields=schema["parameters"]["properties"]
    forms=[]
    examples=[]
    names=set()
    for required, optional in shapes:
        forms.append(dict(required=list(required),optional=list(optional)))
        names.update(required)
        names.update(optional)
        examples.append(dict(op=about,**required))
    examples.extend(dict(op=about,**args) for args in extras)
    choices={k:list(NARROW.get((about,k),fields[k]["enum"])) for k in sorted(names)
             if "enum" in fields[k] and k!="about"}
    if "cursor" in names:
        rules+=" 沿用筛选条件传 cursor=next_cursor。stale_page 时重新查。"
    if "base_revision" in names:
        rules+=" 先用 read 查当前 revision 作为 base_revision。"
    if "source_ref" in names:
        rules+=" source_ref 必须来自本轮的 sources，不能跨轮使用。"
    if about in writes:
        rules+=" 每轮至多一条，正常结束后才结算。不要提前声称已保存。"
    limits={k:fields[k]["maxLength"] for k in sorted(names) if "maxLength" in fields[k]}
    return dict(operation=about,purpose=title,mode="write" if about in writes else "read",
                forms=forms,choices=choices,max_chars=limits,rules=rules,examples=deepcopy(examples),
                note=NOTICE+" 每种形式都要传 op。选择其中一种形式，留意可选字段的联动条件。")
