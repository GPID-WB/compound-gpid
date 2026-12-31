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


def headings(text):
    # Follow search-model.js, including repeated headings.
    used = set(re.findall(r'\bid="([^"]+)"', text))
    for title in re.findall(r"^#{1,6} (.+)", text, re.M):
        base = re.sub(r"<[^>]*>|[^a-z0-9\s-]", "", title.lower())
        base = re.sub(r"[\s-]+", "-", base).strip("-")
        name, number = base, 1
        while name in used:
            name = f"{base}-{number}"
            number += 1
        used.add(name)
    return used


def check_site(docs):
    groups = json.loads((docs / "navigation.json").read_text(encoding="utf-8"))["groups"]
    pages = {page["id"]: page["file"] for group in groups for page in group["pages"]}
    assert list(pages.values()) == [
        "v2/start.md", "choose-assistant.md", "install-block.md", "first-task.md", "v2/migrate.md",
        "how-it-works.md", "data-and-privacy.md", "research/index.md", "research/first-study.md",
        "philosophy.md", "examples.md", "troubleshooting.md", "reference.md", "acknowledgements.md",
    ]
    commands = {p.stem for p in (ROOT / "packs/core/cg/playbooks").glob("*.md")} - {"quick"}
    commands.add("help")
    files = ["index.html", "navigation.json", *pages.values()]
    files.extend(p.relative_to(docs).as_posix() for p in (docs / "assets").glob("*.js"))
    texts = {name: (docs / name).read_text(encoding="utf-8") for name in files}
    old = set(re.findall(r"(?<![.])\bcg-[a-z-]+\b", texts["v2/migrate.md"]))
    for name, text in texts.items():
        if name != "v2/migrate.md":
            prose = re.sub(r"`(?:v1:|\.github/)[^`]+`", "", text)
            assert not re.search(r"(?<![\w.-])[/$]c[gr]-|\bsuites?\b", prose, re.I), name
            assert not old.intersection(re.findall(r"(?<![.])\bcg-[a-z-]+\b", prose)), name
            assert "gpid-wb.github.io/compound-gpid/" not in prose.lower(), name
            assert not re.search(r"files?\b[^.]*\bstays? closed", prose), name  # Told, never enforced.
            assert not re.search(r"data-other-channel.*?hidden\s*=\s*false", prose), name
            for word in re.findall(r"(?<![\w.-])[/$]c[gr] +([a-z][\w-]*)", prose):  # A capital starts a request.
                assert word in commands, (name, word)
        for target in re.findall(r"""(?:\]\(|\b(?:href|src)\s*=\s*["'])([^"')]+)""", text):
            if "${" in target or target.startswith(("https:", "http:", "mailto:")) or target == "#home":
                continue
            if target.startswith("#page="):
                page, _, section = target[6:].partition("&section=")
                dest = pages[page] if page in pages else None
                assert dest, (name, target)
            else:
                file, _, section = target.partition("#")
                base = docs if name.endswith(".js") else (docs / name).parent
                path = (base / file if file else docs / name).resolve()
                assert path.is_file(), (name, target)
                if not section:
                    continue
                dest = path.relative_to(docs.resolve()).as_posix()
            if section:
                assert section in headings(texts[dest]), (name, target)


def test_public_pages():
    check_site(DOCS)


def check_readme(text):
    """The first page a visitor sees on GitHub. The release plan alone says what is built and what is left: a list of
    it here still said that sign-off was missing three weeks after the commit that added it (D751)."""
    playbooks = {p.stem for p in (ROOT / "packs/core/cg/playbooks").glob("*.md")} | {"help"}
    for word in re.findall(r"(?<![\w.-])[/$]c[gr] +([\w-]+)", text):
        assert word in playbooks, word
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        file, _, section = target.partition("#")
        assert target.startswith("https:") or (ROOT / file).is_file(), target
        assert target.startswith("https:") or not section or section in headings((ROOT / file).read_text(encoding="utf-8")), target
    assert not re.search(r"(?<![\w.-])[/$]c[gr]-", text)  # a command of version 1
    note = re.search(r"^> \[!NOTE\]\n((?:>.*\n)+)", text, re.M).group(1)
    assert "](.cg-docs/release/2.0.md) says what is left" in note
    assert not re.search(r"\bmilestones?\b|\bnot (?:ready|built|yet)\b|\bcomes? later\b|\bpending\b", text, re.I)


