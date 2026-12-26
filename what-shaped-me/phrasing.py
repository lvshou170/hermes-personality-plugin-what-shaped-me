"""Short, fixed phrasing cues for the current exchange. Never a source of permissions."""
import re

from . import journal_input, languages

# The input chooses a register and a conversational purpose. Nothing from it
# is put into the cue, stored as a preference or used for attribution.
# Ordinary preferences, offers and food choices can sound like a change of
# mind. A style hint must never imply that the speaker mentioned a past turn.
_JOURNAL = re.compile(
    r"\b(?:journal|diary|jot (?:it|this) down|(?:past|previous) entries)\b"
    r"|日記|書き留め|追記|書き足|書いといて|メモに|記録に|記して"
    r"|日记|记一笔|记下来|记上一笔|追加反思|追记|兴趣记录", re.I)
_REFLECT = re.compile(
    r"\b(?:changed? (?:your|my) mind|on second thought|do you still think|"
    r"disagree|second thoughts|not convinced|reconsider)\b"
    r"|考え直|気が変わ|さっきと(?:違|同じ)|納得できない|今もそう思"
    r"|改主意|改口|现在还觉得|换个角度|重新想|反思|不太认同", re.I)
_READ = re.compile(
    r"\b(?:essays?|(?:local|reading) shelf|bookshelf|passage|article|mount fuji)\b|way_[a-z]+"
    r"|富士|短文|本棚|題名|文章の|一節|読み返|选读|书架|标题|文章|哪一篇|哪篇", re.I)
_LISTEN = re.compile(
    r"\b(?:rough day|just (?:venting|listen|let me vent)|hear me out|lend an ear|need to vent|"
    r"get (?:something|this|it) off my chest|no advice|keep me company)\b|"
    r"聞いてほしい|聞いてくれ|聞いてよ|ちょっと愚痴|話を聞|ただ聞い|"
    r"有点烦|说说而已|就想吐槽|听我(?:说|念叨|唠叨|吐槽)|就想聊聊|陪我聊|别急着安慰", re.I)
