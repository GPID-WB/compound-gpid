"""Build the acknowledgements from the source notes in the project."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = "GPID-WB/compound-gpid"
EVERY = "EveryInc/compound-engineering-plugin"
# ADR 0002, including the sources inherited from version 1.
SOURCES = {
    LOCAL: "Global Poverty & Inequality Data team (MIT).",
    "addyosmani/agent-skills": "Addy Osmani (MIT).",
    "mattpocock/skills": "Matt Pocock (MIT).",
    "cursor/plugins": "Lauren Tan (MIT for pstack).",
    "posit-dev/skills": "Posit PBC (MIT). The tidyverse patterns come from unmerged pull request 43.",
    "dylantmoore/stata-skill": "Dylan Moore. LICENSE contains a disclaimer and gives no licence.",
    EVERY: "Every. No licence recorded here.",
    "General practice": "No single repository, author or licence.",
}


def publish(name, build):
    parser = argparse.ArgumentParser(description=f"Write docs/{name}.md")
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    page = ROOT / "docs" / (name + ".md")
    try:
        data = ("\n".join(build()) + "\n").encode("utf-8")
        if check:
            if page.read_bytes() != data:
                parser.exit(1, f"Run python3 tools/{name if name == 'reference' else 'credits'}.py\n")
        else:
            page.write_bytes(data)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{error}\n")


def source(note):
    match = re.fullmatch(r"([\w.-]+/[\w.-]+)@([0-9a-f]{7,40}):([\w./-]+)", note)
    if match:
        repo, commit, path = match.groups()
        return repo, f"`{path}` at `{commit}`"
    if re.fullmatch(r"v1:[\w./-]+|(?:docs/philosophy|compound-gpid)\.md \([^)]+\)", note):
        return LOCAL, f"`{note}`"
    if note == "EveryInc compound engineering (the compound step)":
        return EVERY, note
    if note.startswith("general data governance practice: "):
        return "General practice", note
    raise ValueError(note)


def fields(text):
    # Only Python evaluation notes use a parenthesis that can span lines.
    text = re.sub(r'(?m)^([ \t]*(?:# )?derived-from: [^"\n]+) \("[^"]*"\)', r'\1', text)
    for line in re.findall(r"""^[ \t#*/<!{-]*["']?derived[-_]from\b.*""", text, re.I | re.M):
        match = re.fullmatch(r"(?:# )?derived-from: (.+)", line.strip())
        if not match:
            raise ValueError(line)
        raw = match[1].strip()
        value = json.loads(raw) if raw.startswith('"') else raw
        yield [] if value == "own work" else [source(part.strip()) for part in value.split(";")]


def credits():
    groups = defaultdict(list)
    paths = list(ROOT.glob("*"))
    for folder in ("packs", "tests", "tools", "evals", "docs", ".out-of-scope", ".github"):
        paths.extend((ROOT / folder).rglob("*"))
    for path in paths:
        if not path.is_file() or path.suffix in {".pyc", ".png", ".pdf"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
            if path.suffix == ".json" and re.search(r'"derived[-_]from"\s*:', text, re.I):
                raise ValueError("quoted JSON key")
            for items in fields(text):
                for repo, item in items:
                    if repo not in SOURCES:
                        raise ValueError(f"unknown source {repo}")
                    groups[repo].append(f"- `{path.relative_to(ROOT).as_posix()}` uses {item}")
        except ValueError as error:
            raise ValueError(f"{path}: invalid derived-from field ({error})") from error
    if not groups:
        raise ValueError("No sources found")
    yield "# Acknowledgements\n\nEach entry names our file first. A language skill’s entry covers its folder. Paths marked v1 refer to version 1. The check reads source notes. It cannot verify a commit without a copy of the source repository."
    yield f"\nThe whole workflow builds on [Every’s Compound Engineering](https://github.com/{EVERY})."
    yield f"\nRead the [original notices](https://github.com/{LOCAL}/blob/v2/THIRD_PARTY_NOTICES) for the source texts."
    for repo, rows in sorted(groups.items()):
        yield f"\n## {repo}\n"
        link = f"[{repo}](https://github.com/{repo}) — " if "/" in repo else ""
        yield link + SOURCES[repo] + "\n"
        yield from sorted(rows)


if __name__ == "__main__":
    publish("acknowledgements", credits)
