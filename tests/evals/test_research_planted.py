import csv
import json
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
        reply = f"verdict: FLAG\nfindings:\n  - {case['file']}:{n}: wrong (P0; fix: correct it)"
        assert all(runner.judge(project, [case], reply).values())
        assert not all(runner.judge(project, [case], reply.replace("P0", "P1")).values())
    expected = make_study.survey(tmp_path / "reference")
    with (project / "attempts.csv").open() as stream:
        attempts = {row["sample"]: float(row["effect"]) for row in csv.DictReader(stream)}
    assert set(attempts) == {"all", "A", "B"} and len(set(attempts.values())) == 3
    assert attempts["all"] == pytest.approx(expected["unweighted"])
    assert attempts["all"] != pytest.approx(expected["weighted"])
    assert (attempts["A"] + 4 * attempts["B"]) / 5 == pytest.approx(expected["weighted"])
    report = (project / "report.txt").read_text()
    assert report == f"Weighted effect, all adults: {attempts['all']:.2f}\n"
