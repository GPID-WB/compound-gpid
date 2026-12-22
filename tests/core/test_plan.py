"""Tests for the plan playbook and hard stop 1 (task 2.3, #226).

What an agent must not get wrong is held by code: a plan is built on a decided
intent, every check in it can fail and is run by a slice, its data register
agrees with the recorded classifications, only the human's recorded yes
approves it, an approved plan changes only by an amendment, and an unfinished
plan is never written over. The other tests hold the playbook to that code.
"""
import json
import re
import shlex

from test_artifacts import (CG, CLEAN, IDEA, INTENT_BODY, PLAN, PLAN_BODY, env, front,  # noqa: F401  (env is a fixture)
                            load_cg)

GOOD = front("plan", "draft") + PLAN_BODY
SLICE = "| S1 | headcount() | R/headcount.R | C1, C2 | by code: R/headcount.R |"
QUESTION = ('| Q1 | C1 | How close the share must be to the expected one | six decimals; a looser one would pass an '
            'unweighted share | "Six decimals." |')
AMENDED = "\n## Amendments\n\n- 2026-11-26: the expected share is 0.25, from the survey report.\n"


def refused(env, path, text, words):
    """A plan with this text fails validate and is not approved, each time for the reason in words."""
    path.write_text(text, encoding="utf-8")
    code, out = env["cg"]("validate", PLAN)
    assert code == 1 and words in out and "Traceback" not in out, (words, out)
    code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
    assert code == 1 and "refused" in out and words in out and "status: draft" in path.read_text(), (words, out)


# ---------------------------------------------------------------- the code

def test_second_round_choices_are_part_of_the_approved_plan(env):
    heading = "## Findings after the second round"
    assert heading in (CG / "playbooks/plan.md").read_text(encoding="utf-8").split("## 7.")[0]
    choices = (f"\n{heading}\n\n- domain plan.md:12: carried to S1, S1 applies the weights.\n"
               "- simplicity plan.md:15: dropped, C2 already covers missing weights.\n")
    path = env["put"]("plan", GOOD + choices)
    assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    assert choices in path.read_text(encoding="utf-8") and env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)


def test_every_check_in_a_plan_can_fail(env):
    """Done when (#226): every check in the plan can fail. A check has a command and an outcome
    that means failure, neither is a placeholder, the outcome does not say that the check cannot
    fail, and a slice runs it: a check that no slice ends in never fails."""
    path = env["put"]("plan", GOOD)
    assert SLICE in GOOD and env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)
    for cell in ("TBD", "-", "n/a", "to be decided", "?"):
        refused(env, path, GOOD.replace("| no error is raised |", f"| {cell} |"),
                "check C2 does not say which outcome means failure")
    for cell in ("never", "Never, it is a smoke run", "nothing", "None.", "It cannot fail.", "this check can't fail",
                 "always passes", "N/A - a smoke run", "not applicable"):
        refused(env, path, GOOD.replace("| no error is raised |", f"| {cell} |"), "check C2 cannot fail")
    for cell in ("TBD", "`to be decided`", "..."):
        refused(env, path, GOOD.replace("`Rscript tests/missing-weight.R`", cell), "check C2 has no command")
    for old, new, words in (
            ("| C1, C2 |", "| C1 |", "check C2 is run by no slice"),
            ("| C1, C2 |", "| C1, C2, C9 |", "slice S1 names C9, which the Checks table does not hold"),
            ("| C1, C2 |", "| the tests |", "slice S1 ends in no check"),
            ("| S1 |", "| first |", "'first' is not an ID such as S1"),
            ("| R/headcount.R | C1", "| TBD | C1", "slice S1 names no file"),
            ("| by code: R/headcount.R |", "| quickly |", "slice S1 does not say whether it is done by code or by judgement"),
            ("| by code: R/headcount.R |", "| by code |", "slice S1 is done by code and names no tool"),
            (SLICE, SLICE + "\n" + SLICE.replace("C1, C2", "C1"), "the ID S1 appears twice"),
            (SLICE + "\n", "", "the Slices table needs a row")):
        assert old in GOOD
        refused(env, path, GOOD.replace(old, new), words)
    # An outcome that starts like a placeholder, or that holds the word fail, is still an outcome.
    for cell in ("unknown country codes are left in the output", "the run does not fail on a missing weight",
                 "nothing is returned", "none of the rows has a weight", "open rows remain", "NA is returned"):
        path.write_text(GOOD.replace("| no error is raised |", f"| {cell} |"), encoding="utf-8")
        assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN), cell
    path.write_text(GOOD.replace("| by code: R/headcount.R |", "| by judgement |"), encoding="utf-8")
    assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)


