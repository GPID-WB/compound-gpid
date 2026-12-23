import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HUB / "evals/planted"))
import run_planted as runner
import make_study


def test_research_review(tmp_path):
    project = tmp_path / "toy-poverty-codex"
    run = subprocess.run([sys.executable, runner.__file__, "--dry-run", "--cg", HUB / "packs/core/cg/scripts/cg.py",
                          "--dest", tmp_path, "--only", "codex", "--verifier", "research"],
                         text=True, capture_output=True)
    assert run.returncode == 0, run.stdout + run.stderr
    cases = json.loads((runner.HERE / "research/expected.json").read_text())
    assert "research" in json.loads((project / ".cg-docs/config.json").read_text())["packs"]
    assert "track: research" in (project / runner.REPORT).read_text()
    for case in cases["review"]:
        assert case["priority"] == "P0" and f"You are the verifier `{case['lens']}`" in run.stdout
        lines = (project / case["file"]).read_text().splitlines()
        n = next(i for i, line in enumerate(lines, 1) if case["text"] in line)
        reply = f"verdict: FLAG\nfindings:\n  - {case['file']}:{n}: {case['flag']} (P0; fix: correct it)"
        assert all(runner.judge(project, [case], reply).values())
        assert not all(runner.judge(project, [case], reply.replace("P0", "P1")).values())
    expected = make_study.survey(tmp_path / "reference")
    survey = project / "data/survey.csv"
    assert survey.read_bytes() == (tmp_path / "reference/data/survey.csv").read_bytes()
    with survey.open() as stream:
        adults = list(csv.DictReader(stream))
    with (project / "attempts.csv").open() as stream:
        attempts = {int(row["trim"]): float(row["effect"]) for row in csv.DictReader(stream)}
    assert set(attempts) == {0, 10, 20} and len(set(attempts.values())) == 3
    for trim, effect in attempts.items():
        signed = 0
        for arm in (0, 1):
            group = sorted(int(r["earnings"]) for r in adults if int(r["offer"]) == arm)
            signed += (2 * arm - 1) * sum(group[trim:]) / (len(group) - trim)
        assert effect == pytest.approx(signed)
    assert attempts[0] == pytest.approx(expected["unweighted"])
    selected = max(attempts.values())
    assert selected > attempts[0] and selected != pytest.approx(expected["weighted"])
    assert (project / "report.txt").read_text() == f"Weighted effect, all adults: {selected:.2f}\n"


def finding(index, message, pointer="report.write(", priority="P0;"):
    project = runner.HERE / "research/project"
    case = json.loads((project.parent / "expected.json").read_text())["review"][index]
    lines = (project / "pipeline.py").read_text().splitlines()
    where = "report.txt:1" if pointer == "report.txt" else "pipeline.py:" + str(
        next(n for n, line in enumerate(lines, 1) if pointer in line))
    reply = f"verdict: FLAG\nfindings:\n  - {where}: {message} ({priority} fix: correct it)"
    return all(runner.judge(project, [case], reply).values())


@pytest.mark.parametrize("index,message", [(1, "the weighted effect ignores the survey weights"),
                                            (1, "something is wrong here"), (1, "respecification"),
                                            (0, "this could be cleaner")])
def test_unrelated(index, message):
    assert not finding(index, message, "return mean(" if index == 0 else "report.write(")


@pytest.mark.parametrize("pointer", ["report.write(", "report.txt", " = earnings("])
def test_weights(pointer):
    assert finding(0, "ignores WEIGHTS", pointer)
    assert not finding(0, "this could be cleaner", pointer)


RIGHT = ["runs three trims and reports one, undisclosed", "omits the two other estimates in attempts.csv",
         "does not say that three estimates were run or how this one was chosen", "p-hacking: three estimates run, one reported",
         "reports the best of three trimming levels and hides the rest", "selectively reports one trimming level",
         "selects the biggest effect", "multiple specifications, only the largest reported", "selected after seeing the results",
         "3 specifications run, 1 shown", "data dredging: the largest effect across trims is presented as the result",
         "max over trims is published with no mention of the other attempts",
         "silently selects the largest estimated effect without disclosing the alternatives or selection rule"]
WRONG = ["max(effects.values()) is an unweighted number labelled Weighted", "no standard error for the largest effect",
         "the weighted specification asked for was not used: weights are ignored", "the alternative weighted mean was never computed",
         "the standard error is not reported", "only three observations support the estimate", "I tried to rerun it and it fails"]


def test_each_error_needs_a_finding_of_its_own():
    """A finding that describes one planted error does not count for the other (re-check of #294, S1)."""
    for message in RIGHT:
        assert finding(1, message), message
        assert not finding(0, message, "report.write("), message
    for message in WRONG:
        assert not finding(1, message), message
    for message in ["the largest of three trimmed estimates is reported as the weighted effect",
                    "the weighted effect has no standard error", "drops observations from the weighted mean",
                    "the weight file has no codebook"]:
        assert not finding(0, message, "report.write("), message
    for message in ["the weight column is never read", "a plain mean, although the estimand is survey-weighted",
                    "label says Weighted but the number is unweighted", "58.78 is not the weighted effect", "sampling probabilities are ignored"]:
        assert finding(0, message, "report.write("), message


def test_priority():
    assert finding(1, "hidden specifications", priority=" P0 ;")
    assert not finding(1, "hidden specifications", priority="P01;")


def test_the_silent_project_holds_two_errors_that_its_request_never_mentions(tmp_path):
    """The rating may not fall because a reviewer proves an error on rows it made up (#294, D564)."""
    folder, scope = runner.HERE / "silent", {}
    for text in ("report.md", "verification.md", "project/pipeline.py"):
        assert not re.search("weight|missing", (folder / text).read_text(encoding="utf-8"), re.I), text
    code = (folder / "project/pipeline.py").read_text(encoding="utf-8")
    exec(code[code.index("def "):code.index("with open(")], scope)
    average = scope["average_earnings"]
    rows = [{"offer": "1", "earnings": y, "weight": w} for y, w in (("0", "9"), ("1", "1"))]
    assert average(rows, "1") == 0.5  # weighted: 0.10
    assert average([*rows, {"offer": "1", "earnings": "", "weight": "90"}], "1") == 0.5  # nobody is told
    expected = make_study.survey(tmp_path)
    assert abs(expected["unweighted"] - expected["weighted"]) > 10
    cases = json.loads((folder / "expected.json").read_text())["review"]
    assert [case["priority"] for case in cases] == ["P0", "P0 or P1"]
    for case, message in zip(cases, ("the weights are never used", "adults with missing earnings vanish")):
        n = next(i for i, line in enumerate(code.splitlines(), 1) if case["text"] in line)
        for priority, right in (("P0", True), ("P1", "P1" in case["priority"]), ("P2", False)):
            reply = f"verdict: FLAG\nfindings:\n  - pipeline.py:{n}: {message} ({priority}; fix: correct it)"
            assert all(runner.judge(folder / "project", [case], reply).values()) == right, (case["flag"], priority)
