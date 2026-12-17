"""Tests for status, help and understand (#237, task 2.14, S10; check C13 of the release plan). Status lists every
decision that waits on the human, with its support, a recommendation and its line; help and understand start nothing."""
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
    """Done when 1: each hard stop at which the human decides, and a proposed decision record, is a line of
    `waiting-on-human` that names its file and what waits; a lesson waits once `approve` would keep it (R4, R6)."""
    fill(working(env) / REPORT)
    for kind, body in (("intent", INTENT_BODY), ("plan", BODY)):
        env["put"](kind, front(kind, "draft") + body, "2026-11-27-more.md")
    assert env["cg"]("new", "decision", "The deflator", "--date", "2026-11-27")[0] == 0
    decide(env, D1, act(1, stop(env)))
    review(env, [("determinism", f"{CODE}:1: the share is typed in (P2; fix: compute it)")])
    sign(env)
    write(env, [], "By judgement: whether a household counts as one depends on the survey's design, which no check sees.")
    assert LESSON not in str(waits(env)) and give(env, LESSON, "compound", "lesson")[0] == 0
    lesson, kept = env["project"] / LESSON, (env["project"] / LESSON).read_text(encoding="utf-8")
    assert lesson.write_text(kept.replace(REPORT, "x.md"), encoding="utf-8") and LESSON not in str(waits(env))  # R4
    lesson.write_text(kept, encoding="utf-8")
    assert len(found := waits(env)) == 7, found
    for path, what in ((".cg-docs/brainstorms/2026-11-27-more.md", "(status draft)"), (".cg-docs/plans/2026-11-27-more.md",
                       "(status draft)"), (".cg-docs/decisions/2026-11-27-the-deflator.md", "(status proposed)"),
                       (REPORT, "stops for the human's yes"), (REPORT, "the coordinator decides on 1 findings"),
                       (REPORT, "final report waits"), (LESSON, "plain yes")):
        assert any(w.startswith(path + " (") and what in w for w in found), (path, what, found)
    assert env["cg"]("approve", LESSON, "--reply", "Yes.")[0] == 0 and LESSON not in str(waits(env))
    lesson.write_text(lesson.read_text(encoding="utf-8") + "\nChanged after the yes.\n", encoding="utf-8")
    assert LESSON not in str(waits(env)) and give(env, LESSON, "compound", "lesson")[0] == 0  # its verifier first (R6)
    assert LESSON in str(waits(env)) and lesson.write_text(lesson.read_text(encoding="utf-8").replace(REPORT, "x.md"),
                                                           encoding="utf-8") and LESSON not in str(waits(env))  # N2


def test_status_and_understand_only_read_and_status_gives_each_decision_with_its_support_and_a_recommendation(env):
    """Done when 1, the text: each waiting item once, with its file, what supports the recommendation, the risk and a
    line a row of the guide opens. Neither playbook writes, records or opens data; understand needs no setup."""
    for name, said in (("status", ("You change no file", "you open no data file", "every line of `waiting-on-human`",
                                   "Add none", "by its path", "unknown", "measured, inferred or guess",
                                   "- what supports your recommendation: the lines of that file, cited by number",
                                   "your recommendation, with its reason and its risk", "Give at most three lines",
                                   "When nothing waits, say that nothing waits", "`/cg brainstorm <the intent's path>`",
                                   "| a proposed amendment of a plan |", "`/cg compound <the lesson's path>`",
                                   "which the coordinator decides", "no line records a yes to it: recommend that the "
                                   "human delete the proposed file first")),
                       ("understand", ("You change no file", "from the record", "inferred", "did not land",
                                       "`git log -L` on a code file", "A shorter version", "GLOSSARY.md",
                                       "Open no data file, also to show an example")),
                       ("compound", ("or status lists one under `waiting-on-human`, read it and go to section 5",)),
                       ("brainstorm", ("or decided and not approved as it now reads",)), ("work", ("go to the "
                       "review first",)), ("../SKILL", ("except the findings of a review",))):  # R2 to R14, N1, N3
        text = (CG / "playbooks" / f"{name}.md").read_text(encoding="utf-8")
        ran = lines_run(text) if name in ("status", "understand") else []  # these two only list, and write nothing
        assert [words for words in said if words not in text] == [] and all(line.startswith(LISTS) and not re.search(
            r"--(run|rerun|reply|decide|verdict)\b", line) for line in ran), (name, ran)
    table = re.findall(r"^\| [^|]+ \| `/cg (\w+)\b", (CG / "playbooks" / "status.md").read_text(encoding="utf-8"), re.M)
    assert set(table) == {"brainstorm", "plan", "work", "review", "compound"} and set(table) <= TYPED, table
    rows = [line for line in GUIDE.splitlines() if line.startswith(("| The human, with nothing after `/cg`",
                                                                    "| The human, with `understand` after `/cg`"))]
    assert len(rows) == 2 and "`--playbook status`" in rows[0] and all(words in rows[1] for words in (
        "`--playbook understand`", "It opens before setup too", "a stop does not keep you from explaining")), rows
    for config in (False, True):
        if config:
            env["config"]()
        for asked in ("status", "understand"):
            state = json.loads(env["cg"]("status", "--guide", "--playbook", asked, "--json")[1])
            opens = asked if config or asked == "understand" else "setup"
            assert state["playbook"].endswith(f"{opens}.md") and state["next"] == f"read playbooks/{opens}.md" + (
                "" if opens == asked else "; status opens once setup is done"), state  # R8 (M5), R9


def test_help_gives_at_most_three_candidates_and_starts_nothing():
    """Done when 2: the row for help sends the agent to Help, which names at most three candidates, each a line a row
    of the guide opens, and starts nothing: no cg.py line but status, no playbook followed, no file written."""
    row = next(line for line in GUIDE.splitlines() if line.startswith("| The human, with `help` after `/cg`"))
    part = GUIDE[GUIDE.index("## Help"):GUIDE.index("## What holds in every playbook")]
    for words in ("at most three candidates", "you recommend first", "It starts nothing", "writes no file",
                  "The human sends the line", "read the playbook", "from a row of section 2's table",
                  "A yes to your reply starts nothing: give the line again"):  # R5 of the review
        assert words in part, words
    assert "Help" in row.split("|")[2] and "which line to type" in row and named_commands(part) <= {"status"} and not \
        lines_run(part) and all(re.search(r"\bno\b|nothing", s) for s in re.split(r"(?<=\.)\s", part) if re.search(
            r"\b(follow|run|start|writ|open)", s)), part  # R8: each sentence that names a step says Help takes none
    assert {"status", "understand", "help"} <= TYPED and TYPED - {"help"} <= {p.stem for p in (CG / "playbooks").glob("*.md")}


def test_238_g12_a_review_with_verdicts_missing_names_no_pack_as_missing(env):
    """#238 part 2, round 2 (G12): the verifiers of a review that have not spoken are no packs to install."""
    fill(working(env) / REPORT)
    before = json.loads(env["cg"]("status", "--json")[1])
    assert give(env, REPORT, "review", "contract", "PASS", "independent")[0] == 0
    after = json.loads(env["cg"]("status", "--json")[1])
    assert (after["packs-missing"], after["add-command"]) == (before["packs-missing"], before["add-command"]), after