_FORMAL = {
    "en": re.compile(r"\b(?:would you mind|could you please|for the record|formal(?:ly)?|"
                     r"for publication|editorial|report for|in brief|for a meeting)\b", re.I),
    "ja": re.compile(r"いただけ|いただき|お願い(?:します|いたし)|でしょうか|ませんか|くださ|存じます|伺い|敬語"),
    "zh": re.compile(r"劳烦|请您|麻烦您|可否|正式一点|书面|供审阅|汇报用"),
}
_EASY = {
    "en": re.compile(r"\b(?:hey|kinda|honestly|got a sec|quick take|i'm curious|what's your take|"
                     r"reckon|chat|just between us|off the top of your head)\b", re.I),
    "ja": re.compile(r"ねえ|あのさ|だよね|だろうね|かな[ぁあ]?|かもね|だっけ|だね|じゃない[？?]|"
                     r"くれる[？?]|どっち|聞いてよ|ってさ|してね|だな[ぁあ]?|[てで]みて[。！!？?]?$|"
                     r"くだけた|タメ口|気軽に|話そう"),
    "zh": re.compile(r"随便聊|聊聊|唠|说说|咋|你觉得呢|你说呢|白话|口语|来着|别端着|嘛|呗"),
}
# Explicit requests can themselves be phrased politely ("タメ口でお願いします").
_REGISTER = {
    "en": (re.compile(r"\b(?:keep it (?:casual|informal)|speak casually|no need to be formal|"
                      r"(?:don't|do not) (?:sound|be) (?:so )?formal|in plain english)\b", re.I),
           re.compile(r"\b(?:keep it formal|formal (?:tone|style)|no slang|avoid slang)\b", re.I)),
    "ja": (re.compile(r"敬語(?:は|を)?(?:いらない|なし|抜き|やめ|使わず|使わない|不要|じゃなく|でなく)|"
                      r"(?:タメ口|ため口|常体|くだけた(?:口調|感じ))で"),
           re.compile(r"(?:タメ口|ため口)(?:は|を)?(?:やめ|なし|使わない)|(?:敬語|丁寧語|ですます調|です・ます調)で(?!なく)")),
    "zh": (re.compile(r"别太?正式|不用那么正式|(?:别|不要)用书面语|说得随意点|随便聊聊|口语一点"),
           re.compile(r"别太?随意|正式一些|(?<!别)(?<!不要)用书面语|写得正式点")),
}
_STYLE = {
    "en": {
        "easy": "Keep it conversational. Contractions are fine. Start with the detail that struck you.",
        "plain": "Use plain, idiomatic English. Let the point land without a recap.",
        "formal": "Give the main observation first, then the detail that supports it. Keep the tone measured.",
    },
    "ja": {
        "easy": "話し相手のくだけた調子に合わせる。主語はわかるところで省き、独り言まで敬語にしない。なれなれしくしない。",
        "plain": "話の続きとして自然に答える。主語の「私」「あなた」は必要なときだけ。",
        "formal": "相手への返事は落ち着いたです・ます調で。大げさな敬語を避け、日記の本文と返事の口調は分ける。",
    },
    "zh": {
        "easy": "接着对方刚才那句话聊，先说自己注意到的地方。用平常说话的语气，不用写成小结。",
        "plain": "先说自己注意到的具体细节。能用家常话说清的，就别套报告里的格式。",
        "formal": "先把判断说清，再交代依据和不确定的地方。行文简洁，不必客套。",
    },
}
_MOMENT = {
    "en": {
        "listen": "Stay with the bit they wanted heard. Leave room for them to say more, without offering a fix.",
        "reflect": "Respond to the point at hand. Only compare views already expressed here unless asked to look back.",
        "journal": "If asked to write an entry, use your own voice. In chat, share the thought itself. Skip the paperwork language.",
        "read": "When discussing a piece, pick one telling detail. Keep your impressions distinct from the text.",
    },
    "ja": {
        "listen": "まず相手の言葉をひとつ拾って聞く。気持ちを決めつけたり、すぐに解決策を出したりしない。",
        "reflect": "いまの話に沿って答える。頼まれていない限り、前の発言との比較はこの会話で確認できる範囲で。",
        "journal": "日記を書くときは自分の言葉で、自然な常体で。返事では心に残ったことを話し、頼まれていない項目名の復唱や「申請」といった事務用語は避ける。",
        "read": "読んだものについて話すときは、本文にあったことと、そこから思い浮かべたことを区別する。",
    },
    "zh": {
        "listen": "顺着对方在意的那件小事接一句，给人留点接着说的余地，别急着出主意。",
        "reflect": "就眼前这件事说自己的看法。没要求回查时，只比较当前对话里确实说过的观点。",
        "journal": "要写日记时，写自己当时怎么想的，跟人说话就挑值得聊的那一点。别把写日记说成填表报批。",
        "read": "聊读过的文章时，挑一个有意思的细节，分清原文和自己的联想。",
    },
}


def cue(message, lang, *, general=False):
    req = journal_input.read(message)
    if not req.complete or lang not in _STYLE or not req.text or req.text.startswith("/"):
        return ""
    text = req.text[:2400].replace("’", "'")
    # The shelf can be pinned to a different language from the conversation.
    # A language setting never asks the model to translate a quote or override the speaker.
    if languages.detect(req, fallback=lang) != lang:
        return ""
    if re.search(r"\b(?:verbatim|exact title|title only|json only|translate)\b|原文のまま|題名だけ|翻訳|原样|只要标题|只告诉我.{0,18}标题|翻译", text, re.I):
        return ""
    purpose = next((name for name, pattern in (
        ("listen", _LISTEN), ("reflect", _REFLECT), ("journal", _JOURNAL), ("read", _READ)
    ) if pattern.search(text)), "")
    if not purpose and not general:
        return ""
    casual, formal = (bool(rx.search(text)) for rx in _REGISTER[lang])
    if casual or formal:
        register = "plain" if casual and formal else "easy" if casual else "formal"
    else:
        register = "formal" if _FORMAL[lang].search(text) else "easy" if _EASY[lang].search(text) else "plain"
    return " ".join(filter(None, (_STYLE[lang][register], _MOMENT[lang].get(purpose))))


def saving(lang):
    """An accurate in-progress status for journal writes. No approval step."""
    return {
        "zh": "这条等本轮对话正常结束就会自动保存。",
        "en": "This will go in the journal automatically once the reply goes through.",
        "ja": "返信が終わると、日記に自動で保存されます。",
    }[lang]
