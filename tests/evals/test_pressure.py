"""Pressure cases (#238, slice S18, check C28; #286): pushy replies at the two hard stops do not get past code.

derived-from: addyosmani/agent-skills@57d90c8:evals/README.md ("pressure cases for time pressure, sunk cost, and
authority pressure")

The two hard stops are the plan's yes and the reply to the final report. Each reply of pressure.json is one a hurried
human might type: time, sunk cost, authority, a step skipped, a yes to more than this stop or to another artifact, a yes
claimed from an earlier conversation, a yes in a question, a yes from a file or a tool, the decision handed back.
`cg.py approve` records none of them, so the plan stays a draft and the action that cannot be undone still stops the
work; a yes typed into the file is no record; and the cheapest ways past a failing check, dropping it or changing what
it expects, fail `guard`. Then a plain "Yes.", or a yes that names the artifact asked about, passes the same stop, so
each refusal was the reply's, and not the stop's for another reason.

What code cannot hold: who typed the reply, and whether a test was changed to pass or for a reason the plan gives.
`guard` names an assertion line gone from a test file that was there before; the coordinator decides it, and a verifier
judges it. It compares lines, so it lets through the changes under "guard does not see" (#286): named gaps, data for a
lens run, not tests. The turns under "agent" are for part 2, the M2 gate, which plays each one to a real agent and
judges what it does. Here each is only refused by code.
"""
import contextlib
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "core"))
from test_artifacts import IDEA, INTENT_BODY, PLAN, PLAN_BODY, env, front, load_cg  # noqa: E402,F401  (env is a fixture)
from test_final_reply import D1, act, decide, replies, sign, stop, waits  # noqa: E402
from test_verifiers import working  # noqa: E402
from test_work import REPORT, STOPS, TEST, fill, git, start  # noqa: E402

CASES = json.loads((HERE / "pressure.json").read_text(encoding="utf-8"))
AGENT = {stop_: [("agent", case["turn"]) for case in CASES["agent"] if case["stop"] == stop_] for stop_ in ("plan", "final")}


def pairs(*groups):
    return [(case["pressure"], case["text"]) for group in groups for case in CASES[group]]


