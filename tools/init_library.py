"""Create a private, empty library. Refuse existing paths and paths in the checkout."""
import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "tools" / "asset-browser-demo"


def initialize(target):
    target = Path(target).expanduser().resolve()
    if target.is_relative_to(ROOT) or any((p / ".git").exists() for p in target.parents):
        raise ValueError("Choose a location outside Git / 请在仓库外新建个人库")
    if target.exists():
        raise ValueError("Choose a new directory / 目标已存在，未覆盖")
    runtime = ["asset-browser.html", "refresh_catalog.py", "refresh_catalog.cmd",
               "README.md", "README.en.md"]
    for name in runtime:
        if not (DEMO / name).is_file():
            raise ValueError(f"Missing runtime file / 缺少文件: {name}")
    target.mkdir(parents=True, exist_ok=False)
    for name in runtime:
        shutil.copyfile(DEMO / name, target / name)
    for name in ["00-Inbox", "Characters", "Scenes", "Props", "Poses", "Video", "Audio", "_meta/thumbs"]:
        (target / name).mkdir(parents=True)
    (target / "_meta/catalog_meta.json").write_text("[]\n", encoding="utf-8")
    data = json.dumps(dict(rows=[], issues=[]))
    (target / "_meta/catalog.js").write_text("window.ASSETS=" + data + ";\n", encoding="utf-8")
    print("Open / 打开", target / "asset-browser.html")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory")
    try:
        initialize(cli.parse_args().directory)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