def test_readme():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    check_readme(text)
    for bad in ("[Gone](docs/removed.md)", "Type `/cg ship`.", "Sign-off comes later in milestone 2.", "Type `/cg-plan`.",
                "[Gone](docs/v2/start.md#removed)", "Sign-off is still pending."):
        with pytest.raises(AssertionError):
            check_readme(text + "\n" + bad)


@pytest.mark.parametrize("name,bad", [
    ("navigation.json", "/cg-plan"),
    ("assets/discovery.js", 'document.querySelector("[data-other-channel]").hidden = false'),
    ("assets/reader.js", '<a href="#page=removed">Gone</a>'),
    ("assets/reader.js", '<a href="removed.md">Gone</a>'),
    ("index.html", '<a href="https://gpid-wb.github.io/compound-gpid/">Old</a>'),
    ("index.html", '<a href="#page=start&section=missing">Missing</a>'),
    ("how-it-works.md", "[Missing](v2/start.md#missing)"),
    ("how-it-works.md", "/cg ship"),
    ("research/index.md", "Data files\nstay closed until a rule is given."),
    ("assets/site.js", "/cr ship"),
])
def test_wrong_copy_fails(tmp_path, name, bad):
    docs = tmp_path / "docs"
    shutil.copytree(DOCS, docs)
    glossary = Path("packs/core/cg/GLOSSARY.md")
    (tmp_path / glossary.parent).mkdir(parents=True)
    shutil.copy(ROOT / glossary, tmp_path / glossary)
    check_site(docs)
    path = docs / name
    text = path.read_text(encoding="utf-8")
    text = text.replace("Try a first task", bad) if name == "navigation.json" else text + "\n" + bad
    path.write_text(text, encoding="utf-8")
    with pytest.raises(AssertionError):
        check_site(docs)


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


def test_credit_forms_and_locations(tmp_path):
    (tmp_path / "tools").mkdir()
    script = tmp_path / "tools/credits.py"
    shutil.copy(ROOT / "tools/credits.py", script)
    (tmp_path / "docs").mkdir()
    source = "addyosmani/agent-skills@57d90c8:evals/README.md"
    field = "derived-from: " + source

    def build():
        return subprocess.run([sys.executable, str(script)], cwd=tmp_path).returncode

    for name in ["SCOPE.md", ".out-of-scope/n.md", "evals/x.R", "tools/x.do", "docs/x.toml"]:
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(field, encoding="utf-8")
    note = tmp_path / "tools/example.py"
    note.write_text('# ' + field + ' ("a note"); ' + source + 'x', encoding="utf-8")
    assert build() == 0
    page = (tmp_path / "docs/acknowledgements.md").read_text(encoding="utf-8")
    assert page.count("evals/README.md") == 7 and "evals/README.mdx" in page
    for wrong in ["Derived-From: ", "derived_from: ", "- derived-from: ", "derived-from = "]:
        note.write_text(wrong + source, encoding="utf-8")
        assert build() == 1
    note.write_text(field.replace("addyosmani", "unknown"), encoding="utf-8")
    assert build() == 1
    note.unlink()
    (tmp_path / "note.json").write_text(json.dumps({"key": 0, "derived-from": source}), encoding="utf-8")
    assert build() == 1


@pytest.mark.parametrize("kind", ["SKILL.md", "playbooks/work.md", "lenses/claims.md", "principles/P01.md"])
def test_source_required(tmp_path, kind):
    pack = tmp_path / "core"
    shutil.copytree(ROOT / "packs/core", pack)
    path = pack / "cg" / kind
    if kind.startswith("principles"):
        path = next(path.parent.glob("P01*.md"))
    text = path.read_text(encoding="utf-8")
    path.write_text(re.sub(r"(?m)^ *derived-from:.*", "", text), encoding="utf-8")
    result = subprocess.run([sys.executable, str(ROOT / "tools/validate_pack.py"), str(pack)],
                            capture_output=True, text=True)
    assert result.returncode == 1 and "missing derived-from" in result.stdout
