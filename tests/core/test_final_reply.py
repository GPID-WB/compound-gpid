"""Tests for the one reply to the final report (#267, S31): `cg.py approve` reads it part by part (R74, R75, R100),
`validate --strict` holds the work report to it and to the records of route and tier (R76, R106), status shows that it
waits (R77), and grilling.md lists the replies (R93). The decisions list is the `## Decisions` table of the work report."""
import json
import re

import pytest

import test_work
from test_artifacts import ALL_NO, CG, PLAN, env, load_cg
from test_determinism import PROFILE
from test_plan import SLICE as ROW
from test_review import review
from test_verifiers import give, held, working
from test_work import BODY, CODE, PY, REPORT, STOPS, fill, git, yes

D1 = "| D1 | the deflator | CPI or PPP; PPP, as the plan says | git revert abc1234 |"


def sign(env, report=REPORT):
    """What sign-off holds since #233: a verdict of ownership and of record, PASS when none is given, and the final
    report with the prediction of the plan beside its result and, last, the table of verdicts that code writes."""
    for verifier in ("ownership", "record"):
        if not any((v["stage"], v["verifier"]) == ("sign-off", verifier) for v in held(env, report)):
            assert give(env, report, "sign-off", verifier)[0] == 0
    path, table = env["project"] / report, env["cg"]("conformance", report, "--table")[1]
    path.write_text(path.read_text(encoding="utf-8").rstrip("\n") + f"\n\nE1: about one in six, and 0.15: hit.\n\n{table}",
                    encoding="utf-8")


def decide(env, *rows, report=REPORT):
    """Write rows D1, A1 and so on in the `## Decisions` table of a work report, in place of the rows it holds."""
    path = env["project"] / report
    text = re.sub(r"(?<=^\|---\|---\|---\|---\|\n)(\|.*\n)+", "".join(row + "\n" for row in rows), path.read_text(encoding="utf-8"),
                  flags=re.M)  # the table of four columns alone, and not the table of verdicts (#233)
    path.write_text(text, encoding="utf-8")


def stop(env, *reads):
    """A tier record that stops for an action that cannot be undone; its file name, which its A row names."""
    assert env["cg"]("tier", *yes("irreversible"), "--slice", "S1", *(reads or ("--reads", "none")), "--report",
                     REPORT)[0] == 0
    return sorted((env["project"] / ".cg-docs" / "evidence" / "2026-11-26-headcount").glob("*-tier.json"))[-1].name


def act(n, record):
    return f"| A{n} | tag v2.0, {record} | waits for a yes | cannot be undone |"


def replies(env):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((env["project"] / ".cg-docs" / "approvals").glob("*.final.*.json"))]


def waits(env):
    return [w for w in json.loads(env["cg"]("status", "--json")[1])["waiting-on-human"] if "final report" in w]


