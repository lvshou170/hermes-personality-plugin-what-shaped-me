"""Local demonstration and regression tests. No Hermes install or account required."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_desktop import ROOT, assemble


def demonstrate():
    from behavior_layer.choice_origin import from_turn
    for text in ("早啊", "去探索，方向随你", "去读点东西，文章你挑。", "请读《把富士山画小》", "继续吧"):
        result = from_turn({"text": text}, text)
        print(f"{text} | {result.trigger} | {result.topic} | {result.method('read_material')}", flush=True)


def main():
    with TemporaryDirectory() as temp:
        assemble(Path(temp) / "behavior_layer")
        sys.path.insert(0, temp)
        demonstrate()
        suite = unittest.defaultTestLoader.discover(str(ROOT/"tests"), pattern="test_core_*.py")
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        return int(not result.wasSuccessful())


if __name__ == "__main__":
    sys.exit(main())