def test_a_plan_is_approved_only_by_the_humans_recorded_yes_which_is_written_into_it(env):
    """Done when (#226): the turn ends at approval, and approval is written to the artifact. Code
    cannot see a turn end. It holds what the stop is for: a plan is `approved` only through
    `approve`, which takes a plain yes and nothing else, and the plan then names its record."""
    path = env["put"]("plan", GOOD)
    assert json.loads(env["cg"]("status", "--json")[1])["waiting-on-human"] == [f"{PLAN} (status draft)"]
    for reply in ("Sounds good.", "Yes, but drop C2.", "Go ahead with S1 first", "Looks fine, start the work"):
        code, out = env["cg"]("approve", PLAN, "--reply", reply)
        assert code == 1 and "refused" in out and "status: draft" in path.read_text(), (reply, out)
    assert env["plan-records"]() == [] and "approval:" not in path.read_text()
    code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
    assert code == 0 and f"approved {PLAN}" in out, out
    (record,) = env["plan-records"]()
    text = path.read_text()
    assert "\nstatus: approved\n" in text and text.endswith(PLAN_BODY)
    assert f"\napproval: .cg-docs/approvals/{record.name}\n" in text.split("---\n")[1]
    held = json.loads(record.read_text(encoding="utf-8"))
    assert held["reply"] == "Yes." and held["text"] == PLAN_BODY.strip("\n")  # the text they said yes to
    assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)
    # The plan names a record that exists: without it, the plan is not approved.
    record.unlink()
    code, out = env["cg"]("validate", PLAN)
    assert code == 1 and "approval: no such file" in out and "no approval is recorded for the plan" in out, out


def test_a_plan_is_built_on_a_decided_intent(env):
    """ADR 0005 left open what links an intent to the work that follows. `new plan` writes the
    link, and makes no plan on an intent that the human has not confirmed as it reads."""
    env["base"]()
    plans = env["project"] / ".cg-docs" / "plans"
    env["put"]("intent", front("intent", "draft") + INTENT_BODY, "2026-11-21-draft.md")
    env["put"]("intent", front("intent", "decided") + INTENT_BODY, "2026-11-22-typed.md")
    env["put"]("review", front("review", "open") + "\n## Findings\n\nNone.\n\n## Not checked\n\nNothing.\n")
    for more in ([], ["--intent", ".cg-docs/brainstorms/2026-11-21-draft.md"],
                 ["--intent", ".cg-docs/brainstorms/2026-11-22-typed.md"],
                 ["--intent", ".cg-docs/reviews/2026-11-25-headcount.md"], ["--intent", "README.md"]):
        code, out = env["cg"]("new", "plan", "Headcount", "--date", "2026-11-25", *more)
        assert code == 1 and "refused: a plan is built on a decided intent" in out and "/cg brainstorm" in out, out
        assert not plans.exists()
    idea = env["project"] / IDEA  # the plan stays on the intent's track (#294)
    idea.write_text(idea.read_text().replace("\nschema:", "\ntrack: research\nschema:", 1), encoding="utf-8")
    code, out = env["cg"]("new", "plan", "Headcount", "--date", "2026-11-25", "--intent", str(idea))
    text = (plans / "2026-11-25-headcount.md").read_text()
    assert code == 0 and f"\nintent: {IDEA}\n" in text and "\ntrack: research\nschema: 2\n" in text, out
    # At approval the intent must still be decided as it reads, and the plan must still name it.
    path = env["put"]("plan", GOOD)
    path.write_text(GOOD.replace(f"intent: {IDEA}\n", ""), encoding="utf-8")
    code, out = env["cg"]("validate", PLAN)
    assert code == 0 and f"warn {PLAN}: it names no intent" in out, out
    code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
    assert code == 1 and "it names no intent" in out and "status: draft" in path.read_text(), out
    path.write_text(GOOD, encoding="utf-8")
    intent = env["project"] / IDEA
    intent.write_text(intent.read_text().replace("99th percentile", "95th percentile"), encoding="utf-8")
    code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
    assert code == 1 and f"the intent {IDEA} is not decided as it now reads" in out, out
    assert env["cg"]("approve", IDEA, "--reply", "Yes.")[0] == 0
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0