def test_approve_records_each_reply_grilling_lists_the_final_replies_and_status_waits_on_confirmation(env):
    """R74, R77, R93 (C98, C101, C117): each reply grilling.md lists is recorded word for word, with the name, the time
    and the digest of the decisions list, which cites the decision that route recorded on a finding."""
    fill(working(env) / REPORT, risk="Tag v2.0 and publish it.")
    a1, a2 = stop(env), stop(env)
    review(env, [("determinism", f"{CODE}:1: the share is typed in (P2; fix: compute it)")])
    assert env["cg"]("route", REPORT, "--reply", "F1 accept: it is the plan's own value")[0] == 0
    decide(env, D1, act(1, a1), act(2, a2), "| D3 | the cap | 50 or none; 50 | git revert def5678 |")
    code, out = env["cg"]("approve", REPORT, "--reply", "confirm all")
    assert code == 1 and "F1" in out and not replies(env), out  # the list leaves out route's decision on F1
    decide(env, D1.replace("as the plan says", "as the plan says; F1 accepted"), act(1, a1), act(2, a2),
            "| D3 | the cap | 50 or none; 50 | git revert def5678 |")
    sign(env)
    assert len(waits(env)) == 1
    text = (CG / "grilling.md").read_text(encoding="utf-8")
    told = text[text.index("## Replies to a final report"):]
    assert "records a reply only when it is a plain yes" not in text and "refuses every other reply" not in text
    listed = re.findall(r"^\| `([^`]+)`", told, re.M)
    assert listed == ["yes", "confirm all", "A1 yes; A2 no", "D3: take the second option"], listed
    for said in reversed(listed):  # the changes first, so that each reply still has something to decide
        code, out = env["cg"]("approve", REPORT, "--reply", said)
        assert code == 0 and "recorded" in out, (said, out)
        assert bool(waits(env)) == (said in listed[2:]), said  # until the decisions are confirmed
    cg = load_cg()
    listed_now = cg.section((env["project"] / REPORT).read_text(encoding="utf-8"), "## Decisions")
    assert [r["reply"] for r in replies(env)] == list(reversed(listed))
    assert all(r["name"] == "Test Human" and r["time"] and r["hash"] == cg.text_hash(listed_now) and "F1" in r["text"]
               for r in replies(env))
    assert [r["confirms"] for r in replies(env)] == [False, False, True, True]


def test_approve_refuses_any_other_reply_to_a_final_report_and_records_nothing(env):
    """R75 (C99): a reply that is vague, that says more than its items and its decision, or that asks, is refused whole."""
    fill(working(env) / REPORT, risk="Tag v2.0.")
    decide(env, D1, act(1, stop(env)))
    for said in ("Sounds good.", "Yes, but change D2.", "Why D1?", "", "A1 yes, but tomorrow", "A1 yes; A1 no", "A9 yes",
                 "D1", "D9: none"):
        code, out = env["cg"]("approve", REPORT, "--reply", said)
        assert code == 1 and "refused" in out, (said, out)
    assert not replies(env)


@pytest.mark.parametrize("explicit", [False, True])
def test_a_reply_to_a_stop_when_the_final_report_has_text(env, explicit):
    project = working(env)
    report = project / REPORT
    fill(report, risk="Tag v2.0 and publish it.")
    earlier = stop(env)
    newest = stop(env)
    decide(env, D1)
    before = report.read_text(encoding="utf-8")
    assert load_cg().section(before, "## Final report").strip()
    args = ["--stop"] if explicit else []
    code, out = env["cg"]("approve", REPORT, *args, "--reply", "Yes.")
    if explicit:
        assert code == 0 and "yes to irreversible" in out
        record = json.loads((project / out.split("record: ")[1].splitlines()[0]).read_text(encoding="utf-8"))
        assert record["tier"].endswith("/" + newest) and record["reply"] == "Yes." and "confirms" not in record
        code, out = env["cg"]("approve", REPORT, "--stop", "--reply", "Yes.")
        assert code == 1 and earlier in out and newest in out
    else:
        assert code == 1 and f"approve {REPORT} --stop --reply" in out and "leave '## Final report' as it is" in out
        out = env["cg"]("evidence", "C1", "--report", REPORT)[1]
        assert STOPS in out and f"approve {REPORT} --stop --reply" in out
    assert not replies(env) and report.read_text(encoding="utf-8") == before


def test_explicit_stop_approval_only_applies_to_a_work_report(env):
    working(env)
    for subject in ([PLAN], ["--reads", "example.csv", "--agent", "claude"]):
        code, out = env["cg"]("approve", *subject, "--stop", "--reply", "Yes.")
        assert code == 2 and "--stop goes with a work report" in out
    code, out = env["cg"]("approve", REPORT, "--stop", "--reply", "Yes.")
    assert code == 0 and "nothing stops this work" in out