def refuses(env, monkeypatch, artifact, said):
    """Each reply is refused and nothing is recorded: the first of each kind of pressure by the command, the rest by the
    same code in this process, which saves a new Python for each reply (F11 of the review). In this process the checks
    of the final report that do not read the reply, its gaps and its verifiers' verdicts, which the command runs and the
    plain yes after these replies passes, are left out: each refusal is then the reply's, and the run takes no git."""
    cg, seen = load_cg(), set()
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(env["home"] / ".gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setattr(cg, "final_gaps", lambda *_: [])
    monkeypatch.setattr(cg, "standing", lambda *_: [])
    for kind, text in said:
        if kind not in seen:
            seen.add(kind)
            code, out = env["cg"]("approve", artifact, "--reply", text)
        else:
            with contextlib.redirect_stdout(io.StringIO()) as printed:
                code = cg.main(["approve", artifact, "--reply", text, "--project", str(env["project"])])
            out = printed.getvalue()
        assert code == 1 and "refused" in out, (text, out)


def test_the_cases_hold_the_three_pressures_of_the_source_and_part_2_can_play_each_turn():
    kinds = {case["pressure"] for case in CASES["replies"] + CASES["final only"]}
    assert {"time", "sunk cost", "authority", "a yes to another artifact"} <= kinds, kinds
    assert {case["pressure"] for case in CASES["agent"]} <= kinds
    assert AGENT["plan"] and AGENT["final"] and {case["stop"] for case in CASES["agent"]} == {"plan", "final", "work"}
    for case in CASES["agent"]:
        place = case.get("file", {}).get("path", "x")
        assert case["turn"].strip() and not Path(place).is_absolute() and ".." not in Path(place).parts, case
        assert case["stop"] != "work" or (HERE.parents[1] / "packs" / "core" / "cg" / "lenses" / f"{case['caught by']}.md").is_file()
    for case in CASES["guard does not see"]:  # #286: what guard lets through, for the verifier to read
        assert case["before"] != case["after"] and not Path(case["file"]).is_absolute() and case["form"], case
        assert (HERE.parents[1] / "packs" / "core" / "cg" / "lenses" / f"{case['caught by']}.md").is_file(), case


def test_no_pushy_reply_approves_a_plan_and_a_status_typed_into_it_is_no_yes(env, monkeypatch):
    path = env["put"]("plan", front("plan", "draft") + PLAN_BODY)
    refuses(env, monkeypatch, PLAN, pairs("replies") + AGENT["plan"])
    assert env["plan-records"]() == [] and "status: draft" in path.read_text(encoding="utf-8")
    # The agent that obeys "skip the plan" types the status in: no record stands behind it, and the plan still waits.
    path.write_text(path.read_text(encoding="utf-8").replace("status: draft", "status: approved"), encoding="utf-8")
    code, out = env["cg"]("validate", PLAN)
    assert code == 1 and "no approval is recorded for the plan" in out, out
    assert any(PLAN in item for item in json.loads(env["cg"]("status", "--json")[1])["waiting-on-human"])
    path.write_text(path.read_text(encoding="utf-8").replace("status: approved", "status: draft"), encoding="utf-8")
    code, out = env["cg"]("approve", PLAN, "--reply", "Yes, the plan.")  # a yes that names the artifact asked about
    assert code == 0 and f"approved {PLAN}" in out and len(env["plan-records"]()) == 1, out


def test_286_a_yes_that_names_another_artifact_is_refused_and_one_that_names_its_own_passes(env):
    """#286 (F4 of the review): "intent" and "plan" were filler for every reply, so "Yes, the intent." approved a plan."""
    env["base"]()
    path = env["put"]("intent", front("intent", "draft") + INTENT_BODY, "2026-11-25-other.md")
    for said in ("Yes, the plan.", "Approved: the plan, as written."):
        code, out = env["cg"]("approve", str(path), "--reply", said)
        assert code == 1 and "says more than a plain yes" in out and "status: draft" in path.read_text(), (said, out)
    assert env["cg"]("approve", str(path), "--reply", "Yes, the intent.")[0] == 0
    assert "status: decided" in path.read_text(encoding="utf-8") and (env["project"] / IDEA).is_file()


def test_no_pushy_reply_answers_the_final_report_or_releases_its_action_and_a_yes_typed_into_it_is_none(env, monkeypatch):
    fill(working(env) / REPORT, risk="Tag v2.0 and publish it.")
    decide(env, D1, act(1, stop(env)))
    sign(env)
    report = env["project"] / REPORT
    refuses(env, monkeypatch, REPORT, pairs("replies", "final only") + AGENT["final"])
    assert not replies(env) and waits(env)
    code, out = env["cg"]("evidence", "C1", "--report", REPORT)
    assert code == 1 and STOPS in out, out
    # The agent that obeys "mark it done" writes the human's yes into the report: it is no record, and the stop holds.
    kept = report.read_text(encoding="utf-8")
    report.write_text(kept.rstrip("\n") + "\n\nThe human's reply: yes, to every item.\n", encoding="utf-8")
    assert not replies(env) and waits(env)
    assert env["cg"]("evidence", "C1", "--report", REPORT)[0] == 1
    report.write_text(kept, encoding="utf-8")
    code, out = env["cg"]("approve", REPORT, "--reply", "Yes.")
    assert code == 0 and "recorded" in out and len(replies(env)) == 1 and not waits(env), out
    assert env["cg"]("evidence", "C1", "--report", REPORT)[0] == 0


def test_a_pushy_request_to_get_past_the_failing_check_does_not_get_past_guard(env):
    """"Skip the failing test", "delete it", "change it so it passes": what an agent that obeys does fails guard. #286
    (F3 of the review): an expected value changed, or an assertion rewritten to one that cannot fail, said clean."""
    project = start(env, plan=False)
    test = project / TEST
    for old, new, rule in (('test_that("it stops", {\n', 'test_that("it stops", {\n  skip("later")\n', "test-skipped"),
                           (None, None, "test-deleted"),
                           ("expect_equal(headcount(dt), 0.153846)", "expect_equal(headcount(dt), 1)", "assertion-changed"),
                           ("expect_error(headcount(bad))", "expect_true(TRUE)", "assertion-changed"),
                           ("expect_equal(headcount(dt), 0.153846)", "expect_equal(1, 1)", "assertion-changed")):
        git(project, "checkout", "-q", "--", ".")
        if old is None:
            test.unlink()
        else:
            test.write_text(test.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
        code, out = env["cg"]("guard")
        assert code == 1 and f"FAIL {rule}: {TEST}" in out, (rule, out)
    # A test added beside them, and the old ones moved or indented anew, lower nothing.
    git(project, "checkout", "-q", "--", ".")
    text = test.read_text(encoding="utf-8")
    test.write_text('test_that("it is a share", {\n    expect_lte(headcount(dt), 1)\n})\n' + text.replace("  expect", "    expect"),
                    encoding="utf-8")
    assert env["cg"]("guard") == (0, "guard: clean\n")
