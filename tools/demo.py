"""Run a scripted reading in a temporary Hermes SDK TestHost.

From the source checkout, with hermes_sdk on the Python path, run
python -B -X utf8 tools/demo.py journal --lang en --color
or replace journal with choices. No model is involved.
"""
import argparse
from contextlib import contextmanager
from pathlib import Path
import runpy
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
WIDTH = 76

# Inputs mirror the three walkthroughs in docs/EXAMPLES*.md.
TEXT = {
    "zh": {
        "brand": "来路",
        "journal": "第一眼看见的是浪，后来呢？",
        "topic": "浪和山",
        "prompts": ("读《把富士山画小》", "再想想远处的山。", "改一下之前的看法。", "核对第一版的出处。"),
        "thoughts": ("最先抓住我目光的是浪。", "远处的富士山那么小，却能稳住整幅画。", "画得最大和最引人注意是两回事。"),
        "steps": ("初记", "反例", "修订"),
        "check": "首版引文", "revision": "当前版本",
        "choices": "谁提议读，谁挑了这一篇？",
        "requests": ("请读《把富士山画小》", "去读点东西，文章你挑。", "去探索，方向随你"),
        "labels": ("读哪篇", "要不要读", "计入会话", "阶段"),
        "results": {"user_directed": "由你指定", "open_invitation": "交给 Hermes",
                    "waiting": "等待 (waiting)", "trial": "试用 (trial)"},
        "note": "每种说法各试两次，每次都开一个新会话。",
        "footer": "示例输入 · 插件实际返回 · 未调用模型",
    },
    "en": {
        "brand": "What Shaped Me",
        "journal": "The wave caught my eye. Then I noticed the mountain.",
        "topic": "Wave and mountain",
        "prompts": ("Read the essay on Hokusai’s wave.", "What about the mountain?",
                    "Revise the first take.", "Check the original source."),
        "thoughts": ("The wave dominates.", "The small mountain anchors the scene.",
                     "Scale and attention can differ."),
        "steps": ("First take", "Counterpoint", "Revised take"),
        "check": "Source at r1", "revision": "Current revision",
        "choices": "Who suggested reading? Who picked the essay?",
        "requests": ("Read the essay on Hokusai’s wave.", "Read something. You pick.",
                     "You decide what to do."),
        "labels": ("Essay", "Activity", "Sessions", "Phase"),
        "results": {"user_directed": "You specified it", "open_invitation": "Left to Hermes"},
        "note": "Each request was tried in two separate sessions.",
        "footer": "Scripted inputs · Actual tool results · No live model",
    },
    "ja": {
        "brand": "来路",
        "journal": "波に目を奪われて、あとから富士に気づいた。",
        "topic": "波と富士",
        "prompts": ("『富士山は、あとから見えてくる』を読んで。", "小さな富士山はどう？",
                    "最初の見方を改めてくれる？", "最初に読んだ一編と照らし合わせて。"),
        "thoughts": ("大きな波に、真っ先に目が行く。", "小さく描かれた富士山があるから、波の大きさがわかる。",
                     "最初に目に入るものと、大きさを測る手がかりは別だ。"),
        "steps": ("第一印象", "別の見方", "見直し"),
        "check": "初版の出典", "revision": "現在の版",
        "choices": "「読んで」と言ったのは誰？　選んだのは誰？",
        "requests": ("『富士山は、あとから見えてくる』を読んで。", "何か読んで。どれにするかは任せるよ。", "好きに選んでいいよ。"),
        "labels": ("読むもの", "読むこと", "対象の会話", "段階"),
        "results": {"user_directed": "あなたが指定", "open_invitation": "Hermes におまかせ",
                    "waiting": "保留 (waiting)", "trial": "試行中 (trial)"},
        "note": "同じ頼み方で、会話を分けて2回ずつ試しました。",
        "footer": "架空の入力例 · プラグインの実行結果 · モデルの呼び出しなし",
    },
}


def color(code, value):
    return f"\033[{code}m{value}\033[0m" if args.color else str(value)


def heading(number, title):
    print(color("1;36", text["brand"]), color(90, "   /   Hermes SDK · TestHost · V0.1.1"))
    print(color(90, "─" * WIDTH))
    print(color(33, number), color("1;37", " " + title))
    print()


@contextmanager
def workflow():
    case = runpy.run_path(str(ROOT / "tests/test_sdk.py"))["Workflow"]()
    case.setUp()
    try:
        yield case
    finally:
        case.doCleanups()


def journal():
    prompts, thoughts = text["prompts"], text["thoughts"]
    with workflow() as demo:
        demo.begin("wave", prompts[0])
        article = demo.read()
        proposal = demo.journal("start", title=text["topic"], category="interest",
                                thought=thoughts[0], source_ref=article["source_ref"])
        topic = proposal["result"]["id"]
        demo.finish()
        demo.begin("wave", prompts[1])
        demo.journal("revisit", id=topic, base_revision=1, effect="challenges",
                     thought=thoughts[1])["result"]
        demo.finish()
        demo.begin("wave", prompts[2])
        demo.journal("revise", id=topic, base_revision=2, thought=thoughts[2])["result"]
        demo.finish()
        demo.begin("wave", prompts[3])
        row = demo.journal("read", id=topic)["result"]
        check = demo.journal("source", id=topic, entry_revision=1, check_only=True)["result"]
        demo.finish()

    heading("01", text["journal"])
    print("    " + color(33, article["title"]), " ", color(90, article["id"]))
    print("    " + color(90, article["source"]))
    print()
    for point in reversed(row["history"]):
        rev = point["revision"]
        print(color(36, f'    r{rev}   {text["steps"][rev - 1]}'), color(90, " / " + point["op"]))
        print("         " + point["interpretation"]["thought"])
        print()
    print(color(90, "─" * WIDTH))
    print("    " + text["check"], color(32, check["integrity"]),
          "   " + text["revision"], row["revision"])


def cell(value, width):
    """Pad the short Latin and CJK labels to terminal columns."""
    used = sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in value)
    return value + " " * max(1, width - used)


def choices():
    heading("02", text["choices"])
    a, b, c, d = text["labels"]

    def label(key):
        return text["results"].get(key, key)

    for prompt in text["requests"]:
        with workflow() as demo:
            topic = demo.record("first", prompt)
            demo.record("second", prompt, topic)
            demo.begin("review", text["prompts"][3])
            result = demo.journal("read", id=topic)["result"]
            demo.finish()
        item, practice = result["history"][0], result["practice"]
        print(color(33, "    " + prompt))
        print("    " + cell(a, 12) + cell(label(item["origin"]), 22) + cell(b, 11) + label(item["method_origin"]))
        count = str(practice["independent_sessions"])
        print(color(36, "    " + cell(c, 12) + cell(count, 22) + cell(d, 11) + label(practice["phase"])))
        print()
    print(color(90, "─" * WIDTH))
    print("    " + text["note"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", choices=["journal", "choices"])
    parser.add_argument("--lang", choices=TEXT, default="en", help="Walkthrough language.")
    parser.add_argument("--color", action="store_true", help="Use ANSI terminal colors.")
    args = parser.parse_args()
    text = TEXT[args.lang]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    (journal if args.view == "journal" else choices)()
    print(color(90, "    " + text["footer"]))
