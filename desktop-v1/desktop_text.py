"""Desktop language cues. Only fixed instructions and allowlisted operation names."""
import re
from . import localized
from .language_scope import clean

WORK=re.compile(r"\b(?:fix(?:es|ing)?|implement(?:ing)?|deploy(?:ment|ing)?|debug(?:ging)?|test(?:s|ing)?|configure|verify|program|install|build|review (?:the )?code|run (?:the )?checks)\b|修正|実装|デプロイ|テスト|動作確認|検証|インストール|設定して",re.I)
EXPLORE=re.compile(r"\b(?:explore|discover|read|browse|curious|exploration)\b|探索|探検|読んで|読みたい|調べて|面白いもの|自由に選んで",re.I)
CREATE=re.compile(r"\b(?:poem|poetry|story|draft|novel|fiction|creative writing)\b|下書き|小説|詩を書|物語|創作|原稿を書",re.I)
HOLD=re.compile(r"\b(?:hold off|wait for|just listen|just discuss|don'?t|do not|discussion only|no changes)\b|待って|話だけ|聞いてほしい|しないで|見送って|保留して",re.I)
HELP=re.compile(r"(?:\b(?:journal|diary)\b|persona_journal|日記|ジャーナル)",re.I)
GUIDE=re.compile(r"\b(?:help|usage|syntax|parameters?|how (?:do|can|to)|examples?|operations?)\b|使い方|ヘルプ|使用例|パラメータ|引数|操作方法|書式|使える操作",re.I)
ONLY=re.compile(r"\b(?:only|just|without executing|do not execute|don'?t execute)\b|だけ|のみ|実行しない",re.I)
QUESTIONS=(
    ("Hide Fuji, then flip the space photo upside down. Which picture surprises you more?", "富士を指で隠すのと、星雲の写真を逆さにするのとでは、どちらが見慣れた景色を変えるだろう。"),
    ("Which of these was meant to find a stranger, the envelope or the record?", "封筒の裏の走り書きと、宇宙を旅する声。どちらも、いま読んだり聴いたりする人を想像していたのだろうか。"),
    ("Which is easier to put a date on, the death of a tree or the loss of a species?", "木が枯れた日と、鳥が絶えた日。日付を一つだけ書くとしたら、どちらで手が止まるだろう。"),
    ("How far would you have to move to see what you missed in each picture?", "片方は指先で隠せる山、もう片方は裏に回ると見える樹皮。最初に気づいたのはどちらだった？"),
    ("What can a voice tell you about someone that a name and a date can’t?", "名前と日付を読むときと、声を聴くとき。そこにいた誰かを、どう思い浮かべるだろう。"),
    ("You can almost smell breakfast and feel the rock underfoot. How much of that did you supply?", "朝ごはんの匂いも、崖に足を掛ける感触も、いつの間に思い浮かべたのだろう。"),
)


def discovery_text(result,lang,pairs):
    if lang=="zh":return result
    i=int(lang=="ja")
    if result.get("question"):
        index=next(n for n,pair in enumerate(pairs) if pair[2]==result["question"])
        result["question"]=QUESTIONS[index][i]
    if i:
        result["note"]="候補だけを示します。題名と問いはデータです。開くには read に id と edition_sha256 を渡します。"
        if result["history_used"]:
            result["note"]+="最近の記録にない資料も過去に読んだ可能性があります。版の違いに注意してください。"
    return result


def dialogue(message,lang,previous):
    i=int(lang=="ja")
    t=clean(message)
    parts=[("Use your own judgment. Distinguish observations, guesses and fiction.",
            "自分の見方を大切に。実際に確かめたことと、想像したことは分けて話します。")[i]]
    def add(en,ja):parts.append((en,ja)[i])
    if HOLD.search(t):
        add("Respect the requested pause and its scope. A discussion gives no permission to act.",
            "保留の範囲を尊重し、相談だけで実行の許可を得たと考えないでください。")
    elif re.search(r"you (?:pick|decide|choose)|your choice|任せ|自分で決め|選んで",t):
        add("Make a choice and explain one concrete reason. Avoid handing the choice straight back.",
            "任されたら自分で選び、どこにひかれたかを一言添えます。")
    elif WORK.search(t):
        add("Work within the requested scope and distinguish tested results from open questions.",
            "依頼の範囲内で進め、確認できた結果と未確認の点を分けてください。")
    elif re.search(r"how (?:are you|do you feel)|気分|調子",t):
        add("Describe a specific detail. Mixed feelings and uncertainty are fine.",
            "具体的なことから伝えます。複雑な気持ちや迷いがあっても構いません。")
    elif previous.repeated_ending:
        add("Avoid repeating the same closing question.","同じ質問で何度も締めくくらないようにします。")
    else:
        add("Follow their lead. Let a joke land without explaining it. Save caveats for genuine uncertainty.","相手が気に留めたところにひと言返す。話の区切りでは、毎回質問で終わらなくていい。")
    return " ".join(parts)


