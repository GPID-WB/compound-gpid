"""Tests for sign-off (#233, task 2.10, S7), one or more for each wrong result its intent names.

The human gives their predictions in the plan, before their yes, and `validate` refuses a plan that leaves the part
unfilled (D1, D4). A miss stops nothing: the final report sets each prediction beside its result (D5), and shows the
conformance record as a table that code writes (D6), and `validate --strict` names a prediction or a verifier it leaves
out. A flag of `record` has a decision, and the coordinator never decides one of `ownership` (D2). `approve` refuses the
reply to a final report while a verifier of sign-off has given no verdict (D3), and a reply that confirms the decisions
of completed work completes the plan (assumption 1). The planted project of the two lenses is in evals/planted/sign-off/.
"""
import json
import re
from pathlib import Path

from test_adversary_and_simplicity import REPORT as PLANTED, build
from test_artifacts import CG, HUB, PLAN, PLAN_BODY, env, front, load_cg  # noqa: F401  (env is a fixture)
from test_determinism import PROFILE
from test_final_reply import D1, decide, replies, sign
from test_review import review
from test_status_help import waits
from test_verification import where
from test_verifiers import dispatched, give, working
from test_work import BODY, CODE, REPORT, fill

PART = re.search(r"### Predictions\n.*?(?=### Boundaries)", PLAN_BODY, re.S).group(0)
NONE = "### Predictions\n\nnone: this work reports no number\n\n"


def status(env, path=PLAN):
    return re.search(r"^status: (\S+)", (env["project"] / path).read_text(encoding="utf-8"), re.M).group(1)


def before(env, body, state):
    """The plan as the human approved it before #233: no part ### Predictions, in the record of its first yes too."""
    cg, old = load_cg(), body.replace(PART, "")
    for path in env["plan-records"]():
        path.unlink()
    env["put"]("plan", front("plan", state) + old)
    (env["project"] / ".cg-docs" / "approvals" / "2026-11-25-headcount.before.1.json").write_text(json.dumps(
        {"artifact": PLAN, "hash": cg.text_hash(old), "reply": "Yes.", "name": "Test Human", "time": "2026-11-20T00:00:00Z",
         "text": cg.approved_text(old)}), encoding="utf-8")
    return old


def completed(env):
    """Completed work on the plan, with its checks verified, the coordinator's decision on F1, and its decisions list."""
    fill(working(env) / REPORT, status="completed")
    assert all(env["cg"]("evidence", cid, "--report", REPORT)[0] == 0 for cid in ("C1", "C2"))
    review(env, [("determinism", f"{CODE}:1: the share is typed in (P2; fix: compute it)")])


def test_a_plan_is_approved_only_with_the_humans_predictions_and_a_plan_approved_before_keeps_its_text(env):
    """D1, D4, assumption 3: a plan with no part, the template's request, an ID that is no E1 or an empty cell is
    refused; "none: this work reports no number" passes; a plan first approved without the part keeps its yes."""
    template = re.search(r"### Predictions\n.*?(?=### Boundaries)", (CG / "templates" / "plan.md").read_text(
        encoding="utf-8"), re.S).group(0)
    row = next(line for line in PART.splitlines() if line.startswith("| E1 "))
    cells = row.strip("|").split("|")
    for body, said in ((PLAN_BODY.replace(PART, ""), "### Predictions"), (PLAN_BODY.replace(PART, template), "template"),
                       (PLAN_BODY.replace(row, row.replace("| E1 ", "| P1 ")), "E1"),
                       (PLAN_BODY.replace(row, row.replace(cells[2], " ")), "E1")):
        env["put"]("plan", front("plan", "draft") + body)
        code, out = env["cg"]("validate", "--strict", PLAN)
        assert code == 1 and said in out, (said, out)
        code, out = env["cg"]("approve", PLAN, "--reply", "Yes.")
        assert code == 1 and said in out and not env["plan-records"](), (said, out)
    for none in (NONE, NONE.replace("number", "numbers")):  # R12 of the review
        env["put"]("plan", front("plan", "draft") + PLAN_BODY.replace(PART, none))
        assert env["cg"]("validate", "--strict", PLAN)[0] == 0, none
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    old = before(env, PLAN_BODY, "approved")
    assert env["cg"]("validate", "--strict", PLAN)[0] == 0
    env["put"]("plan", front("plan", "approved") + old + "\n## Amendments\n\n- 2026-11-26: C2 runs on an empty survey too\n")
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0 and status(env) == "approved"


