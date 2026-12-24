"""Read the pack definitions, skill descriptions and guide instructions."""
import json
import re

from credits import ROOT, publish


def read(path):
    return path.read_text(encoding="utf-8")


def reference():
    yield "# Reference\n\nA pack groups skills, the instructions for a kind of work. A lens tells a reviewer what to check."
    for pack in sorted((ROOT / "packs").iterdir(), key=lambda p: p.name):
        if not pack.is_dir() or pack.name.startswith("."):
            continue
        manifest, = pack.glob("*/pack.json")
        info = json.loads(read(manifest))
        purpose = json.loads(read(pack / ".claude-plugin/plugin.json"))["description"]
        yield f"\n## {info['name']} ({info['version']})\n\n{purpose}"
        lead = manifest.parent
        if pack.name == "core":
            yield "\n### Commands\n\nType `/cg` to start or `/cg help` for suggestions. In Codex use `$cg`."
            for book in sorted(lead.glob("playbooks/*.md")):
                command = "your request" if book.stem == "quick" else book.stem
                title = re.search(r"^# (.+)", read(book), re.M)
                if not title:
                    raise ValueError(f"No title in {book}")
                yield f"- `/cg {command}` — {title[1]}"
        for track in info["tracks"]:
            alias = track.get("alias")
            yield f"\nThe {track['track']} playbook is `{track['playbook']}`."
            if alias:
                yield f"Use `/{alias}` (in Codex, `${alias}`) in place of `/cg`."
        yield "\n### Skills\n"
        for skill in sorted(info["skills"]):
            path = pack / skill / "SKILL.md"
            match = re.search(r"^description: (.+)$", read(path).split("\n---\n")[0], re.M)
            description = json.loads(match[1]) if match else None
            if not isinstance(description, str) or not description.strip():
                raise ValueError(f"Missing description in {path}")
            yield f"- `{skill}` — {description}"
        lenses = [item["id"] for item in info["lenses"]]
        if pack.name == "core":
            lenses.extend(path.stem for path in lead.glob("lenses/*.md"))
        if lenses:
            yield "\n### Review lenses\n"
            for lens in sorted(lenses):
                yield f"- `{lens}`"


if __name__ == "__main__":
    publish("reference", reference)
