"""EN/JA extensions to attribution. The existing Chinese table stays independent."""
import re
from .language_scope import clean

CARRY = re.compile(r"(?:go on|keep going|same as (?:before|last time)|do that again|続けて(?:ください)?|続きを(?:お願い)?|同じ(?:ように|で)|さっきの続き)[。!！. ]*",re.I)
INVITE = re.compile(r"\b(?:up to you|as you (?:like|wish)|anything you like|whatever (?:you|interests)|your call|"
                    r"(?:choose|pick|explore) (?:anything|whatever|something|for yourself|freely)|you can (?:choose|decide|pick)|go (?:and )?explore)\b"
                    r"|任せ(?:る|ます|た)|おまかせ|お任せ|好きな|好きに|自由に|自分で|選んで|決めて|どれでも|何でも|気になるもの|興味のある")
TARGET = re.compile(r"\b(?:about|on the subject of|topic is|focus on|research|read (?:me )?(?:the |this |that |a specific )|"
                    r"(?:the same|this|that|the last|the previous) (?:journal )?entry|"
                    r"the (?:journal )?entry you (?:just )?(?:wrote|created|added)|"
                    r"(?:re-?open|re-?read) (?:the|this|that|same) (?:short )?(?:essay|article|piece|text)|read (?:article|essay) (?:number |#)?\d|only (?:read|open))\b"
                    r"|(?:(?:この|その|あの|次の|さっきの|先ほどの|同じ)(?:短文|記事|文章|本|随筆|作品|エッセイ|日記|項目|記録|エントリー)|に(?:ついて|関する)|指定した|第.{1,3}篇|推薦した|だけを読)")
OPTIONAL = re.compile(r"\b(?:whether|if you (?:feel like it|want to|wish)|or not)\b|読むかどうか|読まなくて(?:も)?いい|読むかは")
METHODS = {
    "read_material": re.compile(r"\b(?:reread|re-read|reading|(?:re-?)?open (?:an? |the |this |that |the same )?(?:short )?(?:essay|article|piece|text)|look through (?:the |an? )?(?:essays?|articles?))\b"
                                r"|(?:読んで|読み(?:たい|ましょう|なさい|直し|返し|比べ|進め)|読む|閲覧し|読書|一読|(?:短文|記事|文章|本|随筆|エッセイ)(?:を|も|は)?(?:もう一度|再度|また)?(?:開いて|開き|開く|見て))"),
    "read_notes": re.compile(r"(?:日記|ノート|手記|メモ).{0,12}(?:見|読|開|振り返|確認)|\bdiar(?:y|ies)\b"),
    "open_draft": re.compile(r"(?:下書き|草稿|原稿).{0,10}(?:見|読|開|確認|戻)"),
    "check_work": re.compile(r"\b(?:validate|review the results|double.check|run (?:a |the )?checks?)\b|テスト|検証|動作確認|チェック|確認して"),
}


def extend(text, invited, directed, methods):
    if not re.search(r"[a-zA-Z]{2}|[ぁ-ヿ]", text):
        return invited, directed, methods
    t=clean(text)
    invited = invited or bool(INVITE.search(t))
    directed = directed or bool(TARGET.search(t))
    extra={code for code,pattern in METHODS.items() if pattern.search(t)}
    if "read_notes" in extra or "open_draft" in extra:
        if not re.search(r"文章|記事|短文|本を|資料|\b(?:essay|article|book|material)s?\b",t):
            extra.discard("read_material")
            if not re.search("[一-鿿]",t) or re.search("[ぁ-ヿ]",t):
                methods=methods-{"read_material"}
    methods=methods|extra
    if invited and not directed and OPTIONAL.search(t):
        methods=frozenset()
    return invited,directed,methods


def bare_subject(text):
    # A Japanese verb ending after 探索 or 研究 is not a named topic.
    return re.sub(r"(?:探索|研究)(?=し|する|をして)", " ", text)
