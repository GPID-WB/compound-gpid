"""Build the acknowledgements from the source notes in packs, tools and tests."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = "GPID-WB/compound-gpid"
# ADR 0002 records these licences. The last one covers pstack only.
MIT = {"addyosmani/agent-skills", "mattpocock/skills", "cursor/plugins"}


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
        return "EveryInc/compound-engineering-plugin", note
    if note.startswith("general data governance practice: "):
        return "General practice", note
    raise ValueError(note)


def credits():
    groups = defaultdict(list)
    for folder in ("packs", "tests", "tools"):
        for path in (ROOT / folder).rglob("*"):
            if path.suffix not in {".md", ".py", ".yaml", ".yml", ".json", ".txt"}:
                continue
            text = path.read_text(encoding="utf-8")
            for field in re.findall(r"^[ \t]*derived-from\b(.*)", text, re.M):
                try:
                    if not field.startswith(":"):
                        raise ValueError(field)
                    raw = field[1:].strip()
                    # Evaluation test docstrings can explain a source in parentheses.
                    value = json.loads(raw) if raw.startswith('"') else raw
                    if path.suffix == ".py":
                        value = value.partition(' ("')[0]
                    for part in value.split(";"):
                        repo, item = source(part.strip())
                        groups[repo].append(f"- `{path.relative_to(ROOT).as_posix()}` uses {item}")
                except ValueError as error:
                    raise ValueError(f"{path}: invalid derived-from{field}") from error
    if not groups:
        raise ValueError("No sources found")
    yield "# Acknowledgements\n\nEach entry names the file in this project first. A commit identifies the exact revision when the source note gives one. Paths marked v1 refer to earlier project files."
    for repo, rows in sorted(groups.items()):
        yield f"\n## {repo}\n"
        if repo in MIT:
            yield "MIT licence" + (" for pstack" if repo == "cursor/plugins" else "") + ".\n"
        yield from sorted(rows)


if __name__ == "__main__":
    publish("acknowledgements", credits)
