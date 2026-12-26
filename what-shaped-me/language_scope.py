"""Additional EN/JA turn restrictions. They never depend on the chosen UI language."""
import re
import unicodedata


def clean(text):
    text = unicodedata.normalize("NFKC", text).lower().replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", re.sub(r"[\u200b\u200c\u200d\ufeff]", "", text))


def japanese(text):
    return re.sub(r"\s+", "", text)


_NEG = (r"\b(?:do(?:es)? not|don'?t|never|must not|mustn'?t|shouldn'?t|should not|"
        r"please no|no need to|avoid|stop|refrain from|without|i (?:do not|don'?t) want (?:you )?to)\s+"
        r"(?:(?:ever|please|automatically|also|try to|go (?:and|back and)|actually|even|ever again|just) ){0,3}")
_WRITE = (r"(?:record(?:ing)?|sav(?:e|ing)|stor(?:e|ing)|log(?:ging)?|writ(?:e|ing)(?: down)?|"
          r"keep(?:ing)?|remember(?:ing)?|retain(?:ing)?|memori[sz](?:e|ing)|not(?:e|ing)(?: down)?|"
          r"add(?:ing)?|put(?:ting)?|persist(?:ing)?|archiv(?:e|ing)|commit(?:ting)?|journal(?:ing)?|mak(?:e|ing) (?:a )?(?:record|note) of)")
_RETRIEVE = (r"(?:recall(?:ing)?|retriev(?:e|ing)|refer(?:ring)? to|access(?:ing)?|look(?:ing)? (?:at|up|back(?: at)?|through|into)|"
             r"consult(?:ing)?|read(?:ing)?|search(?:ing)?|check(?:ing)?|fetch(?:ing)?|load(?:ing)?|open(?:ing)?|"
             r"bring(?:ing)? (?:up|back)|us(?:e|ing)|revis(?:it|iting)|review(?:ing)?|draw(?:ing)? (?:on|from)|"
             r"rely(?:ing)? on|mention(?:ing)?|quot(?:e|ing)|go(?:ing)? (?:through|back to)|pull(?:ing)? up)")
_MEMORY = (r"(?:memor(?:y|ies)|history|histories|chat(?:s| history)?|conversation(?:s)?|"
           r"records?|entries|entry|journals?|diar(?:y|ies)|notes?|notebooks?|past|previous context|"
           r"prior context|logs?|old data|earlier context|past context|transcripts?|archives?|recollections?|"
           r"previous (?:messages?|sessions?|turns?|discussions?|exchanges?|interactions?|topics?)|"
           r"(?:old|prior|past|earlier) (?:messages?|sessions?|turns?|discussions?|interactions?|topics?))")
_GAP = r"[^.!?;。！？；]{0,76}?"
_SAVE_OBJECT = (r"(?:this (?:conversation|chat|exchange|session|turn|interaction|message|information|detail|discussion|part|request|"
                r"prompt|down|in|to|as|for|at)|this(?=\s*(?:$|[.!?,;]|please\b|and\b|or\b))|it\b|what i|"
                r"anything|anything else|anything from|any of this|(?:the |our |my |these |your )?(?:previous |last |earlier |current )?"
                r"(?:conversation|chat|turn|message|details?|information|discussions?|session|exchange|data|notes?)|"
                r"a (?:record|note|copy|log|memory)|(?:a |an |any )?(?:journal entr(?:y|ies)|memories|memory))")
# Bind a single negation to both actions in "do not record or recall ...".
_JOIN = r"\s*(?:,\s*)?(?:or|and|nor)\s+"
_EN_WRITE = re.compile(
    _NEG + _RETRIEVE + _JOIN + _WRITE + r"\b"
    r"|\bno (?:recall|retrieval)" + _JOIN + r"(?:recording|saving|logging)\b|"
    + _NEG + _WRITE + r"\b(?:\s+(?:down |any of |any |the )?" + _SAVE_OBJECT + r"\b|"
    + _GAP + r"\b(?:in(?:to)?|to|as|for|on) (?:a |any |the |my |your |long.term |a new ){0,3}"
    r"(?:memor(?:y|ies)|journal|diary|history|notes?|record|logs?|later|future use)\b"
    r"|(?=\s*(?:$|[.!?,;]|or\b|and\b|please\b)))"
    r"|\b(?:no|disable) (?:more |new |automatic )?(?:recording|logging|saving|memory writes?|journal entries|journaling|notes|storage)\b"
    r"|\b(?:keep|leave) (?:this|it|our conversation) (?:off the record|out of (?:your |my |the )?(?:memory|journal|notes|history))"
    r"|\b(?:off the record|off-the-record|forget (?:this|what i (?:just )?said)|do not make a note|don'?t make a note)\b"
    r"|\b(?:this|it|this (?:message|conversation|chat|turn)) (?:is |must |should |shall )?not (?:to )?be (?:saved|recorded|stored|logged|remembered)\b")
