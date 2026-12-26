"""Ephemeral input for privacy restrictions, independent of the short voice-cue excerpt."""
from dataclasses import dataclass, field
import re

# Count original characters plus one per text boundary before removing quoted examples.
MAX_CHARS = 131072
MAX_PARTS = 1024


@dataclass(frozen=True, slots=True)
class Request:
    text: str = field(default="",repr=False)
    complete: bool = True
    spaced: str = field(default="", repr=False)


INCOMPLETE = Request(complete=False)
_DELIMITERS = {
    "\x60\x60\x60":"\x60\x60\x60", "~~~":"~~~", "\x60":"\x60",
    "“":"”", "「":"」", "‘":"’", "『":"』", '"':'"', "'":"'",
}
_OPEN = re.compile("|".join(re.escape(k) for k in _DELIMITERS))
_LABELS = frozenset(("暂停","暂放","暂缓","搁下","搁置","搁着","放一放","放下","到期","到时间",
                     "改期","延期","追问","问答","来源","原稿","正文","原文","手记","草稿","批量核验",
                     "记录","旧记录","历史记录","聊天记录","对话记录","经历","旧经历","经历库","日记","旧记忆","记忆","记忆库"))
_GAPS = re.compile(r"(?<=[\u3400-\u9fff])[\s\u200b\ufeff]+(?=[\u3400-\u9fff])")


def _visible(text):
    """Skip complete examples. An unfinished opening quote cannot hide the remaining directives."""
    text="\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">"))
    pieces=[]
    start=0
    missing=set()
    for match in _OPEN.finditer(text):
        if match.start()<start:
            continue
        token=match.group()
        closing=_DELIMITERS[token]
        if closing in missing:
            continue
        if token=="'" and match.start() and text[match.start()-1] in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ":
            continue
        end=text.find(closing,match.end())
        if end<0:
            # Every subsequent occurrence has the same missing closer. Don't rescan the tail.
            missing.add(closing)
            continue
        if token=="'" and "\n" in text[match.end():end]:
            continue
        pieces.append(text[start:match.start()])
        label=text[match.end():end] if end-match.end()<=4 else ""
        pieces.append(label if token not in ("\x60","\x60\x60\x60","~~~") and label in _LABELS else " ")
        start=end+len(closing)
    pieces.append(text[start:])
    return _GAPS.sub("","".join(pieces)).strip()


def read(value):
    """Read all supported text or signal that private operations must be withheld for this turn."""
    if type(value) is Request:
        return value
    if value is None:
        return Request()
    if isinstance(value,str):
        if len(value)>MAX_CHARS:
            return INCOMPLETE
        text=value
    elif isinstance(value,list):
        if len(value)>MAX_PARTS:
            return INCOMPLETE
        parts=[]
        used=0
        quoted_line=False
        for part in value:
            if not isinstance(part,dict):
                return INCOMPLETE
            kind=part.get("type")
            if kind not in ("text","input_text"):
                # Do not interpret captions, image metadata or attachment data as instructions.
                if not isinstance(kind,str):
                    return INCOMPLETE
                continue
            body=part.get("text")
            if not isinstance(body,str):
                return INCOMPLETE
            used+=len(body)+bool(parts)
            if used>MAX_CHARS:
                return INCOMPLETE
            # Hosts can split even an operation name or a fence across adjacent text chunks.
            # Keep a Markdown block quote from consuming the next independent text part.
            if parts and (quoted_line or body.lstrip(" \t").startswith(">")):
                parts.append("\n")
            parts.append(body)
            quoted_line=body.rsplit("\n",1)[-1].lstrip(" \t").startswith(">")
        text="".join(parts)
        # Adjacent English parts may split a word or omit a space between
        # words. Keep the original view and use a second one only for refusals.
        if any(a[-1:].isascii() and a[-1:].isalpha() and b[:1].isascii() and b[:1].isalpha()
               for a,b in zip(parts,parts[1:])):
            return Request(_visible(text), spaced=_visible(" ".join(parts)))
    else:
        return INCOMPLETE
    return Request(_visible(text))


def pair(submitted,current):
    """Both messages constrain this turn. Equal strings need a single pass."""
    first=read(submitted)
    if current is submitted or (type(current) is str and type(submitted) is str
                                and len(submitted)<=MAX_CHARS and current==submitted):
        return first,first
    return first,read(current)