def test_approve_refuses_the_reply_to_a_final_report_while_ownership_or_record_has_given_no_verdict(env):
    """D3: code named no missing verdict of sign-off when it recorded the reply; now it refuses the reply and names each
    verifier that gave none. INCONCLUSIVE with its note counts. Work that is not completed leaves the plan in-progress."""
    fill(working(env) / REPORT)
    decide(env, D1)
    for given, named in ((None, ["ownership", "record"]), ("ownership", ["record"])):
        assert given is None or give(env, REPORT, "sign-off", given)[0] == 0
        code, out = env["cg"]("approve", REPORT, "--reply", "confirm all")
        assert code == 1 and [v for v in ("ownership", "record") if f"{v} (P" in out] == named and not replies(env), out
    assert give(env, REPORT, "sign-off", "record", "INCONCLUSIVE", "independent", "--note", "no record to read")[0] == 0
    sign(env)
    code, out = env["cg"]("approve", REPORT, "--reply", "confirm all")
    assert code == 0 and replies(env)[-1]["confirms"] and status(env) == "in-progress", out


def test_validate_strict_names_a_prediction_and_each_verifier_that_the_final_report_leaves_out(env):
    """D5, D6: each prediction of the plan by its ID, and a row for each verifier of the record as code writes it, with
    the verdict it gave; a verdict given after the table was pasted is named, until it is pasted again."""
    fill(working(env) / REPORT)
    decide(env, D1)
    assert give(env, REPORT, "sign-off", "ownership")[0] == 0 and give(env, REPORT, "sign-off", "record")[0] == 0
    listed = json.loads(env["cg"]("conformance", REPORT, "--json")[1])
    code, out = env["cg"]("validate", "--strict", REPORT)
    assert code == 1 and "E1, a prediction of the plan" in out, out
    assert out.count("the table of verdicts") == len(listed["missing"]) + len(listed["verdicts"]), out
    sign(env)
    assert "the final report" not in env["cg"]("validate", "--strict", REPORT)[1]
    assert give(env, REPORT, "sign-off", "record", "FLAG", "independent", "--finding",
                f"{CODE}:1: the plan says weighted and the code does not weigh (P2; fix: say so in the record)")[0] == 0
    out = env["cg"]("validate", "--strict", REPORT)[1]
    assert "the verifier record at the sign-off stage" in out and "K1" in out and "ownership at" not in out, out
    table = env["cg"]("conformance", REPORT, "--table")[1]
    assert re.search(r"^\| sign-off \| P8 \| record \| FLAG \| independent \| 1 \|$", table, re.M), table
    (env["project"] / CODE).write_text("headcount <- function(dt) 2\n", encoding="utf-8")  # R5 of the review
    table = env["cg"]("conformance", REPORT, "--table")[1]
    assert "| record | FLAG | independent, on an earlier state | 1 |" in table, table


def test_validate_strict_holds_the_result_beside_a_prediction_to_the_output_its_line_names(env):
    """#274: a decimal beside E1, outside the human's words in quotes, is held to an output of the outputs map."""
    fill(working(env) / REPORT)
    decide(env, D1)
    sign(env)
    (env["project"] / "out.csv").write_text("share\n-0.145\n", encoding="utf-8")  # a sign, and half a unit of -0.15
    (env["project"] / ".cg-docs" / "verification.md").write_text(PROFILE.format(run="none"), encoding="utf-8")
    path = env["project"] / REPORT
    for result in ("0.21", "-0.15"):
        path.write_text(re.sub(r"^E1: .*", f'E1: "about 0.17"; {result}, in `out.csv`: hit.', path.read_text(
            encoding="utf-8"), flags=re.M), encoding="utf-8")
        code, out = env["cg"]("validate", "--strict", REPORT)
        gaps = [line for line in out.splitlines() if "out.csv" in line]
        assert (code == 1 and len(gaps) == 1 and "E1" in gaps[0] and "0.21" in gaps[0]) if result == "0.21" else not gaps, out
        assert result != "0.21" or "0.21" in env["cg"]("approve", REPORT, "--reply", "yes")[1] and not replies(env)