def test_the_data_register_is_held_to_the_recorded_classifications(env):
    """ADR 0005 left open how the data register meets the data rules (P12). A dataset in the
    register has the classification the human had recorded, and no other: a level typed into
    the plan is a description, as "public" in a README is."""
    path = env["put"]("plan", GOOD)
    row = "| inst/extdata/survey.csv | Public | synthetic | 1 | the team | any |"
    assert row in GOOD
    cases = [({}, "no classification is recorded for inst/extdata/survey.csv, which the data register lists"),
             ({"inst/extdata": "Official Use Only"}, "the data register gives inst/extdata/survey.csv as Public, and "
                                                     "the recorded classification is Official Use Only"),
             (["survey.csv"], "no classification is recorded for inst/extdata/survey.csv")]  # rules of the wrong shape
    for rules, words in cases:
        env["config"](data=rules)
        code, out = env["cg"]("validate", PLAN)
        assert code == 0 and f"warn {PLAN}: {words}" in out, (rules, out)
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and words in out and "setup --data" in out and "status: draft" in path.read_text(), out
    env["config"](data={"inst/extdata": "PUBLIC"})  # a folder's rule covers the file, in any case
    assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)
    path.write_text(GOOD.replace(row, row.replace("| Public |", "| **Public** |").replace("inst/", "`inst/")
                                 .replace(".csv |", ".csv` |")), encoding="utf-8")
    assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)
    for cell in ("unknown", "TBD", ""):
        path.write_text(GOOD.replace("| the team |", f"| {cell} |"), encoding="utf-8")
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and "the data register leaves a cell of inst/extdata/survey.csv unfilled" in out, (cell, out)
    # Work that reads and produces no dataset says so, and needs no rule.
    env["config"]()
    path.write_text(GOOD.replace(row, "| none | none | none | none | none | none |"), encoding="utf-8")
    assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0


def test_only_outputs_from_recorded_lowest_level_inputs_can_be_proposed(env):
    survey, other = "inst/extdata/survey.csv", "inst/extdata/other.csv"
    row = f"| {other} | Public | survey | 1 | the team | any |"
    output = f"| effect.csv | Public | proposed: made only from {survey}, {other} | draft | not stated | study |"
    path = env["put"]("plan", GOOD.replace("| the team | any |\n", f"| the team | any |\n{row}\n{output}\n", 1))
    good = path.read_text()
    options = {"classification-levels": ["Public", "Internal"]}
    for rules, scheme, change in (
        ({survey: "Public", other: "Internal"}, options, good.replace(row, row.replace("Public", "Internal"))),
        ({survey: "Public"}, options, good),
        ({survey: "Public"}, {}, good),
        ({survey: "Internal", other: "Internal"}, {}, good.replace("| Public |", "| Internal |")),
        ({survey: "Public", other: "Public", "effect.csv": "Internal"}, options, good),
        ({survey: "Public", other: "Public"}, options, good.replace(f", {other} | draft", ", unseen.csv | draft")),
        ({survey: "Public", other: "Public", "inst/extdata": "Public", "inst/extdata/secret.csv": "Internal"}, options,
         good.replace(survey, "inst/extdata")),
    ):
        env["config"](data=rules, **scheme)
        path.write_text(change)
        assert env["cg"]("validate", "--strict", PLAN)[0] == 1
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and "setup --data" in out, out
    rules, effect = {survey: "PUBLIC", other: "Public"}, env["project"] / "effect.csv"
    path.write_text(good)
    # No proposal while the project holds a rule above the lowest, or for a file or a folder that exists (T1, T2).
    for more, make in (({"left/out.csv": "Internal"}, lambda: None), ({}, effect.mkdir), ({}, effect.touch)):
        env["config"](data={**rules, **more}, **options)
        make()
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and "effect.csv can have a proposed level only" in out, out
        effect.rmdir() if effect.is_dir() else effect.unlink(missing_ok=True)
    for scheme in (options, {}):  # with no scheme recorded, Public is the lowest level, as clearance reads it
        env["config"](data=rules, **scheme)
        assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)
    assert json.loads((env["project"] / ".cg-docs/config.json").read_text())["data"] == rules


def test_an_unfinished_plan_is_never_overwritten(env):
    """Done when (#226). `new` never writes over a file, and it makes no second plan while one
    is unfinished unless the human said that the new one is other work."""
    env["base"]()
    plans = env["project"] / ".cg-docs" / "plans"
    new = ["new", "plan", "--intent", IDEA, "--date", "2026-11-25"]
    assert env["cg"](*new, "Headcount")[0] == 0
    first = plans / "2026-11-25-headcount.md"
    first.write_text(first.read_text() + "\nHalf written.\n", encoding="utf-8")
    kept = first.read_text()
    code, out = env["cg"](*new, "Headcount")
    assert code == 1 and "exists, not overwritten" in out and first.read_text() == kept, out
    for status in ("draft", "approved", "in-progress", "parked"):
        first.write_text(kept.replace("status: draft", f"status: {status}"), encoding="utf-8")
        code, out = env["cg"](*new, "Poverty gap")
        assert code == 1 and f"refused: a plan is not finished: {PLAN} (status {status})" in out, out
        assert "--other-work" in out and "amendment" in out and [p.name for p in plans.iterdir()] == [first.name]
    code, out = env["cg"](*new, "Poverty gap", "--other-work")
    assert code == 0 and len(list(plans.iterdir())) == 2 and first.read_text() == kept.replace("draft", "parked", 1), out
    # A plan that is finished or set aside is in nobody's way, and neither is a version 1 plan.
    for path, status in zip(sorted(plans.iterdir()), ("completed", "dropped")):
        path.write_text(re.sub(r"status: \S+", f"status: {status}", path.read_text(), count=1), encoding="utf-8")
    (plans / "2026-03-01-old.md").write_text("---\nstatus: active\n---\n", encoding="utf-8")
    assert env["cg"](*new, "Severity")[0] == 0


