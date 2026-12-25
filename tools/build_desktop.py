"""Build a v1.0.3 test profile in a NEW folder. Never install into Hermes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]


def assemble(target):
    target.mkdir(parents=True, exist_ok=False)
    common = ROOT / "what-shaped-me"
    desktop = ROOT / "desktop-v1"
    for path in common.glob("*.py"):
        if path.name != "__init__.py":
            copyfile(path, target / path.name)
    for path in [*desktop.glob("*.py"), desktop / "plugin.yaml", desktop / "desktop/plugin.js"]:
        out = target / path.relative_to(desktop)
        out.parent.mkdir(exist_ok=True)
        copyfile(path, out)


def build(folder):
    folder.mkdir(parents=True, exist_ok=False)
    assemble(folder / "plugins/behavior_layer")
    from runpy import run_path
    body = "A point of light on the wall turned out to be an image of the window."
    settings = {
        "config.yaml": {"plugins":{"enabled":["behavior_layer"]},
                        "platform_toolsets":{"cli":["hermes-cli","evolution"]}},
        "openchoice/policy.json": dict(version=1, notes=True, stance=True, studio=True),
        "composition/status.json": dict(version=2, status=True),
        "composition/policy.json": dict(version=2, materials=True, views=False, separate_now=False),
        "composition/materials.json": [dict(id="window", title="Light", url="https://example.org/",
            source="What Shaped Me synthetic example", reason="optics", body=body,
            edition_sha256=sha256(body.encode()).hexdigest())],
    }
    for name in ("behavior", "evolution"):
        path = ROOT / "desktop-v1" / (name + "_core.py")
        settings[name + "/policy.json"] = dict(run_path(str(path))["DEFAULT_POLICY"], enabled=True)
    for rel, obj in settings.items():
        path = folder / rel
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=ROOT/"dist/example-profile")
    build(parser.parse_args().folder)