def test_route_at_sign_off_refuses_the_coordinators_decision_on_an_ownership_flag_and_names_a_record_flag_left_open(env):
    """D2, and R79 at sign-off too (R3 of the review): a flag of ownership, and one of record of P0 or P1, goes to the
    human, cited in the decisions list and in the final report (R7); the coordinator accepts or drops a flag of record of
    P2 or P3 with its reason, which decides no other finding (R13), and code names one left with no decision; the
    human's reply is no part of route at sign-off (D77, R9)."""
    fill(working(env) / REPORT)
    decide(env, D1)
    assert give(env, REPORT, "sign-off", "ownership", "FLAG", "independent", "--finding",
                f"{CODE}:1: the cap of 50 was chosen alone (P2; fix: put it to the human)")[0] == 0
    assert give(env, REPORT, "sign-off", "record", "FLAG", "independent", "--finding", f"{CODE}:1: no record says why "
                "the weights are trimmed (P1; fix: a decision record)", "--finding",
                f"{CODE}:1: the README says unweighted (P2; fix: say weighted)")[0] == 0
    sign(env)
    code, out = env["cg"]("route", REPORT, "--stage", "sign-off", "--json")
    listed = json.loads(out)
    assert code == 1 and [f["id"] for f in listed["findings"]] == ["O1", "K1", "K2"] and listed["waiting"] == ["K2"], out
    out = env["cg"]("route", REPORT, "--stage", "sign-off")[1]  # R14 of the review: the listing names its own stage
    assert out.startswith("sign-off: ") and "findings: 3" in out and "review" not in out and "contract" not in out, out
    for said, why in (("O1 accept: the cap is the team's usual one", "goes to the human"), ("O1 drop: asked", "goes to "
                      "the human"), ("K1 drop: the plan's Boundaries say why", "only the human accepts or drops"),
                      ("K2 fix", "no decision"), ("K2 amend: S1", "no decision"), ("K2 accept", "no reason"),
                      ("K2 accept: K1 drop", "inside its reason"), ("K2 accept: F2 fix", "inside its reason")):
        code, out = env["cg"]("route", REPORT, "--stage", "sign-off", "--decide", said)
        assert code == 1 and "refused" in out and why in out, (said, out)
    out = env["cg"]("validate", "--strict", REPORT)[1]
    assert [w for w in ("K2 (P2, record) has no decision", "O1, a finding of the ownership verdict", "K1 (P1, record) "
                        "goes to the human") if w not in out] == [] and "K1 (P1, record) has no decision" not in out, out
    code, out = env["cg"]("route", REPORT, "--stage", "sign-off", "--reply", "K2 drop")
    assert code == 1 and "the human answers in the one reply to the final report" in out, out
    assert env["cg"]("route", REPORT, "--stage", "sign-off", "--decide", "K2 accept: the plan's Boundaries say why")[0] == 0
    assert "K2 (P2, record) is not cited" in env["cg"]("validate", "--strict", REPORT)[1]
    decide(env, D1.replace("as the plan says", "as the plan says; O1 and K1 put to the human; K2 accepted"))
    out = env["cg"]("validate", "--strict", REPORT)[1]
    assert "O1, a flag of ownership, is not cited in '## Final report'" in out and "K1 (P1, record) is not cited in" in out
    path = env["project"] / REPORT
    path.write_text(path.read_text(encoding="utf-8").replace("E1: about", "O1 and K1 are yours, under D1. E1: about"), encoding="utf-8")
    assert "Final report" not in env["cg"]("validate", "--strict", REPORT)[1]
    assert env["cg"]("approve", REPORT, "--reply", "confirm all")[0] == 0