_EN_READ = re.compile(
    _NEG + _WRITE + _JOIN + _RETRIEVE + r"\b"
    r"|\bno (?:recording|saving|logging)" + _JOIN + r"(?:recall|retrieval)\b|"
    + _NEG + _RETRIEVE + r"\b" + _GAP + r"\b" + _MEMORY + r"\b"
    r"|" + _NEG + r"(?:recall|retrieve|look back|remember (?:our |the )?(?:past|earlier|previous))(?=\s*(?:$|[.!?,;]|please\b|what we\b|anything\b))"
    r"|\b(?:no (?:memory )?(?:recall|retrieval|lookups?)|ignore (?:my |the |our )?(?:previous|past|earlier|prior) (?:messages|conversations|chats|notes|context))\b"
    r"|\b(?:do not|don'?t|never) (?:use|access|retrieve|recall|look up) (?:anything|what we discussed) (?:from )?(?:before|the past|earlier)\b")

# Keep the Japanese verb and its negation together. The noun 記録 alone can be
# the object of a lookup, which must not also be classified as a write refusal.
_J_WRITE = re.compile(
    r"(?:記録|保存|記憶|メモ)(?:したり|も)[、,]?(?:記録|保存|記憶|メモ|参照|検索)(?:したり|も)しな(?:い|く)"
    r"|(?:この会話|このターン|今回)(?:の中)?だけにして"
    r"|(?:記録|保存|記憶|メモ|記載|登録|書き込み|ログ|記帳|学習)(?:には|は|を|も|に)?"
    r"(?:一切|絶対に|自動で|もう|今回だけ)?(?:しな(?:い|く)|しません|しちゃ(?:だめ|ダメ)|するな|するのはやめ|"
    r"やめて|やめる|控え|せず|禁止|不要|なし|されない|に残さない)"
    r"|(?:残さ|書き込ま|書き残さ|覚え|おぼえ|記さ|とどめ|記憶に留め|記憶にとどめ|保存しておか|メモしておか)(?:ておか)?(?:ない|なく|ず)"
    r"|(?:記録|メモ|ログ)(?:を|は)?(?:取ら|とら|付け|つけ|残さ)(?:ない|ず|なく)"
    r"|(?:記録|記憶|保存|メモ|ログ|日記|ノート|履歴|メモリ|メモリー).{0,12}?(?:追加|書か|入れ|載せ|残さ|残し|登録|記入|書き留め)(?:し)?(?:ない|ず|なく)"
    r"|(?:この(?:会話|話|内容|やりとり)|今の話)(?:は|を)?忘れて")
_J_READ = re.compile(
    r"(?:思い出さ|思いださ|振り返ら|読み返さ|呼び出さ|想起し)(?:ない|なく|ず)"
    r"|(?:記憶|履歴|記録|メモ|ノート|日記|ログ|過去|今まで|会話|チャット|以前|前の|前回|昔の|これまで|過去ログ|メモリ|古い|会話履歴|やりとり)"
    r"[^。！？；]{0,28}?(?:(?:参照|検索|閲覧|利用|確認|使用|引用|取得|参酌|再生|アクセス|読み込み|開示|想起|振り返り|言及)"
    r"(?:は|を|も|したり)?(?:しない|せず|するな|なし|禁止|しなく|不要|しません)|"
    r"(?:見|読ま|開か|探さ|調べ|使わ|振り返ら|たどら|遡ら|持ち出さ|読み込ま|引き出さ|触れ|頼ら|取り出さ|さかのぼら|参照させ)"
    r"(?:ない|ず|なく)|(?:見る|読む|使う|開く)な)")
_JA_PRESENT = re.compile(r"[ぁ-ゟァ-ヿ]|記録|記憶|履歴|閲覧|参照|記入|読書|一時停止")