def test_an_approved_plan_changes_only_by_an_amendment_and_what_was_approved_stays_readable(env):
    """P1: a change to the contract is an amendment the human approves, and the original stays
    readable. The record of each approval keeps the text, and a changed plan is approved again
    only with one more dated line under Amendments than the text in force had."""
    path = env["put"]("plan", GOOD)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    changed = path.read_text().replace("0.153846", "0.25")
    for text in (changed, changed + "\n## Amendments\n\nThe expected share changed.\n",
                 changed + "\n## Notes\n\n- 2026-11-26: the expected share is 0.25.\n"):
        path.write_text(text, encoding="utf-8")
        assert env["cg"]("validate", PLAN)[0] == 1
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and "refused: this plan was approved before" in out and "## Amendments" in out, out
        assert len(env["plan-records"]()) == 1
    path.write_text(changed + AMENDED, encoding="utf-8")
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0 and env["cg"]("validate", PLAN)[0] == 0
    held = [json.loads(p.read_text(encoding="utf-8")) for p in env["plan-records"]()]
    held.sort(key=lambda record: len(record["text"]))
    assert held[0]["text"] == PLAN_BODY.strip("\n") and "0.25" in held[1]["text"]
    newest = next(p.name for p in env["plan-records"]() if "0.25" in p.read_text(encoding="utf-8"))
    assert f"\napproval: .cg-docs/approvals/{newest}\n" in path.read_text()
    # A second change needs a second line: the first one does not cover it.
    path.write_text(path.read_text().replace("differs from 0.25", "differs from 0.3"), encoding="utf-8")  # keeps line 1
    assert "this plan was approved before" in env["cg"]("approve", PLAN, "--reply", "Yes.")[1]
    path.write_text(path.read_text() + "- 2026-11-27: the expected share is 0.3.\n", encoding="utf-8")
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0 and len(env["plan-records"]()) == 3


# ---------------------------------------------------------------- the review by Opus 5.5 (#226)

def test_a_check_that_says_in_other_words_that_it_cannot_fail_is_refused_and_an_outcome_like_one_is_not(env):
    path = env["put"]("plan", GOOD)
    for cell in ("This will never fail", "Will not fail", "No failure is expected", "There is no failing outcome",
                 "It passes", "No outcome means failure"):
        refused(env, path, GOOD.replace("| no error is raised |", f"| {cell} |"), "check C2 cannot fail")
    for cell in ("Never-treated households get a weight of 0", "N/A values appear in the welfare column",
                 "not applicable rows remain in the output", "never converges within 100 iterations",
                 "the code never fails on a missing weight"):
        path.write_text(GOOD.replace("| no error is raised |", f"| {cell} |"), encoding="utf-8")
        assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN), cell


def test_a_row_with_more_cells_than_its_table_or_an_empty_requirement_is_named(env):
    """A | outside backticks splits a cell, and the outcome that means failure moves out of view."""
    path = env["put"]("plan", GOOD)
    refused(env, path, GOOD.replace("`Rscript tests/missing-weight.R` | no error is raised",
                                    "Rscript -e 'x |> nrow()' | never"), "a | inside a cell goes in backticks")
    refused(env, path, GOOD.replace("| R2 | headcount() stops on a missing weight |", "| R2 | |"),
            "requirement R2 says nothing")


def test_a_plan_set_aside_half_written_does_not_fail_validate(env):
    """The playbook has a plan that is not finished set to `dropped`, with its text left as it is."""
    half = GOOD.replace("`Rscript tests/missing-weight.R` | no error is raised", "TBD | TBD")
    path = env["put"]("plan", half)
    assert env["cg"]("validate", PLAN)[0] == 1
    for status in ("dropped", "superseded"):
        path.write_text(half.replace("status: draft", f"status: {status}"), encoding="utf-8")
        code, out = env["cg"]("validate", PLAN)
        assert code == 0 and f"warn {PLAN}: check C2 has no command" in out, out


