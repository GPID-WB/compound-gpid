"""Tests for the glossary rules and the decision records (#236, task 2.13, slice S9): check C12 of the release plan.

Done when 1: a decision record is offered only when the decision is hard to reverse, surprising without context and a
real trade-off. `cg.py decide` writes it whole, under the human's name, only with a reason for each of the three, never
over another record, and a changed decision is a new record that supersedes the old one; `validate` holds any decision
record to the three. An idea the human turned down for good goes to `.cg-docs/out-of-scope/` with its reason.
Done when 2: the agent challenges a word that conflicts with the glossary or the code. `grilling.md` says so, and
`validate` names, in a draft intent or plan, a word the project's `GLOSSARY.md` says to avoid, outside the human's
words in quotes and outside code.
"""
import re
import shlex

from test_artifacts import CG, HUB, INTENT_BODY, PLAN_BODY, env, front  # noqa: F401  (env is a fixture)

RECORD = ".cg-docs/decisions/2026-11-25-household-weights.md"
DECISION = ["Household weights", "--decision", "The headcount uses household weights, not person weights."]
WHY = {"--hard-to-reverse": "every published series would move", "--surprising": "a reader expects person weights",
       "--trade-off": "person weights were set aside, since the survey samples households"}
LABELS = {"--hard-to-reverse": "Hard to reverse", "--surprising": "Surprising without context",
          "--trade-off": "A real trade-off"}
GLOSSARY = ("# Poverty\n\n## Language\n\n**Welfare aggregate**:\nConsumption per person per day.\n"
            "_Avoid_: consumption total, income (when it means the welfare aggregate)\n")


def decide(env, *args):
    return env["cg"]("decide", *args, "--date", "2026-11-25")


def test_a_decision_record_is_written_only_with_a_reason_for_each_of_the_three_conditions(env):
    """Done when 1, in code: a condition left out, empty, a placeholder, or a bare yes or no writes nothing."""
    project = env["project"]
    for flag, label in LABELS.items():
        for value in (None, "", "n/a", "yes", "not really"):
            why = [part for key, text in WHY.items() if key != flag or value is not None
                   for part in (key, value if key == flag else text)]
            code, out = decide(env, *DECISION, *why)
            assert code == 1 and f"'{label}'" in out and not (project / ".cg-docs").exists(), (flag, value, out)
    why = [part for pair in WHY.items() for part in pair]
    assert decide(env, *DECISION, *why) == (0, f"created {RECORD}\n")
    text = (project / RECORD).read_text(encoding="utf-8")
    assert "status: accepted" in text and 'decided-by: "Test Human"' in text
    assert all(f"- {label}: {WHY[flag]}" in text for flag, label in LABELS.items())
    assert env["cg"]("validate", "--strict", RECORD)[0] == 0
    code, out = decide(env, *DECISION, *why)
    assert code == 1 and f"exists, not overwritten: {RECORD}" in out
    # A changed decision supersedes the old one, which code sets superseded, once; nothing else is superseded.
    (project / "README.md").write_text("# Project\n", encoding="utf-8")
    later = ["Person weights", "--decision", "The headcount uses person weights.", *why]
    assert "not an accepted decision record" in decide(env, *later, "--supersedes", "README.md")[1]
    assert decide(env, *later, "--supersedes", RECORD)[0] == 0
    assert "status: superseded" in (project / RECORD).read_text(encoding="utf-8")
    newer = (project / ".cg-docs" / "decisions" / "2026-11-25-person-weights.md").read_text(encoding="utf-8")
    assert f"supersedes: {RECORD}" in newer and "status: accepted" in newer
    assert env["cg"]("validate", "--strict")[0] == 0
    code, out = decide(env, "Village weights", *DECISION[1:], *why, "--supersedes", RECORD)
    assert code == 1 and "not an accepted decision record" in out
    # validate holds a record written by hand to the same three.
    hand = project / ".cg-docs" / "decisions" / "2026-11-26-by-hand.md"
    hand.write_text(front("decision", "accepted", "decided-by: Test Human\n") + "\n## Decision\n\nHousehold weights.\n\n"
                    "## Why it is recorded\n\n- Hard to reverse: every published series would move\n"
                    "- Surprising without context: a reader expects person weights\n", encoding="utf-8")
    code, out = env["cg"]("validate", str(hand))
    assert code == 1 and "'A real trade-off'" in out and "'Hard to reverse'" not in out, out