def test_a_reply_that_confirms_the_decisions_of_completed_work_completes_the_plan(env):
    """Assumption 1: code set a plan in-progress and never completed; a change to a decision confirms nothing; a later
    fix that the human decides reopens the work and the plan, whose checks then run (R2 of the review)."""
    completed(env)
    assert env["cg"]("route", REPORT, "--decide", "F1 accept: it is the plan's own value")[0] == 0
    decide(env, D1.replace("as the plan says", "as the plan says; F1 accepted"))
    sign(env)
    assert env["cg"]("approve", REPORT, "--reply", "D1: take CPI")[0] == 0 and status(env) == "in-progress"
    code, out = env["cg"]("approve", REPORT, "--reply", "confirm all")
    assert code == 0 and status(env) == "completed" and PLAN in out, out
    assert env["cg"]("validate", "--strict", PLAN, REPORT)[0] == 0
    code, out = env["cg"]("route", REPORT, "--reply", "F1 fix")
    assert code == 0 and status(env) == status(env, REPORT) == "in-progress", out
    assert env["cg"]("evidence", "C1", "--report", REPORT)[0] == 0


def test_a_confirmed_amend_leaves_the_plan_in_progress_so_that_its_amendment_can_be_approved(env):
    """R2 of the review, which narrows assumption 1: while a finding is decided amend, or a row says proposed amendment,
    the reply that confirms completed work leaves the plan in-progress, and the human approves the amended plan. Once
    the plan's yes is newer than the reply that confirmed the row, the row waits no more; a new one, with no finding
    decided amend, keeps the plan in-progress (S1, S2 of round 2)."""
    completed(env)
    assert env["cg"]("route", REPORT, "--decide", "F1 amend: C1 computes the share")[0] == 0
    amend = "| D2 | ★★ F1: C1 computes the share, a proposed amendment | amend or fix; amend | drop it |"
    decide(env, D1, amend)
    path = env["project"] / REPORT
    path.write_text(path.read_text(encoding="utf-8").rstrip("\n") + "\n\n★★ F1, a proposed amendment: D2.\n", encoding="utf-8")
    sign(env)
    code, out = env["cg"]("approve", REPORT, "--reply", "Yes.")
    assert code == 0 and replies(env)[-1]["confirms"] and status(env) == "in-progress", out
    assert f"{PLAN} (a proposed amendment of {REPORT} waits for the human's yes through /cg plan)" in waits(env)
    plan, held = env["project"] / PLAN, (env["project"] / PLAN).read_text(encoding="utf-8")  # set completed: no line (N4)
    assert plan.write_text(held.replace("in-progress", "completed", 1), encoding="utf-8") and PLAN not in str(waits(env))
    plan.write_text(held + "\n## Amendments\n\n- 2026-11-28: C1 computes the share\n", encoding="utf-8")
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0 and PLAN not in str(waits(env))  # #237, R1
    for record in (env["project"] / ".cg-docs/approvals").glob(f"{Path(PLAN).stem}.*.json"):  # no clock decides (D716)
        record.write_text(re.sub(r'"time": "\d{4}', '"time": "2099', record.read_text(encoding="utf-8")), encoding="utf-8")
    assert env["cg"]("route", REPORT, "--decide", "F1 fix")[0] == 0 and status(env, REPORT) == "in-progress"
    assert all(env["cg"]("evidence", cid, "--report", REPORT)[0] == 0 for cid in ("C1", "C2"))
    path.write_text(path.read_text(encoding="utf-8").replace("status: in-progress", "status: completed", 1), encoding="utf-8")
    for row, state in (("| D3 | C2 on an empty survey too, a proposed amendment | now or later; later | drop it |",
                        "in-progress"), ("| D3 | the README | as it is | none |", "completed")):
        decide(env, D1, amend, row)
        sign(env)
        code, out = env["cg"]("approve", REPORT, "--reply", "confirm all")
        assert code == 0 and status(env) == state, (row, out)