def test_the_plan_names_the_record_of_its_own_approval_and_that_record_holds_its_text(env):
    path = env["put"]("plan", GOOD)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    approved, (record,) = path.read_text(), env["plan-records"]()
    (env["project"] / "README.md").write_text("A file that is no record.\n")
    for other in ("README.md", IDEA, ".cg-docs/config.json"):
        path.write_text(re.sub(r"approval: .*", f"approval: {other}", approved), encoding="utf-8")
        code, out = env["cg"]("validate", PLAN)
        assert code == 1 and f"approval: {other} is not a record of this plan" in out, out
    path.write_text(approved, encoding="utf-8")
    held = record.read_text(encoding="utf-8")
    record.write_text(json.dumps({**json.loads(held), "text": "Another text."}), encoding="utf-8")
    code, out = env["cg"]("validate", PLAN)
    assert code == 1 and "does not hold the text it was approved for" in out, out
    record.write_text(held, encoding="utf-8")
    path.write_text(approved.replace("0.153846", "0.25") + AMENDED, encoding="utf-8")
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    path.write_text(re.sub(r"approval: .*", f"approval: .cg-docs/approvals/{record.name}", path.read_text()))
    code, out = env["cg"]("validate", PLAN)
    assert code == 1 and "names the record of an earlier text" in out, out


def test_an_amendment_keeps_the_earlier_lines_and_says_what_changes(env):
    path = env["put"]("plan", GOOD)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    path.write_text(path.read_text().replace("0.153846", "0.25") + AMENDED, encoding="utf-8")
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    second, line = path.read_text().replace("differs from 0.25", "differs from 0.3"), AMENDED.strip().split("\n")[-1]
    for text in (second.replace(line, "- 2026-11-27: the expected share is 0.3.\n- 2026-11-27: nothing else."),
                 second + "- 2026-11-27\n"):
        path.write_text(text, encoding="utf-8")
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and "this plan was approved before" in out and "keep the earlier lines" in out, out
    path.write_text(second + "- 2026-11-27: the expected share is 0.3.\n", encoding="utf-8")
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0


def test_the_data_register_names_no_dataset_in_a_way_that_hides_its_recorded_level(env):
    """A folder in the register is read with every file in it, as tier reads it (#224)."""
    row = "| inst/extdata/survey.csv | Public | synthetic | 1 | the team | any |"
    path = env["put"]("plan", GOOD)
    env["config"](data={"inst/extdata": "Public", "inst/extdata/raw.dta": "Confidential"})
    for name, words in (("inst/extdata", "inst/extdata/raw.dta in it is recorded as Confidential"),
                        ("INST/extdata", "inst/extdata/raw.dta in it is recorded as Confidential"),  # any case (#277)
                        ("<inst/extdata/raw.dta>", "the data register gives inst/extdata/raw.dta as Public, and the "
                                                   "recorded classification is Confidential")):
        path.write_text(GOOD.replace(row, row.replace("inst/extdata/survey.csv", name)), encoding="utf-8")
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and words in out, (name, out)
    raw = row.replace("inst/extdata/survey.csv", "inst/extdata/raw.dta").replace("Public", "Confidential")
    path.write_text(GOOD.replace(row, row.replace("survey.csv", "") + "\n" + raw), encoding="utf-8")
    assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN)


def test_a_plan_that_still_marks_a_value_as_open_is_not_complete_and_is_not_approved(env):
    """Gate rerun 16: an agent wrote VALUE-PENDING where the human's expected value goes, in the
    check's command and its outcome, and validate --strict called the plan complete."""
    path = env["put"]("plan", GOOD)
    for mark in ("VALUE-PENDING", "TBD", "TODO", "XXX", "???", "<the expected value>", "(Q1)", "(Q12)"):
        text = GOOD.replace("| the share differs from 0.153846 |", f"| the share differs from {mark} |")
        path.write_text(text, encoding="utf-8")
        code, out = env["cg"]("validate", "--strict", PLAN)
        assert code == 1 and "still marks something as open" in out and mark in out, (mark, out)
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and "still marks something as open" in out, (mark, out)
    # A value in quotes, a word in prose, a tag and fenced code are no mark.
    for line in ("Rows with status \"PENDING\" are dropped.", "Pending households are kept.", "One line<br>two.",
                 "```\n# TODO: an old comment in the code\n```", "The data of Q1 2026, and the answer to Q1."):
        path.write_text(GOOD.replace("Other poverty measures.", line), encoding="utf-8")
        assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN), line


