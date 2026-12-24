"""Guard the public reading path and the two pages built from project files."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"


def test_public_pages():
    groups = json.loads((DOCS / "navigation.json").read_text(encoding="utf-8"))["groups"]
    pages = {page["id"]: page["file"] for group in groups for page in group["pages"]}
    assert list(pages.values()) == [
        "v2/start.md", "install-block.md", "v2/migrate.md", "how-it-works.md",
        "research/index.md", "philosophy.md", "reference.md", "acknowledgements.md",
    ]
    migration = (DOCS / "v2/migrate.md").read_text(encoding="utf-8")
    old_commands = set(re.findall(r"`(cg-[a-z-]+)`", migration))
    for name in ["index.html", *pages.values()]:
        path = DOCS / name
        text = path.read_text(encoding="utf-8")
        if name != "v2/migrate.md":
            # A credited historical filename is not a command.
            prose = re.sub(r"`v1:[^`]+`", "", text)
            assert not re.search(r"(?<![\w.-])[/\$]c[gr]-|\bsuites?\b", prose, re.I), name
            assert not old_commands.intersection(re.findall(r"\bcg-[a-z-]+\b", prose)), name
        for target in re.findall(r'(?:\]\(|(?:href|src)=")([^")]+)', text):
            if target.startswith("#page="):
                assert target[6:].split("&")[0] in pages
            elif not target.startswith(("#", "https:", "http:", "mailto:")):
                assert (path.parent / target.split("#")[0]).is_file(), (name, target)


@pytest.mark.parametrize("tool,page", [("credits", "acknowledgements"), ("reference", "reference")])
def test_generated_page(tmp_path, tool, page):
    for folder in ("tools", "docs"):
        (tmp_path / folder).mkdir()
    for script in ("credits.py", "reference.py"):
        shutil.copy(ROOT / "tools" / script, tmp_path / "tools")
    shutil.copytree(ROOT / "packs/core", tmp_path / "packs/core")
    source = tmp_path / "packs/core/cg/SKILL.md"
    output = tmp_path / "docs" / (page + ".md")

    def run(*args):
        return subprocess.run([sys.executable, str(tmp_path / "tools" / (tool + ".py")), *args],
                              cwd=tmp_path).returncode

    assert run() == run("--check") == 0
    original = output.read_bytes()
    assert b"\r" not in original
    expected = b"packs/core/cg/SKILL.md" if tool == "credits" else b"/cg plan"
    assert expected in original
    output.write_bytes(original + b"edit")
    assert run("--check") == 1
    output.write_bytes(original)
    content = source.read_text(encoding="utf-8")
    source.unlink()
    assert run("--check") == 1
    field = "derived-from" if tool == "credits" else "description"
    source.write_text(re.sub(rf"(?m)^ *{field}:.*", field + ': "unfinished', content), encoding="utf-8")
    assert run() == 1
    assert output.read_bytes() == original