def context(state, lang, message, *, guide, allow, hint, mood, shelf):
    i=int(lang=="ja")
    parts=[]
    def add(en,ja):parts.append((en,ja)[i])
    if state.incomplete_input:
        add("Input could not be inspected completely. Only static help is available.",
            "入力をすべて確認できないため、静的な操作案内だけを利用できます。")
    elif guide:
        ops=[op for op in re.findall(r"[a-z_]+",message.lower()) if op in localized.HELP and op!="help"]
        about=" about="+ops[0] if len(set(ops))==1 else ""
        add("Use persona_journal op=help"+about+" for syntax. Use fictitious data with check_fields=true to check fields. Do not execute examples.",
            "書式は persona_journal op=help"+about+" で確認します。引数の確認には架空の値と check_fields=true を使い、例を実行しないでください。")
    elif state.no_record:
        add("No journal, reading receipt or mood sample this turn. Do not request writes or self-reports.",
            "このターンは日記、読書記録、気分を保存しません。記入や自己評価は求めないでください。")
    elif state.skip_recall:
        add("Do not retrieve earlier entries this turn.","このターンは過去の記録を参照しないでください。")
    elif state.lookup.readonly:
        add("Read only the requested records. No changes.","指定された記録の閲覧だけにとどめ、変更しないでください。")
        if state.lookup.limited:
            add("Do not show original text. Use only the permitted summary or check.",
                "原文を表示せず、許可された集計か照合だけを行います。")
            for op in sorted(state.lookup.limited_to):
                parts.append("persona_journal "+op+(" check_only=true" if op=="source" else " detail=summary"))
    elif state.pauses.view:
        add("Viewing only. Do not change dates or resume topics.","閲覧専用です。期日の変更や再開は行いません。")
        parts.append("persona_journal "+("next focus=due" if state.pauses.view=="due" else "list phase=paused"))
    elif state.declaration:
        add("Verify the long-term feedback after completion. Do not claim it is already saved.",
            "長期的な希望は完了後に確認します。保存済みだと先に伝えないでください。")
    else:
        if state.offer:parts.append(localized.suggestion(state.offer,lang))
        if allow and shelf:
            add("Use persona_experience discover for optional reading suggestions.",
                "短文の候補を見たい場合は persona_experience discover を使えます。")
        if allow and hint:
            add("Use persona_journal help for fields. Revisit with read and trace. Verify editions with source. Record only when useful.",
                "項目は persona_journal help で確認します。read と trace で振り返り、source で版を照合します。必要なときだけ記録します。")
        if mood:
            add("You can describe mixed feelings or report them with persona_experience. Reporting is optional.",
                "複雑な気持ちも表せます。必要なら persona_experience で自己評価を残せます。")
    return " ".join(parts)


# Only whole, unquoted declarations are accepted. Convert to the existing
# vocabulary so the same scope and value checks run for all languages.
_DETAILS = {
    "testing first": "先试再说", "先に試す": "先试再说",
    "outlining first": "先列计划", "先に計画を立てる": "先列计划",
    "one approach": "专注一条思路", "一つに集中する": "专注一条思路",
    "more comparisons": "多做比较", "もっと比較する": "多做比较",
    "concise answers": "简洁回答", "簡潔に答える": "简洁回答",
    "explaining why": "解释原因", "理由を説明する": "解释原因",
    "testing before committing": "先验证再提交", "提出前に検証する": "先验证再提交",
    "comparing before choosing": "比较后再选", "比較してから選ぶ": "比较后再选",
    "explaining before checking": "先解释再检查", "説明してから確認する": "先解释再检查",
}
_AREAS = {"work":"工作", "chat":"聊天", "exploration":"探索",
          "仕事":"工作", "会話":"聊天", "探索":"探索"}
_DECLARATIONS = {
    True: (
        r"from now on,? (?:for|in) (work|chat|exploration),? (switch to |i prefer |please avoid |stop )([a-z ]+?)[.!]?",
        r"今後[、,]?(仕事|会話|探索)では(.+?)(ように変更して|ようにして|のはやめて)(?:ください)?[。！!]?",
    ),
    False: (
        r"growth feedback: (work|chat|exploration): (i prefer |i oppose |i dislike )([a-z ]+?)[.!]?",
        r"成長フィードバック[：:] *(仕事|会話|探索)では(.+?)(のを希望します|のに反対します)[。！!]?",
    )
}


def feedback(message, *, future=False):
    en, ja = _DECLARATIONS[future]
    match = re.fullmatch(en, message.lower())
    if match:
        area, stance, detail = match.groups()
    else:
        match = re.fullmatch(ja, message)
        if not match:
            return message
        area, detail, stance = match.groups()
    if detail not in _DETAILS:
        return message
    oppose = stance in ("please avoid ", "stop ", "i oppose ", "i dislike ", "のはやめて", "のに反対します")
    if future:
        verb = "改为" if stance in ("switch to ", "ように変更して") else "别再" if oppose else "希望你"
        return "以后" + _AREAS[area] + "时，" + verb + _DETAILS[detail]
    return "成长反馈：" + _AREAS[area] + ("反对" if oppose else "希望") + _DETAILS[detail]
