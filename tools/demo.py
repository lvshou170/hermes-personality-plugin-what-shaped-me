"""Print the results of the SDK walkthrough in a disposable Hermes TestHost.

Run from the source checkout with hermes_sdk on your Python path.
The prompts, thoughts and tool calls are scripted. No model is asked to act.
"""
import argparse
from contextlib import contextmanager
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
WIDTH = 76


def color(code, value):
    if not args.color:
        return str(value)
    return f"\033[{code}m{value}\033[0m"


def heading(title):
    print(color("1;36", "来路  /  WHAT SHAPED ME"), color(90, "    Hermes SDK · TestHost · V0.1.0"))
    print(color(90, "─" * WIDTH))
    print(color("1;37", title))
    print()


@contextmanager
def workflow():
    # Use exactly the SDK registration and local, disposable session from the tests.
    case = runpy.run_path(str(ROOT / "tests/test_sdk.py"))["Workflow"]()
    case.setUp()
    try:
        yield case
    finally:
        case.doCleanups()


def journal():
    with workflow() as demo:
        demo.begin("wave", "读《把富士山画小》")
        article = demo.read()
        proposal = demo.journal("start", title="Wave", category="interest",
                                thought="The wave dominates.", source_ref=article["source_ref"])
        topic = proposal["result"]["id"]
        demo.finish()
        demo.begin("wave", "Evaluate a counterexample.")
        demo.journal("revisit", id=topic, base_revision=1, effect="challenges",
                     thought="The small mountain anchors the scene.")["result"]
        demo.finish()
        demo.begin("wave", "Revise the claim.")
        demo.journal("revise", id=topic, base_revision=2,
                     thought="Scale and attention can differ.")["result"]
        demo.finish()
        demo.begin("wave", "Look back.")
        row = demo.journal("read", id=topic)["result"]
        check = demo.journal("source", id=topic, entry_revision=1, check_only=True)["result"]
        demo.finish()

    heading("01   A change of mind   /   回看判断")
    print(color(33, "     " + article["title"]), " ", color(90, article["id"]), " · ", article["source"])
    print()
    for point in reversed(row["history"]):
        label = f'     r{point["revision"]}   {point["op"]:<9}'
        print(color(36, label), point["interpretation"]["thought"])
        if point["effect"] == "challenges":
            print(color(33, "                     ↳ " + point["effect"]))
        print()
    print(color(90, "─" * WIDTH))
    print("     Source r1 ", color(32, check["integrity"]), "    Current revision ", row["revision"])


def choices():
    heading("02   Who chose the method?   /   谁选择了阅读")
    for text in ("请读《把富士山画小》", "去读点东西，文章你挑。", "去探索，方向随你"):
        with workflow() as demo:
            topic = demo.record("first", text)
            demo.record("second", text, topic)
            demo.begin("review", "回看")
            result = demo.journal("read", id=topic)["result"]
            demo.finish()
        item = result["history"][0]
        practice = result["practice"]
        print(color(33, "     " + text))
        detail = f'     Topic   {item["origin"]:<20}  Method    {item["method_origin"]}'
        print(detail)
        print(color(36, f'     Count   {practice["independent_sessions"]:<20}  Phase     {practice["phase"]}'))
        print()
    print(color(90, "─" * WIDTH))
    print("     Count = independent_sessions  /  two scripted sessions per case")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", choices=["journal", "choices"])
    parser.add_argument("--color", action="store_true", help="Use ANSI terminal colors.")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    (journal if args.view == "journal" else choices)()
    print(color(90, "     Synthetic inputs · real tool results · no live model"))