def refuses(text, *, write):
    value = clean(text)
    if (_EN_WRITE if write else _EN_READ).search(value):
        return True
    return bool(_JA_PRESENT.search(value) and (_J_WRITE if write else _J_READ).search(japanese(value)))


def lookup(text, scope):
    t = clean(text)
    if not re.search(r"[a-z]{2}|[ぁ-ヿ]", t):
        return scope()
    source = re.search(r"\b(?:sources?|citations?|originals?|editions?|drafts?)\b|出典|原文|出所|引用元|版の|原稿|ソース",t)
    batch = re.search(r"\baudit\b|batch check|一括|まとめて検証|監査",t)
    thread = re.search(r"\b(?:threads?|follow.ups?|questions?|responses?|answers?)\b|一連の|スレッド|追問|質問|回答",t)
    counts = re.search(r"\b(?:only|just)\b.{0,24}\b(?:counts?|numbers?|statistics|stats|summary|totals?)\b|"
                       r"\b(?:counts?|numbers?|statistics|stats|summary|totals?) only\b|"
                       r"(?:件数|統計|合計|要約|数|概要|まとめ)(?:を|が)?(?:だけ|のみ)",t)
    hidden = re.search(r"(?:no |without |don'?t |do not |never ).{0,30}\b(?:text|body|content|quotes?|details?|full entries|original)\b|"
                       r"(?:詳細|本文|内容|原文|明細).{0,10}(?:表示しない|見せない|開かない|出さない|不要|なし|隠し|含めない)",t)
    check = re.search(r"\b(?:just|only) (?:verify|check|validate)\b|\b(?:check|verification|integrity) only\b|"
                      r"(?:確認|検証|照合)(?:を|する)?(?:のみ|だけ)",t)
    if counts or hidden or ((source or batch) and check):
        permitted=set()
        if thread:permitted.add("thread")
        if batch or (counts and source and not thread):permitted.add("audit")
        if source and not (batch or thread or counts):permitted.add("source")
        if counts and not (source or batch or thread):permitted.update(("audit","thread"))
        return scope(True,frozenset(permitted))
    readonly = re.search(r"\bread[ -]?only\b|\b(?:no changes|do not (?:change|edit|modify|update)|don'?t (?:change|edit|modify|update))\b|"
                         r"読み取り専用|閲覧のみ|変更しない|書き換えない|変更せず",t)
    return scope(bool(readonly))


def paused(text, scope):
    t=clean(text)
    if not re.search(r"[a-z]{2}|[ぁ-ヿ]",t):
        return scope()
    due=bool(re.search(r"\bdue\b|期限|期日|見直し時期",t))
    context=due or re.search(r"\b(?:paused|deferred|postponed|on hold|snoozed)\b|保留|一時停止|延期|中断中",t)
    if not context and not re.search(r"\btopics?\b|話題|テーマ",t):
        return scope()
    denied=set()
    for op,en,ja in (("resume","resume|restart|reactivate","再開|復帰"),
                     ("withdraw","withdraw|delete|remove","撤回|取り下げ|削除"),
                     ("pause","pause|defer|reschedule|postpone|extend","延期|延長|一時停止|変更|保留")):
        if re.search(_NEG+r"(?:(?:resume|withdraw|pause|postpone|reschedule)(?:, | or | and )){0,2}(?:"+en+r")\b",t) or re.search(
                "(?:"+ja+")(?:は|を)?(?:しない|せず|ない|禁止|不要|するな)",t):
            denied.add(op)
    no_lookup=bool(context and (re.search(_NEG+_RETRIEVE,t) or re.search(r"(?:見ない|開かない|一覧にしない|表示しない|確認しない)",t)))
    browse=re.search(r"\b(?:list|view|see|check|show|read|which|any|browse|count|what)\b|確認|見せ|一覧|見たい|表示|教えて|調べ|どれ|何件",t)
    only=re.search(r"\b(?:only|just|without changes|read.only)\b|だけ|のみ|変更せず",t)
    action=re.search(r"\b(?:then |please |now )(?:resume|postpone|reschedule|withdraw)\b|(?:次に|その後|今すぐ)(?:再開|延期|撤回)",t)
    view=("due" if due else "paused") if context and (no_lookup or (browse and (only or not action))) else ""
    return scope(view,frozenset(denied),no_lookup)
