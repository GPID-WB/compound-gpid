"""Tests for the glossary rules and the decision records (#236, task 2.13, slice S9): check C12 of the release plan.

Done when 1: a decision record is offered only when the decision is hard to reverse, surprising without context and a
real trade-off. `cg.py decide` writes it whole, under the human's name, only with a reason for each of the three, never
over another record, and a changed decision is a new record that supersedes the old one; `validate` holds any decision
record to the three. An idea the human turned down for good goes to `.cg-docs/out-of-scope/` with its reason.
Done when 2: the agent challenges a word that conflicts with the glossary or the code. `grilling.md` says so, and
`validate` names, in a draft intent or plan, a word the project's `GLOSSARY.md` says to avoid, outside the human's
words in quotes and outside code.
"""
import os
import re
import shlex

from test_artifacts import CG, HUB, INTENT_BODY, PLAN_BODY, env, front  # noqa: F401  (env is a fixture)

RECORD = ".cg-docs/decisions/2026-11-25-household-weights.md"
DECISION = ["Household weights", "--decision", "The headcount uses household weights, not person weights."]
WHY = {"--hard-to-reverse": "every published series would move", "--surprising": "a reader expects person weights",
       "--trade-off": "person weights were set aside, since the survey samples households"}
LABELS = {"--hard-to-reverse": "Hard to reverse", "--surprising": "Surprising without context",
          "--trade-off": "A real trade-off"}
GLOSSARY = ("# Poverty\n\n## Language\n\n**Headcount ratio**:\nThe share of people below the line.\n\n**Welfare "
            "aggregate**: Consumption per person per day.\n_Avoid_: Consumption total, subtotal, income (when it means it)\n")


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
    code, out = decide(env, *DECISION, *[part for key in WHY for part in (key, "<what changing it later would cost>")])
    assert code == 1 and "angle brackets" in out and not (project / ".cg-docs").exists(), out  # review F2
    why = [part for pair in WHY.items() for part in pair]
    assert decide(env, *DECISION, *why) == (0, f"created {RECORD}\n")
    text = (project / RECORD).read_text(encoding="utf-8")
    assert "status: accepted" in text and 'decided-by: "Test Human"' in text
    assert all(f"- {label}: {WHY[flag]}" in text for flag, label in LABELS.items())
    assert env["cg"]("validate", "--strict", RECORD)[0] == 0
    code, out = decide(env, *DECISION, *why)
    assert code == 1 and f"exists, not overwritten: {RECORD}" in out
    honest = ["--hard-to-reverse", "a share <0.5 of households and >0.3 of people would move", "--surprising",
              "every estimate with p<0.05 and effects >2% would move", "--trade-off", "vectors of type list<double> in C++"]
    assert decide(env, "Thresholds", *DECISION[1:], *honest)[0] == 0  # no request of the template (re-check R2)
    # A changed decision supersedes the old one, which code sets superseded, once; nothing else is superseded.
    (project / "README.md").write_text("# Project\n", encoding="utf-8")
    later = ["Person weights", "--decision", "The headcount uses person weights.", *why]
    assert "not an accepted decision record" in decide(env, *later, "--supersedes", "README.md")[1]
    assert decide(env, *later, "--supersedes", RECORD)[0] == 0
    assert "status: superseded" in (project / RECORD).read_text(encoding="utf-8")
    newer = (project / ".cg-docs" / "decisions" / "2026-11-25-person-weights.md").read_text(encoding="utf-8")
    assert f'supersedes: "{RECORD}"' in newer and "status: accepted" in newer
    assert env["cg"]("validate", "--strict")[0] == 0
    code, out = decide(env, "Village weights", *DECISION[1:], *why, "--supersedes", RECORD)
    assert code == 1 and "not an accepted decision record" in out
    # validate holds a record written by hand to the same three.
    hand = project / ".cg-docs" / "decisions" / "2026-11-26 by hand #2.md"
    hand.write_text(front("decision", "proposed") + "\n## Decision\n\nHousehold weights.\n", encoding="utf-8")
    assert env["cg"]("validate", str(hand))[0] == 0  # a proposed record is still being written (review F3)
    hand.write_text(front("decision", "accepted", "decided-by: Test Human\n") + "\n## Decision\n\nHousehold weights.\n\n"
                    "## Why it is recorded\n\n- Hard to reverse: every published series would move\n"
                    "- Surprising without context: a reader expects person weights\n", encoding="utf-8")
    code, out = env["cg"]("validate", str(hand))
    assert code == 1 and "'A real trade-off'" in out and "'Hard to reverse'" not in out, out
    hand.write_text(hand.read_text(encoding="utf-8") + "- A real trade-off: two series, or one\n", encoding="utf-8")
    assert decide(env, "Hand weights", *later[1:], "--supersedes", str(hand))[0] == 0  # a name with ' #' (review F2)
    assert env["cg"]("validate", "--strict")[0] == 0
    unclosed = project / ".cg-docs" / "decisions" / "2026-11-27-unclosed.md"  # review F9: refused, no traceback
    unclosed.write_text((project / RECORD).read_text(encoding="utf-8").replace("superseded", "accepted").replace('"\n---\n', '"\n', 1), encoding="utf-8")
    code, out = decide(env, "Other weights", *later[1:], "--supersedes", str(unclosed))
    assert code == 1 and "not an accepted decision record" in out and "status: accepted" in unclosed.read_text(encoding="utf-8")


