"""Tests for status, help and understand (#237, task 2.14, slice S10; check C13 of the release plan). Status lists every
decision that waits on the human, and its playbook gives each with what supports it, a recommendation and the line that
records the answer. Help gives at most three candidates and starts nothing. Understand explains and changes nothing."""
import json
import re

from test_artifacts import CG, INTENT_BODY, env, front  # noqa: F401  (env is a fixture)
from test_compound import LESSON, write
from test_final_reply import D1, act, decide, sign, stop
from test_guide import named_commands
from test_plan import lines_run
from test_review import review
from test_verifiers import give, working
from test_work import BODY, CODE, REPORT, fill

GUIDE = (CG / "SKILL.md").read_text(encoding="utf-8")
TYPED = set(re.findall(r"with `(\w+)` after `/cg`", GUIDE))  # what the guide's rows open
LISTS = ("status", "evidence --report", "route", "conformance", "lessons", "validate")  # each lists and writes nothing


def waits(env):
    return json.loads(env["cg"]("status", "--json")[1])["waiting-on-human"]


def test_status_lists_every_decision_that_waits_on_the_human(env):
    """Done when 1: each hard stop of the glossary at which the human decides, and a proposed decision record, is a line
    of `waiting-on-human` that names its file and what waits. New here: a lesson waits once every verifier of compound
    gave a verdict on its text that holds no P0 or P1, as `approve` asks; before, it is compound's to finish."""
    fill(working(env) / REPORT)
    for kind, body in (("intent", INTENT_BODY), ("plan", BODY)):
        env["put"](kind, front(kind, "draft") + body, "2026-11-27-more.md")
    assert env["cg"]("new", "decision", "The deflator", "--date", "2026-11-27")[0] == 0
    decide(env, D1, act(1, stop(env)))
    review(env, [("determinism", f"{CODE}:1: the share is typed in (P2; fix: compute it)")])
    sign(env)
    write(env, [], "By judgement: whether a household counts as one depends on the survey's design, which no check sees.")
    assert not any(LESSON in w for w in waits(env))
    assert give(env, LESSON, "compound", "lesson")[0] == 0
    found = waits(env)
    for path, what in ((".cg-docs/brainstorms/2026-11-27-more.md", "(status draft)"), (".cg-docs/plans/2026-11-27-more.md",
                       "(status draft)"), (".cg-docs/decisions/2026-11-27-the-deflator.md", "(status proposed)"),
                       (REPORT, "stops for the human's yes"), (REPORT, "findings of its review"),
                       (REPORT, "final report waits"), (LESSON, "plain yes")):
        assert any(w.startswith(path + " (") and what in w for w in found), (path, what, found)
    assert len(found) == 7, found
    assert env["cg"]("approve", LESSON, "--reply", "Yes.")[0] == 0 and not any(LESSON in w for w in waits(env))


def test_status_and_understand_only_read_and_status_gives_each_decision_with_its_support_and_a_recommendation(env):
    """Done when 1, the text: each waiting item once, with its file, what supports the recommendation, the risk and a
    line a row of the guide opens. Neither playbook writes, records or opens data; understand needs no setup."""
    for name in ("status", "understand"):
        text = (CG / "playbooks" / f"{name}.md").read_text(encoding="utf-8")
        ran = lines_run(text)
        assert all(line.startswith(LISTS) and not re.search(r"--(run|rerun|reply|decide|verdict)\b", line)
                   for line in ran) and "You change no file" in text and "no data file" in text, (name, ran)
    for words in ("every line of `waiting-on-human`", "Add none", "by its path", "what supports", "unknown",
                  "measured, inferred or guess", "your recommendation, with its reason and its risk", "nothing waits"):
        assert words in (CG / "playbooks" / "status.md").read_text(encoding="utf-8"), words
    table = re.findall(r"^\| [^|]+ \| `/cg (\w+)`", (CG / "playbooks" / "status.md").read_text(encoding="utf-8"), re.M)
    assert set(table) == {"brainstorm", "plan", "work", "review", "compound"} and set(table) <= TYPED, table
    for words in ("from the record", "git log", "inferred", "did not land", "A shorter version", "GLOSSARY.md"):
        assert words in (CG / "playbooks" / "understand.md").read_text(encoding="utf-8"), words
    rows = [line for line in GUIDE.splitlines() if line.startswith(("| The human, with nothing after `/cg`",
                                                                    "| The human, with `understand` after `/cg`"))]
    assert len(rows) == 2 and "`--playbook status`" in rows[0] and "`--playbook understand`" in rows[1], rows
    for config in (False, True):
        if config:
            env["config"]()
        for asked in ("status", "understand"):
            state = json.loads(env["cg"]("status", "--guide", "--playbook", asked, "--json")[1])
            opens = asked if config or asked == "understand" else "setup"
            assert state["playbook"].endswith(f"{opens}.md") and state["next"].startswith(f"read playbooks/{opens}.md")


def test_help_gives_at_most_three_candidates_and_starts_nothing():
    """Done when 2: the row for help sends the agent to Help, which names at most three candidates, each a line a row
    of the guide opens, and starts nothing: no cg.py line but status, no playbook followed, no file written."""
    row = next(line for line in GUIDE.splitlines() if line.startswith("| The human, with `help` after `/cg`"))
    part = GUIDE[GUIDE.index("## Help"):GUIDE.index("## What holds in every playbook")]
    assert "Help" in row.split("|")[2] and named_commands(part) <= {"status"} and not lines_run(part), part
    for words in ("at most three candidates", "you recommend first", "It starts nothing", "writes no file",
                  "The human sends the line", "read the playbook", "from a row of section 2's table"):
        assert words in part, words
    assert {"status", "understand", "help"} <= TYPED and TYPED - {"help"} <= {p.stem for p in (CG / "playbooks").glob("*.md")}