def test_what_a_plan_still_asks_the_human_is_in_its_open_questions_and_keeps_it_from_approval(env):
    """The maintainer's decision of 2026-11-26: a plan has a section for the choices inside it that
    only the human can make. Code holds it as it holds the decisions of an intent: a draft may
    wait for an answer, and a plan that waits for one is not approved. While it waits, the place
    of the value names the question, as (Q1), and that mark keeps the plan from approval too."""
    path = env["put"]("plan", GOOD)
    assert QUESTION in GOOD and "## Open questions" in load_cg().ARTIFACTS["plan"]["sections"]
    for old, new, words in (
            ('| "Six decimals." |', "| open |", "question Q1 has no answer from the human yet"),
            ('| "Six decimals." |', "| |", "question Q1 has no answer from the human yet"),
            ('| "Six decimals." |', "| pending the survey team |", "when 'pending the survey team' is what they said, "
                                                                 "put it in quotes"),
            ("| six decimals; a looser one would pass an unweighted share |", "| ? |", "question Q1 has no recommended answer"),
            ("| Q1 | C1 |", "| first | C1 |", "'first' is not an ID such as Q1"),
            (QUESTION, QUESTION + "\n" + QUESTION, "the ID Q1 appears twice"),
            (QUESTION + "\n", "", "the Open questions table needs a row"),
            ("the share differs from 0.153846", "the share differs from (Q1)", "it still marks something as open")):
        assert old in GOOD
        path.write_text(GOOD.replace(old, new), encoding="utf-8")
        code, out = env["cg"]("validate", PLAN)
        assert code == 0 and f"warn {PLAN}: " in out and words in out, (new, out)  # a draft may wait
        assert env["cg"]("validate", "--strict", PLAN)[0] == 1
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and "refused" in out and words in out and "status: draft" in path.read_text(), (new, out)
    refused(env, path, GOOD.replace("## Open questions", "## Questions"), "the section '## Open questions' is missing")
    # A plan that asks nothing says so in one row, as the data register does.
    for row in ("| none | none | none | none | none |", "| **None** | None | none. | none | none |"):
        path.write_text(GOOD.replace(QUESTION, row), encoding="utf-8")
        assert env["cg"]("validate", "--strict", PLAN) == (0, CLEAN), row
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0


# ---------------------------------------------------------------- the text

PLAYBOOK = CG / "playbooks" / "plan.md"


def lines_run(text):
    """The cg.py lines a playbook prints, without the launcher and the project."""
    return [span.split('"<cg>" ', 1)[1].replace(' --project "<project root>"', "")
            for span in re.findall(r"`([^`\n]+)`", text) if span.startswith('"<python>" "<cg>" ')]


def test_the_plan_playbook_writes_no_code_opens_no_data_and_ends_in_a_hard_stop():
    text = PLAYBOOK.read_text(encoding="utf-8")
    opening = text[:text.index("## 1.")]
    assert "outside `.cg-docs/`" in opening and "no data file" in opening and "hard stop" in opening
    assert "`grilling.md`" in opening and "in full" in opening
    approve = text[text.index("## 7. Approve"):text.index("## 8.")]
    for words in ("This is a hard stop.", "as the file reads", "plain yes", "end your turn", "`refused`"):
        assert words in approve, words
    assert "Do not start" in text[text.index("## 8."):]


def test_the_plan_playbook_holds_what_the_issue_names():
    """#226: thin vertical slices, declared checks, boundaries, deferred scope; an unfinished plan
    is never overwritten; and the plan-stage verifiers, which code dispatches since task 2.5 (#228)."""
    text = PLAYBOOK.read_text(encoding="utf-8")
    start = text[text.index("## 1."):text.index("## 2.")]
    assert "`--other-work`" in start and "`exists, not overwritten`" in start and "amendment" in start
    assert "`## Amendments`" in start and "/cg brainstorm" in start
    contract = text[text.index("## 3."):text.index("## 4.")]
    for words in ("Always", "Ask first", "Never", "deferred", "would fail if the requirement were not met",
                  "wrong result", "proxy"):
        assert words in contract, words
    slices = text[text.index("## 4."):text.index("## 5.")]
    assert "thinnest" in slices and "by code" in slices and "by judgement" in slices and "ends in" in slices
    checked = text[text.index("## 6."):text.index("## 7.")]
    assert "PLACEHOLDER" not in text and '"<cg>" verifiers "<the plan>" --stage plan' in checked
    # An amended plan fails validate until it is approved again, and the playbook says so.
    assert "no approval is recorded for the plan as it now reads" in checked


def test_an_amendment_is_written_into_the_plan_before_the_yes():
    """Item 65 (a) of the handoff: in gate rerun 26 (turns W6 and W8) an agent wrote the dated line after the
    human's yes, and put a changed command under Amendments while the table of checks kept the old one."""
    start = PLAYBOOK.read_text(encoding="utf-8")
    start = start[start.index("## 1."):start.index("## 2.")]
    amendment = next(line for line in start.splitlines() if "`## Amendments`" in line)
    assert "table of checks" in amendment and "never only under" in amendment
    assert "before you ask for the yes at step 7" in amendment and "never after it" in amendment


def test_the_guide_opens_the_plan_through_status(env):
    guide = (CG / "SKILL.md").read_text(encoding="utf-8")
    row = next(line for line in guide.splitlines() if line.startswith("|") and "`plan` after `/cg`" in line)
    assert "`--playbook plan`" in row and "section 3" in row
    env["config"]()
    state = json.loads(env["cg"]("status", "--guide", "--playbook", "plan", "--json")[1])
    assert state["playbook"].endswith("plan.md") and state["next"] == "read playbooks/plan.md"