def test_an_idea_the_human_turned_down_is_kept_with_its_reason_under_out_of_scope(env):
    """Done when 1, the other record of the issue: one file for each idea, with its reason, never written over."""
    reason = "The report is printed in grey, and a second palette would double the work on every figure."
    path = env["project"] / ".cg-docs" / "out-of-scope" / "dark-mode.md"
    for args in (("--out-of-scope", ""), ("--out-of-scope", "tbd"), ("--out-of-scope", reason, "--decision", "x y z"),
                 ("--out-of-scope", "<why the human turned it down>"), ("--out-of-scope", reason, "--supersedes", "a.md")):
        code, out = decide(env, "Dark mode", *args)
        assert code == 1 and "refused" in out and not path.exists(), (args, out)
    assert decide(env, "Dark mode", "--out-of-scope", reason) == (0, "created .cg-docs/out-of-scope/dark-mode.md\n")
    text = path.read_text(encoding="utf-8")
    assert text.startswith("# Dark mode\n") and "Test Human" in text and "2026-11-25" in text and reason in text
    code, out = decide(env, "Dark mode", "--out-of-scope", reason)
    assert code == 1 and "exists, not overwritten: .cg-docs/out-of-scope/dark-mode.md" in out
    assert decide(env, "Ñandú", "--out-of-scope", reason)[1] == "created .cg-docs/out-of-scope/nandu.md\n"  # review F10
    assert "Latin letters" in decide(env, "日本", "--out-of-scope", reason)[1]
    elsewhere = env["project"].parent / "elsewhere"  # review F9: a decisions folder linked from outside the project
    elsewhere.mkdir()
    (elsewhere / "2026-11-20-x.md").write_text(front("decision", "accepted", 'decided-by: "Test Human"\n'), encoding="utf-8")
    try:
        os.symlink(elsewhere, env["project"] / ".cg-docs" / "decisions", target_is_directory=True)
    except OSError:  # Windows without the right to make a link
        return
    code, out = decide(env, *DECISION, *[part for pair in WHY.items() for part in pair], "--supersedes",
                       ".cg-docs/decisions/2026-11-20-x.md")
    assert code == 1 and "not an accepted decision record" in out, out