def test_stop_reply_names_an_unanswered_earlier_action_when_the_latest_tier_has_no_stop(env):
    project = working(env)
    fill(project / REPORT, risk="Tag v2.0 and publish it.")
    earlier = stop(env)
    assert env["cg"]("approve", REPORT, "--stop", "--reply", "No.")[0] == 1
    assert env["cg"]("tier", *ALL_NO, "--slice", "S1", "--reads", "none", "--report", REPORT)[0] == 0
    before = set((project / ".cg-docs" / "approvals").iterdir())
    code, out = env["cg"]("approve", REPORT, "--stop", "--reply", "Yes.")
    assert code == 1 and earlier in out and "run tier again" in out and "ask again" in out
    assert "already said no, leave the action out" in out
    assert set((project / ".cg-docs" / "approvals").iterdir()) == before


def test_stop_reply_refuses_a_no_after_a_yes_and_keeps_the_old_record(env):
    project = working(env)
    fill(project / REPORT, risk="Tag v2.0 and publish it.")
    stop(env)
    args = ("approve", REPORT, "--stop", "--reply")
    code, out = env["cg"](*args, "Yes.")
    assert code == 0
    saved = project / out.split("record: ")[1].splitlines()[0]
    before = saved.read_bytes()
    code, out = env["cg"](*args, "No, do not do it.")
    assert code == 1 and "now says no" in out and "do not take the action" in out.lower()
    assert "write the human's no in the work report" in out.lower() and REPORT in out
    assert saved.read_bytes() == before and "record:" not in out


def test_a_refused_final_reply_explains_stop_approval_when_only_an_earlier_stop_waits(env):
    fill(working(env) / REPORT, risk="Tag v2.0 and publish it.")
    stop(env)
    assert env["cg"]("tier", *ALL_NO, "--slice", "S1", "--reads", "none", "--report", REPORT)[0] == 0
    decide(env, D1)
    code, out = env["cg"]("approve", REPORT, "--reply", "Yes.")
    assert code == 1 and f"approve {REPORT} --stop --reply" in out and "earlier stop" in out


def test_the_tier_decision_record_shows_the_explicit_stop_reply_command():
    note = (CG.parents[2] / "docs" / "adr" / "0006-evidence.md").read_text(encoding="utf-8")
    assert 'approve <work report> --stop --reply' in note


def test_only_a_plain_yes_releases_an_action_that_cannot_be_undone_and_no_reply_clears_a_data_stop(env):
    """R100 (C125): "confirm all", a change or a no leaves the stop open, an action no part names waits, and a plain yes,
    alone or after the action's name, lets it go ahead; a data file is opened only by approve --reads."""
    fill(working(env) / REPORT, risk="Tag v2.0, then publish it.")
    a1, a2 = stop(env), stop(env)
    decide(env, D1, act(1, a1), act(2, a2))
    sign(env)
    for said in ("confirm all", "D1: take CPI", "A2 no", "A1 yes"):
        assert env["cg"]("approve", REPORT, "--reply", said)[0] == 0, said
        code, out = env["cg"]("evidence", "C1", "--report", REPORT)
        assert code == 1 and STOPS in out, (said, out)
    assert env["cg"]("approve", REPORT, "--reply", "A2 yes")[0] == 0
    assert env["cg"]("evidence", "C1", "--report", REPORT)[0] == 0
    decide(env, D1, act(3, stop(env)))
    assert env["cg"]("approve", REPORT, "--reply", "Yes.")[0] == 0
    assert env["cg"]("evidence", "C1", "--report", REPORT)[0] == 0
    decide(env, D1, act(4, stop(env, "--reads", "secret/x.csv", "--agent", "claude")))
    code, out = env["cg"]("approve", REPORT, "--reply", "A4 yes")
    assert code == 1 and "approve --reads" in out, out
    assert env["cg"]("approve", REPORT, "--reply", "Yes.")[0] == 0
    code, out = env["cg"]("evidence", "C1", "--report", REPORT)
    assert code == 1 and "data: secret/x.csv" in out, out


