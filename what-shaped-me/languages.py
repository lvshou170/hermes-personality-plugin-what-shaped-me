"""Per-profile, per-session presentation. No message text is retained here."""
from collections import OrderedDict
from threading import RLock
import re
import unicodedata

from . import journal_input

CODES = ("zh", "en", "ja")
OPTIONS = ("auto", *CODES)
_NAMES = {
    "auto": ("auto", "automatic", "自动", "自动识别", "自動", "自動判定"),
    "zh": ("zh", "zh-cn", "中文", "简体中文", "chinese", "中国語"),
    "en": ("en", "en-us", "english", "英文", "英语", "英語"),
    "ja": ("ja", "ja-jp", "japanese", "日语", "日文", "日本語"),
}
_ALIASES = {alias: code for code, aliases in _NAMES.items() for alias in aliases}
_COMMAND = re.compile(
    r"(?:(?:来路|來路|what shaped me|what-shaped-me|wsm)[\s:]*"
    r"(?:(?:切换|设置|切換|set )?(?:语言|言語|language|lang)(?:切换|设置|を|は|設定|変更)?)"
    r"|(?:设置|切换)来路语言|(?:set |change |switch )?(?:the )?(?:what shaped me|wsm) language)"
    r"(?:\s*(?:to\b|为|成|到|に|[:=]))?\s*"
    r"([a-z-]{2,12}|[一-鿿]{2,5})(?:に(?:変更|設定)(?:して(?:ください)?)?)?[。.!！]?", re.I)
# Natural language aliases still require the plugin name and a whole command.
_NATURAL = re.compile(
    r"(?:(?:please )?(?:switch|set) (?:what shaped me|wsm) to (english|chinese|japanese|auto(?:matic)?)"
    r"|(?:来路|來路)[、, ]*(?:を)?(日本語|英語|中国語|自動判定)(?:にして(?:ください)?|に戻して(?:ください)?|でお願い(?:します)?)"
    r"|来路[，, ]*(?:请)?(?:换成|切到|切回|改用|用)(中文|英文|英语|日文|日语|自动识别))"
    r"[.。!！]?", re.I)
_KANA = re.compile("[ぁ-ゟァ-ヿー]")
_HAN = re.compile("[㐀-鿿]")
_WORD = re.compile(r"\b[A-Za-z]{2,}\b")
_URL = re.compile(r"https?://\S+|[\w.-]+_[\w.-]+|\b[A-Fa-f0-9]{16,}\b")


def command(value):
    """Only a complete, standalone instruction can set a preference."""
    if not isinstance(value, str) or len(value) > 100:
        return None
    text = unicodedata.normalize("NFKC", value).strip()
    natural = _NATURAL.fullmatch(text)
    if natural:
        return _ALIASES[next(part for part in natural.groups() if part).casefold()]
    m = _COMMAND.fullmatch(text)
    return _ALIASES.get(m[1].casefold()) if m else None


def detect(value, fallback="zh"):
    visible = journal_input.read(value)
    if not visible.complete:
        return fallback
    text = _URL.sub(" ", unicodedata.normalize("NFKC", visible.text))
    if _KANA.search(text):
        return "ja"
    han = len(_HAN.findall(text))
    words = len(_WORD.findall(text))
    if han:
        if words >= 4 and words >= han * 2:
            return "en"
        if fallback == "ja" and re.fullmatch(r"\s*(?:了解|確認|続行|再開|探索|検証|質問|検索|同意|詳細|説明|保存|中止|完了|記録|一覧|履歴)[。.!?、 ]*", text):
            return "ja"
        return "zh"
    return "en" if words else fallback


class Languages:
    """Store only modes and the last detectable language. Keys are scoped by the caller."""
    def __init__(self):
        self._cache = OrderedDict()
        self._lock = RLock()

    def get(self, key):
        with self._lock:
            return self._cache.get(key, ("auto", "zh"))

    def select(self, key, *, message=None, mode=None):
        with self._lock:
            selected, previous = self.get(key)
            if mode is not None:
                if mode not in OPTIONS:
                    raise ValueError("invalid_language")
                selected = mode
            elif message is not None:
                previous = detect(message, previous)
            self._cache[key] = (selected, previous)
            self._cache.move_to_end(key)
            while len(self._cache) > 512:
                self._cache.popitem(last=False)
            return previous if selected == "auto" else selected

    def current(self, key):
        selected, previous = self.get(key)
        return previous if selected == "auto" else selected

    def clear(self):
        with self._lock:
            self._cache.clear()


def confirmation(mode, lang):
    """Only a complete standalone setting command ends here, before inference."""
    if mode=="auto":
        return {"zh":"来路会跟着你说的语言自动切换。",
                "en":"What Shaped Me will follow the language you use in this chat.",
                "ja":"この会話では、話しかける言葉に合わせて来路の表示が切り替わります。"}[lang]
    label = {"zh": ("中文",)*3,
             "en": ("English",)*3, "ja": ("日本語",)*3}[mode][CODES.index(lang)]
    return {
        "zh": f"这次聊天，来路就用{label}。",
        "en": f"What Shaped Me will use {label} in this chat.",
        "ja": f"この会話では、来路を{label}で表示します。",
    }[lang]