def test_validate_names_a_word_the_project_glossary_avoids_in_a_draft_intent_or_plan(env):
    """Done when 2, in code: outside the human's words in quotes and outside code, in a draft and at approve only."""
    project = env["project"]
    (project / "GLOSSARY.md").write_text(GLOSSARY, encoding="utf-8")
    said = "uses 'consumption total', which GLOSSARY.md says to avoid: use 'Welfare aggregate'"
    body = INTENT_BODY.replace("the welfare", "the Consumption Total").replace("incomes", "income subtotals")
    path = env["put"]("intent", front("intent", "draft") + body)  # "income" has a condition; "subtotals" is no subtotal
    code, out = env["cg"]("validate", str(path))
    assert code == 0 and said in out and out.count("says to avoid") == 1, out
    code, out = env["cg"]("approve", str(path), "--reply", "Yes.")
    assert code == 1 and said in out
    for kept in ('"the consumption total"', "\n~~~\nthe consumption total\n~~~\n", "`consumption_total`", "`the consumption total`"):
        path.write_text(front("intent", "draft") + INTENT_BODY.replace("the welfare aggregate", kept), encoding="utf-8")
        assert "says to avoid" not in env["cg"]("validate", str(path))[1], kept
    plan = env["put"]("plan", front("plan", "draft") + PLAN_BODY.replace("returns the", "returns, of the consumption total, the"))
    assert said in env["cg"]("validate", str(plan))[1]
    # Once the human said yes, a word the glossary avoids only later names nothing: the yes was to that text.
    assert env["cg"]("approve", str(path), "--reply", "Yes.")[0] == 0
    (project / "GLOSSARY.md").write_text(GLOSSARY.replace("Consumption total", "Consumption total, gini"), encoding="utf-8")
    assert "says to avoid" not in env["cg"]("validate", str(path))[1]
    (project / "GLOSSARY.md").write_text(GLOSSARY.replace("_Avoid_: Consumption total", '- _avoid_: "Consumption total"'),
                                         encoding="utf-8")  # review F8: a line break, quotes, a list item
    path.write_text(front("intent", "draft") + INTENT_BODY.replace("the welfare aggregate", "the consumption\ntotal"), encoding="utf-8")
    assert said in env["cg"]("validate", str(path))[1]
    (project / "GLOSSARY.md").write_bytes(GLOSSARY.replace("per day", "por día").encode("latin-1"))
    assert "GLOSSARY.md is not UTF-8" in env["cg"]("validate", str(path))[1]  # review F7


def test_grilling_offers_a_record_only_on_the_three_conditions_and_challenges_a_word_at_once(env):
    """Done when 1 and 2, in the text the agent reads: grilling's Words and Records, its `decide` lines run as written,
    and the guide, the playbooks, P8, P11, both lenses, the glossary and the start page point at them."""
    text = (CG / "grilling.md").read_text(encoding="utf-8")
    words, records = text[text.index("## Words"):text.index("## Records")], text[text.index("## Records"):]
    assert "say so at once" in words and "Which is it?" in words and "the code" in words and "_Avoid_" in words
    assert "in backticks" in words and "ask that one question first" in records  # review F1 and F11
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
    for name, words in (("principles/P08-reasoning-is-the-artifact.md", "Offer a decision record"),
                        ("lenses/record.md", "a record that `cg.py decide` wrote"),
                        ("principles/P11-shared-language.md", "cg.py validate"), ("lenses/language.md", "cg.py validate")):
        assert words in (CG / name).read_text(encoding="utf-8"), name
    assert "The glossary file parses" not in (CG / "principles/P11-shared-language.md").read_text(encoding="utf-8")  # F6
    glossary = (CG / "GLOSSARY.md").read_text(encoding="utf-8")
    assert "**Decision record**:" in glossary and "**Out-of-scope record**:" in glossary
    assert ".cg-docs/decisions/" in (HUB / "docs" / "v2" / "start.md").read_text(encoding="utf-8")


def test_a_term_of_the_glossary_and_a_line_of_the_template_hold_no_word_to_avoid(env):
    """Review F1: the glossary's own term that holds a word it avoids, and a line the template gives, are not named."""
    plan = env["put"]("plan", front("plan", "draft") + PLAN_BODY)  # its data register: `| ... | Source | Version | ...`
    (env["project"] / "GLOSSARY.md").write_text("**Survey wave**:\nOne round of the survey.\n_Avoid_: wave\n\n**Data "
                                                "provider**: The office that runs it.\n_Avoid_: source, version\n",
                                                encoding="utf-8")
    intent = env["put"]("intent", front("intent", "draft") + INTENT_BODY)  # `| Fact | Source |`, and "the 2019 wave"
    assert "uses 'wave'" in env["cg"]("validate", str(intent))[1]
    intent.write_text(front("intent", "draft") + INTENT_BODY.replace(" wave", " survey wave"), encoding="utf-8")
    assert [env["cg"]("validate", str(path))[1].count("says to avoid") for path in (intent, plan)] == [0, 0]
    assert env["cg"]("approve", str(intent), "--reply", "Yes.")[0] == 0
    (env["project"] / "GLOSSARY.md").write_text(GLOSSARY + "\n**Consumption**:\nWhat a household spends.\n", encoding="utf-8")
    intent.write_text(front("intent", "draft") + INTENT_BODY.replace("the welfare", "the consumption total"), encoding="utf-8")
    assert "uses 'consumption total'" in env["cg"]("validate", str(intent))[1]  # a shorter term hides nothing (re-check R1)