def test_the_rules_of_the_final_report_for_predictions_leave_work_on_a_plan_approved_before_them_as_it_was(env):
    """D69, R6 of the review: on a plan first approved with no part ### Predictions, a final report with no prediction,
    no table of verdicts and a flag of record with no decision passes validate --strict, as before #233."""
    fill(working(env) / REPORT)
    before(env, BODY, "in-progress")
    decide(env, D1)
    assert give(env, REPORT, "sign-off", "record", "FLAG", "independent", "--finding",
                f"{CODE}:1: the README says unweighted (P2; fix: say weighted)")[0] == 0
    code, out = env["cg"]("validate", "--strict", REPORT)
    assert code == 0, out


def test_the_playbooks_name_no_stop_for_a_prediction_a_miss_or_a_flag_and_the_lenses_hold_their_shape():
    """D2, D5, D7, D8: section 7 of work.md ends its turn once, at the one question, and neither stops, asks nor waits
    before it (R10 of the review: a stop in other words, such as "pause", passes); plan.md asks for the predictions
    before the yes and suggests none; each playbook within 120 lines, and each lens within 60, in the shape of the others."""
    work, plan = ((CG / "playbooks" / name).read_text(encoding="utf-8") for name in ("work.md", "plan.md"))
    final = work[work.index("## 7. The final report"):]
    assert "A miss stops nothing" in final and final.count("end your turn") == 1 and "stop" not in final.replace(
        "A miss stops nothing", "")[:final.index("end your turn")]
    assert [w for w in ("`MISS`", "not explained", "`--stage sign-off`", "--table", "never accept or drop", "once more")
            if w not in final] == [] and not re.search(r"\b(?:ask|wait)\b", final[:final.index("Ask one")], re.I)
    bullet = next(line for line in plan.splitlines() if line.startswith("- **Predictions.**"))
    assert [w for w in ("no expectation", "none: this work reports no number", "never", "before")
            if w not in bullet] == [] and "predictions" in plan[plan.index("## 7. Approve"):]
    assert max(len(text.splitlines()) for text in (work, plan)) <= 120
    for name, principle, words in (("ownership", "P2", ("hedged", "could still be wrong", "MISS", "decisions list")),
                                   ("record", "P8", ("contradicts", "reason", "--stage sign-off", "once more"))):
        text = (CG / "lenses" / f"{name}.md").read_text(encoding="utf-8")
        head, body = text.split("\n---\n", 1)
        assert len(text.splitlines()) <= 60 and f"principle: {principle}" in head and "derived-from:" in head, name
        assert [w for w in ("## The flags", "## Prove and propose", "## Leave alone", *words) if w not in body] == [], name
    glossary = (CG / "GLOSSARY.md").read_text(encoding="utf-8")
    assert "**Prediction**" in glossary and "**Miss**" in glossary and list((HUB / "docs" / "adr").glob("0017-*.md"))


def test_the_planted_project_of_the_two_lenses_holds_the_part_of_each_case_that_code_can_find(env):
    """D8: each lens is read at sign-off; each case shows at its line; code refuses the hedged reply the decision record
    holds; and code finds nothing of the rest, a miss shown as a hit among them: they are for judgement alone."""
    project, cases = build(env, "sign-off")
    for verifier in cases["verifier"]:
        found = next(v for v in dispatched(env, PLANTED, "sign-off") if v["verifier"] == verifier)
        assert found["reads"][-1].endswith(f"cg/lenses/{verifier}.md"), found
    assert sorted({case["lens"] for case in cases["sign-off"]}) == cases["verifier"]
    assert all(where(project, case)[1] for case in cases["sign-off"]), cases
    hedged = [case for case in cases["sign-off"] if case["code"] == "approve"]
    plan = ".cg-docs/plans/2026-11-27-poverty-brief.md"
    for case in hedged:
        code, out = env["cg"]("approve", plan, "--reply", case["text"])
        assert code == 1 and "agrees without deciding" in out, out
    assert len(hedged) == 1 and all(case["code"] is None for case in cases["sign-off"] if case not in hedged)
    out = env["cg"]("validate", "--strict", PLANTED)[1]
    assert "E1" not in out and "table of verdicts" in out, out