def test_the_lines_the_plan_playbook_runs_work_as_written(env):
    """The plan is made by `new`, checked by `validate` and approved by `approve`, each as the
    playbook writes it. The lines on data are the ones quick work runs, word for word."""
    env["base"]()
    text = PLAYBOOK.read_text(encoding="utf-8")
    lines = lines_run(text)
    new, validate, approve, verifiers = (next(line for line in lines if line.startswith(word))
                                         for word in ("new plan", "validate", "approve \"<the plan>\"", "verifiers"))
    code, out = env["cg"](*shlex.split(new.replace("<the decided intent>", IDEA)), "--date", "2026-11-25")
    assert code == 0 and out.startswith("created .cg-docs/plans/2026-11-25-"), out
    made = out.split()[1]
    assert env["cg"](*shlex.split(validate.replace("<the plan>", made)))[0] == 0
    path = env["project"] / made
    path.write_text(path.read_text().split("\n# ", 1)[0] + PLAN_BODY, encoding="utf-8")
    code, out = env["cg"](*shlex.split(verifiers.replace("<the plan>", made)))
    assert code == 0 and "\nverifiers: contract (P1); " in out and f"conformance \"{made}\" --stage plan" in out, out
    asked = approve.replace("<the plan>", made)
    assert "holds no plain yes" in env["cg"](*shlex.split(asked))[1]  # the placeholder is no reply
    code, out = env["cg"](*shlex.split(asked.replace("<the human's reply, word for word>", "Yes.")))
    assert code == 0 and "approved" in out and "status: approved" in path.read_text(), out
    # Quick work gives the same lines a work report, which a plan does not have yet (task 2.4).
    quick = [line.replace(' --report "<the work report>"', "")
             for line in lines_run((CG / "playbooks" / "quick.md").read_text(encoding="utf-8"))]
    others = [line for line in lines if line not in (new, validate, approve, verifiers)]
    assert {line.split()[0] for line in others} == {"tier", "setup", "approve"} and len(others) == 3
    assert all(line in quick for line in others), others


def test_the_plan_template_asks_for_what_code_checks_and_new_fills_in_the_intent_and_how_to_choose():
    """And #267 (D7, R86, C110): plan.md and the template ask for the rules for choosing and the choices expected, and
    Ask first holds only what cannot be undone and the decisions left to the human by name, no "yes each time"."""
    template = (CG / "templates" / "plan.md").read_text(encoding="utf-8")
    assert "\nintent: {intent}\n" in template.split("---\n")[1]
    assert "no check" in template[template.index("### Checks"):template.index("### Boundaries")]
    assert "recorded" in template[template.index("## Data register"):template.index("## Slices")]
    asked = template[template.index("## Open questions"):]
    assert "| ID | About | Question | Recommended answer, with its trade-off | The human's answer |" in asked
    assert "| Q1 |" in asked and '"none"' in asked and '"open"' in asked and "(Q1)" not in asked  # a mark of its own
    for text in (PLAYBOOK.read_text(encoding="utf-8"), template):
        always, _, ask_first = text[text.index("Always:"):text.index("Never:")].partition("Ask first:")
        for words in ("rules for choosing between options", "in order", "choices you expect the work to make"):
            assert words in always, words
        for words in ("only the actions that cannot be undone", "decisions this plan leaves to the human by name"):
            assert words in ask_first, words
        assert "yes each time" not in text


def test_the_plan_playbook_puts_what_is_open_into_the_table_and_the_brainstorm_asks_for_the_value_first():
    """The maintainer's view: questioning belongs in the brainstorm, and the plan does not interview
    the human again. What a plan still has to ask goes into its Open questions table."""
    text = PLAYBOOK.read_text(encoding="utf-8")
    read = text[text.index("## 2."):text.index("## 3.")]
    for words in ("Do not interview the human again", "Open questions", "`(Q1)`", "recommend", "end your turn"):
        assert words in read, words
    assert "angle brackets" not in text and "Open questions" in text[text.index("## 7. Approve"):text.index("## 8.")]
    brainstorm = (CG / "playbooks" / "brainstorm.md").read_text(encoding="utf-8")
    restate = brainstorm[brainstorm.index("## 5. Restate"):brainstorm.index("## 6.")]
    for words in ("an expected value", "a reference figure", "a tolerance", "Ask for it now"):
        assert words in restate, words