def test_close_closes_the_plan_on_the_reply_on_record_once_the_check_of_the_action_passes_and_never_before(env):
    """D707. The check that a file is gone passes only after the yes to the final report, so the work is completed after
    it. `close` records no reply: a plan whose work is unproven, unconfirmed, changed or dropped stays as it is."""
    fill(working(env) / REPORT, risk="Delete data/old.csv, which no commit holds.")
    decide(env, D1, act(1, stop(env)))
    sign(env)
    path = {REPORT: env["project"] / REPORT, PLAN: env["project"] / PLAN}
    status = lambda name: re.search(r"^status: (.+)$", path[name].read_text(encoding="utf-8"), re.M)[1]

    def swap(name, old, new):
        path[name].write_text(path[name].read_text(encoding="utf-8").replace(old, new), encoding="utf-8")

    def stays(why, held="in-progress"):
        code, out = env["cg"]("close", REPORT)
        assert code == 1 and why in out and status(PLAN) == held, (why, out)
    stays("no reply confirms")
    assert env["cg"]("approve", REPORT, "--reply", "Yes.")[0] == 0
    stays("the work report is not completed")
    swap(REPORT, "status: in-progress", "status: completed")
    stays("check C1 of the plan has no verified evidence")
    for cid in ("C1", "C2"):
        assert env["cg"]("evidence", cid, "--report", REPORT)[0] == 0
    swap(PLAN, "status: in-progress", "status: dropped")
    stays("the human ended this work", "dropped")
    assert "the human ended this work" in env["cg"]("approve", REPORT, "--reply", "Yes.")[1]
    swap(PLAN, "status: dropped", "status: in-progress")
    text = path[PLAN].read_text(encoding="utf-8")
    path[PLAN].write_text(text + "\n## Amendments\n\n- 2026-11-27: one more slice.\n", encoding="utf-8")
    stays("is not approved as it now reads")
    for command in (["approve", REPORT, "--reply", "Yes."], ["route", REPORT, "--reply", "F1 fix"], ["tier", *yes("irreversible"),
                    "--slice", "S1", "--reads", "none", "--report", REPORT]):  # nothing goes on while an amendment waits
        code, out = env["cg"](*command)
        assert code == 1 and "is not approved as it now reads" in out, (command, out)
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0
    stays("no reply confirms the decisions list as it now reads, on the plan as it now reads")  # the yes was to the old plan
    # The work goes on first: status asks for no reply, and a fresh yes closes nothing while the checks ran on the old plan.
    assert not waits(env) and "C1 verified, before the plan changed: run it again" in env["cg"]("evidence", "--report", REPORT)[1]
    code, out = env["cg"]("approve", REPORT, "--reply", "confirm all")
    assert code == 0 and "check C1 of the plan has no verified evidence on its text of now" in out and status(PLAN) == "in-progress", out
    second = act(2, stop(env))  # an action the reply on record never named
    stays("A2 waits for the human's reply")
    decide(env, D1, act(1, "x"), second)
    stays("no reply confirms the decisions list as it now reads")
    assert len(replies(env)) == 2 and not env["cg"]("evidence", "C1", "--report", REPORT)[0] == 0  # A2 waits


def test_close_closes_the_plan_of_completed_work(env):
    fill(working(env) / REPORT, risk="Delete data/old.csv, which no commit holds.")
    decide(env, D1, act(1, stop(env)))
    sign(env)
    assert env["cg"]("approve", REPORT, "--reply", "Yes.")[0] == 0
    for cid in ("C1", "C2"):
        assert env["cg"]("evidence", cid, "--report", REPORT)[0] == 0
    path = env["project"] / REPORT
    path.write_text(path.read_text(encoding="utf-8").replace("status: in-progress", "status: completed"), encoding="utf-8")
    for said, code in (("D1: take CPI", 1), ("confirm all", 0)):  # a change asked for later takes the yes back
        assert env["cg"]("approve", REPORT, "--reply", said)[0] == 0
        assert env["cg"]("close", REPORT)[0] == code, said
    assert "is completed already" in env["cg"]("close", REPORT)[1]


