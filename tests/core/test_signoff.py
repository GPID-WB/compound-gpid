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

from test_adversary_and_simplicity import REPORT as PLANTED, build
from test_artifacts import CG, HUB, PLAN, PLAN_BODY, env, front, load_cg  # noqa: F401  (env is a fixture)
from test_final_reply import D1, decide, replies, sign
from test_verification import where
from test_verifiers import dispatched, give, working
from test_work import CODE, REPORT, fill

PART = re.search(r"### Predictions\n.*?(?=### Boundaries)", PLAN_BODY, re.S).group(0)
NONE = "### Predictions\n\nnone: this work reports no number\n\n"


def status(env, path=PLAN):
    return re.search(r"^status: (\S+)", (env["project"] / path).read_text(encoding="utf-8"), re.M).group(1)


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
    env["put"]("plan", front("plan", "draft") + PLAN_BODY.replace(PART, NONE))
    assert env["cg"]("validate", "--strict", PLAN)[0] == 0 and env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    cg, old = load_cg(), PLAN_BODY.replace(PART, "")  # approved before the part was, by the record of that yes
    for path in env["plan-records"]():
        path.unlink()
    env["put"]("plan", front("plan", "approved") + old)
    (env["project"] / ".cg-docs" / "approvals" / "2026-11-25-headcount.before.1.json").write_text(json.dumps(
        {"artifact": PLAN, "hash": cg.text_hash(old), "reply": "Yes.", "name": "Test Human", "email": "human@example.org",
         "time": "2026-11-20T00:00:00Z", "text": cg.approved_text(old)}), encoding="utf-8")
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


def test_route_at_sign_off_refuses_the_coordinators_decision_on_an_ownership_flag_and_names_a_record_flag_left_open(env):
    """D2: a flag of ownership goes to the human, cited in the decisions list; the coordinator accepts or drops a flag of
    record with its reason, a P1 too, and code names one with no decision; the human's reply is no part of route here."""
    fill(working(env) / REPORT)
    decide(env, D1)
    assert give(env, REPORT, "sign-off", "ownership", "FLAG", "independent", "--finding",
                f"{CODE}:1: the cap of 50 was chosen alone (P2; fix: put it to the human)")[0] == 0
    assert give(env, REPORT, "sign-off", "record", "FLAG", "independent", "--finding",
                f"{CODE}:1: no record says why the weights are trimmed (P1; fix: a decision record)")[0] == 0
    sign(env)
    code, out = env["cg"]("route", REPORT, "--stage", "sign-off", "--json")
    listed = json.loads(out)
    assert code == 1 and [f["id"] for f in listed["findings"]] == ["O1", "K1"] and listed["waiting"] == ["K1"], out
    for said in ("O1 accept: the cap is the team's usual one", "O1 drop: asked before", "K1 fix", "K1 amend: S1",
                 "K1 accept"):
        code, out = env["cg"]("route", REPORT, "--stage", "sign-off", "--decide", said)
        assert code == 1 and "refused" in out and ("goes to the human" in out) == said.startswith("O1"), (said, out)
    out = env["cg"]("validate", "--strict", REPORT)[1]
    assert "K1 (P1, record) has no decision" in out and "O1, a finding of the ownership verdict" in out, out
    assert env["cg"]("route", REPORT, "--stage", "sign-off", "--reply", "K1 drop: none")[0] == 1
    assert env["cg"]("route", REPORT, "--stage", "sign-off", "--decide", "K1 accept: the plan's Boundaries say why")[0] == 0
    assert "K1 (P1, record) is not cited" in env["cg"]("validate", "--strict", REPORT)[1]
    decide(env, D1.replace("as the plan says", "as the plan says; O1 put to the human; K1 accepted"))
    assert "the final report" not in env["cg"]("validate", "--strict", REPORT)[1]
    assert env["cg"]("approve", REPORT, "--reply", "confirm all")[0] == 0


def test_a_reply_that_confirms_the_decisions_of_completed_work_completes_the_plan(env):
    """Assumption 1: code set a plan in-progress and never completed; a change to a decision confirms nothing."""
    fill(working(env) / REPORT, status="completed")
    for cid in ("C1", "C2"):
        assert env["cg"]("evidence", cid, "--report", REPORT)[0] == 0
    decide(env, D1)
    sign(env)
    assert env["cg"]("approve", REPORT, "--reply", "D1: take CPI")[0] == 0 and status(env) == "in-progress"
    code, out = env["cg"]("approve", REPORT, "--reply", "confirm all")
    assert code == 0 and status(env) == "completed" and PLAN in out, out
    assert env["cg"]("validate", "--strict", PLAN, REPORT)[0] == 0


def test_the_playbooks_name_no_stop_for_a_prediction_a_miss_or_a_flag_and_the_lenses_hold_their_shape():
    """D2, D5, D7, D8: section 7 of work.md ends its turn once, at the one question; plan.md asks for the predictions
    before the yes and suggests none; each playbook within 120 lines, and each lens within 60, in the shape of the others."""
    work, plan = ((CG / "playbooks" / name).read_text(encoding="utf-8") for name in ("work.md", "plan.md"))
    final = work[work.index("## 7. The final report"):]
    assert "A miss stops nothing" in final and final.count("end your turn") == 1 and "stop" not in final.replace(
        "A miss stops nothing", "")[:final.index("end your turn")]
    assert [w for w in ("`MISS`", "not explained", "`--stage sign-off`", "--table", "never accept or drop", "once more")
            if w not in final] == []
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