def test_an_idea_the_human_turned_down_is_kept_with_its_reason_under_out_of_scope(env):
    """Done when 1, the other record of the issue: one file for each idea, with its reason, never written over."""
    reason = "The report is printed in grey, and a second palette would double the work on every figure."
    path = env["project"] / ".cg-docs" / "out-of-scope" / "dark-mode.md"
    for args in (("--out-of-scope", ""), ("--out-of-scope", "tbd"), ("--out-of-scope", reason, "--decision", "x y z")):
        code, out = decide(env, "Dark mode", *args)
        assert code == 1 and "refused" in out and not path.exists(), (args, out)
    assert decide(env, "Dark mode", "--out-of-scope", reason) == (0, "created .cg-docs/out-of-scope/dark-mode.md\n")
    text = path.read_text(encoding="utf-8")
    assert text.startswith("# Dark mode\n") and "Test Human" in text and "2026-11-25" in text and reason in text
    code, out = decide(env, "Dark mode", "--out-of-scope", reason)
    assert code == 1 and "exists, not overwritten: .cg-docs/out-of-scope/dark-mode.md" in out


def test_validate_names_a_word_the_project_glossary_avoids_in_a_draft_intent_or_plan(env):
    """Done when 2, in code: outside the human's words in quotes and outside code, in a draft and at approve only."""
    project = env["project"]
    (project / "GLOSSARY.md").write_text(GLOSSARY, encoding="utf-8")
    said = "uses 'consumption total', which GLOSSARY.md says to avoid: use 'Welfare aggregate'"
    path = env["put"]("intent", front("intent", "draft") + INTENT_BODY.replace("the welfare", "the consumption total"))
    code, out = env["cg"]("validate", str(path))
    assert code == 0 and said in out and out.count("says to avoid") == 1, out  # "incomes": a word with a condition
    code, out = env["cg"]("approve", str(path), "--reply", "Yes.")
    assert code == 1 and said in out
    for kept in ('"the consumption total"', "`consumption_total`", "`the consumption total`"):
        path.write_text(front("intent", "draft") + INTENT_BODY.replace("the welfare aggregate", kept), encoding="utf-8")
        assert "says to avoid" not in env["cg"]("validate", str(path))[1], kept
    plan = env["put"]("plan", front("plan", "draft") + PLAN_BODY.replace("returns the", "returns, of the consumption total, the"))
    assert said in env["cg"]("validate", str(plan))[1]
    # Once the human said yes, a word the glossary avoids only later names nothing: the yes was to that text.
    assert env["cg"]("approve", str(path), "--reply", "Yes.")[0] == 0
    (project / "GLOSSARY.md").write_text(GLOSSARY.replace("consumption total", "consumption total, gini"), encoding="utf-8")
    assert "says to avoid" not in env["cg"]("validate", str(path))[1]


def test_grilling_offers_a_record_only_on_the_three_conditions_and_challenges_a_word_at_once(env):
    """Done when 1 and 2, in the text the agent reads: grilling's Words and Records, its `decide` lines run as written,
    and the guide, the playbooks, P8, P11, both lenses, the glossary and the start page point at them."""
    text = (CG / "grilling.md").read_text(encoding="utf-8")
    words, records = text[text.index("## Words"):text.index("## Records")], text[text.index("## Records"):]
    assert "say so at once" in words and "Which is it?" in words and "the code" in words and "_Avoid_" in words
    assert "only when all three" in records and "--supersedes" in records and ".cg-docs/out-of-scope/" in records
    assert all(word in records.lower() for word in ("hard to reverse", "surprising without context", "trade-off"))
    lines = re.findall(r'`"<python>" "<cg>" (decide [^`\n]+)`', text)
    assert len(lines) == 2 and len(text.splitlines()) <= 120, lines
    for line in lines:
        args = shlex.split(re.sub(r"<[^<>]+>", "a reason in several words", line.replace(' --project "<project root>"', "")))
        code, out = env["cg"](*args)
        assert code == 0 and out.startswith("created .cg-docs/"), (line, out)
    guide = (CG / "SKILL.md").read_text(encoding="utf-8")
    assert "say so at once" in next(line for line in guide.splitlines() if line.startswith("- **Words.**"))
    for name in ("playbooks/brainstorm.md", "playbooks/plan.md"):
        assert ".cg-docs/out-of-scope/" in (CG / name).read_text(encoding="utf-8"), name
    for name, words in (("principles/P08-reasoning-is-the-artifact.md", "cg.py decide"), ("lenses/record.md", "cg.py decide"),
                        ("principles/P11-shared-language.md", "cg.py validate"), ("lenses/language.md", "cg.py validate")):
        assert words in (CG / name).read_text(encoding="utf-8"), name
    glossary = (CG / "GLOSSARY.md").read_text(encoding="utf-8")
    assert "**Decision record**:" in glossary and "**Out-of-scope record**:" in glossary
    assert ".cg-docs/decisions/" in (HUB / "docs" / "v2" / "start.md").read_text(encoding="utf-8")