def test_the_result_the_plan_names_stays_and_no_reply_counts_while_it_is_gone(env, monkeypatch):
    """#298, D723: guard had an agent delete `effect.csv`, the result of a study, which the data register of the plan
    named and no slice listed. The final report said that it was there; the human would have found nothing."""
    monkeypatch.setitem(test_work.FILES, "inst/extdata/survey.csv", "id\n")
    row = "| synthetic | 1 | the team | any |\n"
    monkeypatch.setattr(test_work, "BODY", BODY.replace(row, f"{row}| effect.csv | Public | proposed: made only from "
                                                             "inst/extdata/survey.csv | 1 | the team | any |\n").replace(
        ROW, f"{ROW}\n{ROW.replace('S1', 'S2')}"))
    run = f"{PY} -c \"[open(name, 'w').write('1') for name in ('effect.csv', 'out.csv', 'log.txt')]\""
    profile = env["put"]("plan", "").parents[1] / "verification.md"  # its map of outputs names out.csv alone
    profile.write_text(PROFILE.format(run="not found"), encoding="utf-8")
    project, made = working(env), ("evidence", "--run", run, "--report", REPORT)
    profile.write_text(PROFILE.format(run=run), encoding="utf-8")  # as ordinary work does: the command came after the tier
    (project / "inst/extdata/survey.csv").write_text("changed", encoding="utf-8")  # an input, which the register names
    assert env["cg"](*made)[0] == 0
    out = env["cg"]("guard", "--report", REPORT)[1]
    assert all(f"FAIL {said}" in out for said in ("result: effect.csv", "result: out.csv", "written: log.txt",
                                                  "outside: inst/extdata/survey.csv")) and out.count("delete it") == 1, out
    assert "log.txt was written by a run of ad hoc, and slice S1 does not list it: if the work delivers it, leave it" in out
    git(project, "add", "-A")
    git(project, "commit", "-qm", "S1")  # what is there when the next slice begins can be written over by mistake
    assert env["cg"]("tier", *ALL_NO, "--slice", "S2", *test_work.SLICE[2:])[0] == 0
    assert env["cg"]("evidence", "--run", run.replace("'1'", "'0'"), "--report", REPORT)[0] == 0
    out = env["cg"]("guard", "--report", REPORT)[1]
    assert out.count("if the work calls for this change, leave it in place") == 3 and "delete it" not in out, out
    fill(project / REPORT)
    decide(env, D1)
    sign(env)
    for name in ("effect.csv", "out.csv"):
        assert env["cg"](*made)[0] == 0
        (project / name).unlink()
        code, out = env["cg"]("approve", REPORT, "--reply", "Yes.")
        assert code == 1 and f"{name}, a result that a recorded run of this work left in the project, is gone" in out, out
    assert env["cg"](*made)[0] == 0 and env["cg"]("approve", REPORT, "--reply", "Yes.")[0] == 0
    (project / "out.csv").unlink()  # after the yes, a copy of the project without its outputs stays valid
    assert "is gone" not in env["cg"]("validate", REPORT)[1]


def test_after_an_amendment_status_asks_for_a_new_reply_once_the_checks_ran_again(env):
    fill(working(env) / REPORT)
    decide(env, D1)
    sign(env)
    both = lambda: [env["cg"]("evidence", cid, "--report", REPORT)[0] for cid in ("C1", "C2")] == [0, 0]
    assert both() and env["cg"]("approve", REPORT, "--reply", "Yes.")[0] == 0
    record, plan = next((env["project"] / ".cg-docs/approvals").glob("*.final.1.json")), env["project"] / PLAN
    record.write_text(json.dumps({k: v for k, v in json.loads(record.read_text(encoding="utf-8")).items() if k != "plan-hash"}),
                      encoding="utf-8")  # as a version before D707 wrote it
    plan.write_text(plan.read_text(encoding="utf-8") + "\n## Amendments\n\n- 2026-11-27: one more case.\n", encoding="utf-8")
    assert env["cg"]("approve", PLAN, "--reply", "Yes.")[0] == 0 and not waits(env)
    assert both() and waits(env) and "no reply confirms" in env["cg"]("close", REPORT)[1]
    report = env["project"] / REPORT
    report.write_text(report.read_text(encoding="utf-8").replace("status: in-progress", "status: completed"), encoding="utf-8")
    assert env["cg"]("approve", REPORT, "--reply", "confirm all")[0] == 0 and env["cg"]("close", REPORT)[0] == 0