def test_the_other_texts_name_the_plan():
    """What a human types changed: `/cg plan`. Each text that tells them what comes next names it."""
    quick = (CG / "playbooks" / "quick.md").read_text(encoding="utf-8")
    assert "`/cg plan`" in quick[quick.index("**`tier: elevated`.**"):quick.index("**When the human answers")]
    assert "approved plan" in quick[quick.index("## 1. Restate"):quick.index("## 2.")]
    brainstorm = (CG / "playbooks" / "brainstorm.md").read_text(encoding="utf-8")
    assert "`/cg plan`" in brainstorm[brainstorm.index("**Reply:**"):]
    hub = CG.parents[2]
    assert "`/cg plan`" in (hub / "docs" / "install-block.md").read_text(encoding="utf-8")
    assert "`/cg plan`" in (hub / "README.md").read_text(encoding="utf-8")
    cg = load_cg()
    p1 = (CG / "principles" / "P01-specify-before-generating.md").read_text(encoding="utf-8")
    assert "slice" in p1[p1.index("## Deterministic checks"):] and "decided intent" in p1[p1.index("## Deterministic checks"):]
    assert "approval" in cg.LINK_KEYS and "**Amendment**" in (CG / "GLOSSARY.md").read_text(encoding="utf-8")


def test_status_names_each_decided_intent_that_no_plan_is_built_on_yet(env):
    """Gate rerun 19 (#227): one agent asked for a plan read status, saw `open-artifacts: 0`, and
    said that no decided brainstorm existed. A decided intent is closed, so status did not show
    it. Status now names what is ready to plan, and the plan playbook starts from that line."""
    env["base"]()  # a decided intent, with the human's yes on record
    env["put"]("intent", front("intent", "draft") + INTENT_BODY, "2026-11-21-draft.md")
    env["put"]("intent", front("intent", "decided") + INTENT_BODY, "2026-11-22-typed.md")  # no yes on record
    state = json.loads(env["cg"]("status", "--json")[1])
    assert state["ready-to-plan"] == [IDEA], state
    assert f"\nready-to-plan: {IDEA}\n" in env["cg"]("status")[1]
    code, out = env["cg"]("new", "plan", "Headcount", "--date", "2026-11-25", "--intent", IDEA)
    assert code == 0, out
    assert json.loads(env["cg"]("status", "--json")[1])["ready-to-plan"] == []
    assert "\nready-to-plan: none\n" in env["cg"]("status")[1]
    text = (CG / "playbooks" / "plan.md").read_text(encoding="utf-8")
    assert "`ready-to-plan`" in text[text.index("## 1. Start or resume"):text.index("## 2.")]


def test_status_counts_an_intent_named_in_a_dated_plan_amendment(env):
    """#268: only a dated amendment of a plan still kept takes another intent off ready-to-plan."""
    plan = env["put"]("plan", GOOD)  # built on IDEA
    second, third = ".cg-docs/brainstorms/2026-11-21-b.md", ".cg-docs/brainstorms/2026-11-22-c.md"
    for intent in (second, third):
        env["put"]("intent", front("intent", "draft") + INTENT_BODY, intent.split("/")[-1])
        assert env["cg"]("approve", intent, "--reply", "Yes.")[0] == 0

    def ready(text):
        plan.write_text(text, encoding="utf-8")
        code, out = env["cg"]("status", "--json")
        assert code == 0, out
        return set(json.loads(out)["ready-to-plan"])

    assert ready(GOOD.replace(f"intent: {IDEA}", f"intent: [{IDEA}, {second}]")) == {third}

    line = f"- 2026-11-26: add the check from `{second}`.\n"
    amendment = "\n## Amendments\n\n" + line
    assert ready(GOOD + amendment) == {third}
    assert ready(GOOD + "\n## Notes\n\n" + line) == {second, third}
    assert ready(GOOD + amendment.replace("2026-11-26: ", "")) == {second, third}
    assert ready(front("plan", "dropped") + PLAN_BODY + amendment) == {IDEA, second, third}

    text = (CG / "playbooks/plan.md").read_text(encoding="utf-8")
    bullet = next(line for line in text.splitlines() if line.startswith("- **A plan for this work is `approved`"))
    assert ("When the amendment is built on another decided intent, name that intent's path from the project root, "
            "as `status` prints it, in the dated line, so that `status` no longer lists it under `ready-to-plan`; "
            "name no other intent's path there.") in bullet


def test_review_of_2_7_a_check_ends_the_slice_whose_change_makes_it_pass():
    """Gate rerun 23: a plan put a test in a slice of its own and the code it tests in the next, so the first
    slice's checks could not pass and the work stopped for an amendment. Code cannot tell such a slice from one
    that pins a behavior, which passes before the change, so the playbook says it."""
    text = (CG / "playbooks" / "plan.md").read_text(encoding="utf-8")
    step = text[text.index("## 4. Cut the slices"):text.index("## 5.")]
    first = next(line for line in step.splitlines() if line.startswith("- **What every later slice needs comes first"))
    assert "the check that fails until the work is done" not in first
    assert "A check ends the slice whose change makes it pass" in step and "with the code it tests" in step
    assert len(text.splitlines()) <= 120
