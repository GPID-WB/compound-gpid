"""Read the pack definitions, skill descriptions and guide instructions."""
import json
import re

from credits import ROOT, publish


# The playbooks and lenses address the agent. These summaries address the reader.
PURPOSE = {
    "brainstorm": "Answer questions and agree on the goal before any change.",
    "compound": "Save a lesson from a verified fix so the mistake is easier to catch next time.",
    "plan": "Agree on the steps, checks and expected results before work starts.",
    "quick": "Ask for one small change and a check of the result.",
    "review": "Request a separate review of completed work.",
    "setup": "Choose project settings and data rules before the guide writes them.",
    "status": "See what is complete, what needs a decision and what to type next.",
    "understand": "Ask how a result was obtained or why a decision was made.",
    "work": "Carry out the approved plan, run the review and bring back a final report with one question.",
    "research": "Add research methods and checks to the same steps.",
    "adversary": "Try to break the result with a case the tests missed.",
    "claims": "Check that evidence supports each claim.",
    "contract": "Compare the work with the agreed goal and limits.",
    "determinism": "Check whether the same inputs and steps give the same outputs.",
    "domain-lenses": "Check units, joins, weights and which observations enter the analysis.",
    "governance": "Check whether data use follows the recorded permissions.",
    "language": "Check that the work uses the project’s agreed meanings for words.",
    "lesson": "Check whether a recorded lesson would prevent the same mistake.",
    "ownership": "Find choices the human still needs to make or explain.",
    "record": "Check that the record explains what changed and why.",
    "simplicity": "Look for changes the task did not need.",
    "verification": "Check that the tests prove what the plan requires.",
    "academic-writing": "Check that the paper states the question, evidence and limits clearly.",
    "econometric-reasoning": "Check whether the estimator and uncertainty measures fit the question.",
    "identification-audit": "Test the assumptions behind a causal claim.",
    "mathematical-verification": "Check each step of a derivation and its assumptions.",
    "measurement-integrity": "Check definitions, units and how variables were constructed.",
    "ml-methodology": "Check how the model was trained and tested on separate data.",
    "provenance-audit": "Trace evidence back to its source.",
    "publication-output": "Compare reported tables and figures with the underlying results.",
    "replication-package": "Check whether another researcher can reproduce the results.",
    "research-integrity": "Check that the research record discloses changes to the analysis.",
    "specification-analysis": "Check how modelling choices affect the findings.",
}


def read(path):
    return path.read_text(encoding="utf-8")


def commands(text):
    return re.sub(r"(?<![\w/])([/$]c[gr])\b", r"`\1`", text)


def reference():
    yield "# Reference\n\nA pack groups skills, the instructions for a kind of work. A lens tells a reviewer what to check."
    for pack in sorted((ROOT / "packs").iterdir(), key=lambda p: p.name):
        if not pack.is_dir() or pack.name.startswith("."):
            continue
        manifest, = pack.glob("*/pack.json")
        info = json.loads(read(manifest))
        purpose = json.loads(read(pack / ".claude-plugin/plugin.json"))["description"]
        yield f"\n## {info['name']} ({info['version']})\n\n{commands(purpose)}"
        lead = manifest.parent
        if pack.name == "core":
            yield "\n### Commands\n\nType `/cg` to start or `/cg help` for suggestions. In Codex use `$cg`."
            for book in sorted(lead.glob("playbooks/*.md")):
                command = "<your request>" if book.stem == "quick" else book.stem
                yield f"- `/cg {command}` — {PURPOSE[book.stem]}"
        for track in info["tracks"]:
            alias = track.get("alias")
            yield f"\nThe {track['track']} playbook is `{track['playbook']}`. {PURPOSE[track['track']]}"
            if alias:
                yield f"Use `/{alias}` (in Codex, `${alias}`) in place of `/cg`."
        yield "\n### Skills\n"
        for skill in sorted(info["skills"]):
            path = pack / skill / "SKILL.md"
            match = re.search(r"^description: (.+)$", read(path).split("\n---\n")[0], re.M)
            description = json.loads(match[1]) if match else None
            if not isinstance(description, str) or not description.strip():
                raise ValueError(f"Missing description in {path}")
            yield f"- `{skill}` — {commands(description)}"
        lenses = [item["id"] for item in info["lenses"]]
        if pack.name == "core":
            lenses.extend(path.stem for path in lead.glob("lenses/*.md"))
        if lenses:
            yield "\n### Review lenses\n"
            for lens in sorted(lenses):
                yield f"- `{lens}` — {PURPOSE[lens]}"


if __name__ == "__main__":
    publish("reference", reference)