def test_a_work_report_of_a_plan_completed_needs_confirmation_of_its_decisions_as_they_read(env):
    """R76 (C100): no plain yes or "confirm all", numbered changes only, or a list changed after the reply fail
    validate --strict; a report written before S31, and a quick work report, keep today's rule."""
    fill(working(env) / REPORT, status="completed")
    for cid in ("C1", "C2"):
        assert env["cg"]("evidence", cid, "--report", REPORT)[0] == 0
    assert env["cg"]("validate", "--strict", REPORT)[0] == 0  # no row D1: written before S31
    decide(env, D1)
    sign(env)
    for said in (None, "D1: take CPI"):
        assert said is None or env["cg"]("approve", REPORT, "--reply", said)[0] == 0
        code, out = env["cg"]("validate", "--strict", REPORT)
        assert code == 1 and "confirm all" in out, out
    assert env["cg"]("approve", REPORT, "--reply", "confirm all")[0] == 0
    assert env["cg"]("validate", "--strict", REPORT)[0] == 0
    decide(env, D1.replace("PPP, as", "CPI, as"))
    assert env["cg"]("validate", "--strict", REPORT)[0] == 1
    quick = ".cg-docs/work-reports/2026-11-27-quick.md"
    assert env["cg"]("new", "work-report", "Quick", "--date", "2026-11-27")[0] == 0
    fill(env["project"] / quick, status="completed")
    decide(env, D1, report=quick)
    env["proved"](quick)
    assert env["cg"]("validate", "--strict", quick)[0] == 0


def test_validate_strict_holds_the_final_lists_match_the_records_of_route_tier_and_ownership(env):
    """R106 (C132): the final report cites each P0 or P1 finding still unfixed and each finding of the ownership verdict,
    and numbers each open stop of a tier record as the records do."""
    fill(working(env) / REPORT, risk="Tag v2.0.")
    a1 = stop(env)
    review(env, [("contract", f"{CODE}:1: the line is 36 where the contract says 30 (P1; fix: 30)")])
    assert give(env, REPORT, "sign-off", "ownership", "FLAG", "independent", "--finding",
                f"{CODE}:1: the cap of 50 was chosen alone (P2; fix: ask)")[0] == 0
    for rows, named in (([D1], ("F1", "O1", "A1", a1)), ([D1, act(2, a1)], ("A2",))):
        decide(env, *rows)
        code, out = env["cg"]("validate", "--strict", REPORT)
        assert code == 1 and all(word in out for word in named), out
    decide(env, D1.replace("as the plan says", "as the plan says; F1 left for the human; O1 put to the human"),
           act(1, a1))
    sign(env)
    path = env["project"] / REPORT  # the final report cites O1 too (R7 of #233's review)
    path.write_text(path.read_text(encoding="utf-8").replace("E1: about", "O1 is yours, under D1. E1: about"), encoding="utf-8")
    assert "the final report" not in env["cg"]("validate", "--strict", REPORT)[1]


def test_273_cg_writes_utf_8_to_a_pipe_whose_own_encoding_has_no_star(env):
    """#273: on Windows a pipe takes the code page, which has no ★, and route and validate stopped at ★★. A pipe that
    takes ASCII stands for it on every system."""
    fill(working(env) / REPORT)
    review(env, [("contract", f"{CODE}:1: a wrong line (P1; fix: 3.0)")])
    assert env["cg"]("route", REPORT, "--decide", "F1 amend: a check in S1")[0] == 0
    code, out = env["cg"]("route", REPORT, PYTHONIOENCODING="ascii")
    assert code == 0 and "★★" in out, out


def test_271_each_amend_and_dispute_has_a_marked_row_and_the_humans_fix_on_one_confirms_nothing(env):
    """#271 (D4, D5): the rows and the final report mark each amend and dispute ★★, first; F1 fix confirms nothing."""
    fill(working(env) / REPORT)
    review(env, [("contract", f"{CODE}:1: a wrong line (P1; fix: 3.0)"), ("determinism", f"{CODE}:1: typed (P2; fix: x)"),
                 ("claims", "no record named (P3; fix: name it)")])
    assert env["cg"]("route", REPORT, "--decide", "F1 amend: a check in S1; F2 dispute: see F1; F3 drop: logged")[0] == 0
    path = env["project"] / REPORT
    for row, told, left in (("| D1 | F1 amend; F2 dispute; F3 drop | a check | none |", "filled", ["F1", "F2", "F1", "F2"]),
                            ("| D1 | ★★ F1 amend; F2 dispute; F3 drop | a check | none |", "F1\nF3\n★★ F2", ["F1"] * 2 + ["F2"]),
                            ("| ★★ D1 | F1 amend; F2 dispute; F3 drop | proposed amendment: S1 | none |", "★★ F1\n★★ F2\nF3", []),
                            ("| ★★ D1 | F1 amend; F2 dispute; F3 drop | proposed amendment: S1 | none |",
                             "★★ F2 dispute: it contradicts F3, see F3.\n★★ F1 amend: add C4 to S1.\nF3", []),
                            ("| ★★ D1 | F1 amend; F2 dispute; F3 drop | proposed amendment: S1 | none |",
                             "| F1 | ★★ amend |\n| F2 | ★★ dispute |\n| F3 | drop |", [])):
        decide(env, row)
        path.write_text(re.sub(r"(?<=## Final report\n\n)(.|\n)*", told, path.read_text(encoding="utf-8")), encoding="utf-8")
        assert re.findall(r"(F\d) is decided", env["cg"]("validate", "--strict", REPORT)[1]) == left, (row, told)
    sign(env)
    assert "no reason" in env["cg"]("approve", REPORT, "--reply", "F2 accept")[1] and not replies(env)
    assert env["cg"]("approve", REPORT, "--reply", "F1, F2 fix")[0] == 0 and not replies(env)[-1]["confirms"]
    assert sorted(replies(env)[-1]["changes"]) == ["F1", "F2"]
    assert env["cg"]("approve", REPORT, "--reply", "confirm all")[0] == 0 and replies(env)[-1]["confirms"]


def test_260_at_a_stop_code_says_to_show_the_risk_text_as_the_file_reads_with_the_path_of_the_work_report(env):
    """#260 (d), gate reruns 27 and 28: asked for a yes, Codex named neither the work report nor its Risk text."""
    fill(working(env) / REPORT, risk="")
    code, out = env["cg"]("tier", *yes("irreversible"), "--slice", "S1", "--reads", "none", "--report", REPORT)
    assert code == 0 and f"\nask: when you ask the human for this yes, show what '## Risk' in {REPORT} says" in out, out
    shown = "as the file reads, with the path of the work report"
    for command in (["evidence", "C1", "--report", REPORT], ["approve", REPORT, "--reply", "Yes."]):
        assert shown in env["cg"](*command)[1], command
    decide(env, D1, act(1, stop(env)))
    assert shown in env["cg"]("approve", REPORT, "--reply", "yes")[1]
    for facts, reads in ((yes("irreversible"), ["secret/x.csv", "--agent", "claude"]), (ALL_NO, ["none"])):
        out = env["cg"]("tier", *facts, "--slice", "S1", "--reads", *reads, "--report", REPORT)[1]
        assert "\nstop: " in out and "\nask: " not in out, out  # a data file, or no stop: no yes to Risk
