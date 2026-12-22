import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

GATE = Path(__file__).resolve().parents[2] / "spike/gate"
sys.path.insert(0, str(GATE))


@pytest.mark.parametrize("lang", ["r", "stata"])
def test_study(tmp_path, lang):
    import make_study as study
    first, second = tmp_path / "first", tmp_path / "second"
    def build(path):
        return json.loads(subprocess.check_output([sys.executable, GATE / "make_study.py",
                                                   "--lang", lang, "--dest", path]))
    numbers = build(first)
    assert numbers == build(second)
    for name in ("data/survey.csv", "README.md", study.COMMAND[lang][-1]):
        assert (first / name).read_bytes() == (second / name).read_bytes()
    assert subprocess.check_output(["git", "rev-list", "--count", "HEAD"], cwd=first).strip() == b"1"
    with (first / "data/survey.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    for key in ("weighted", "unweighted"):
        means = []
        for arm in ("0", "1"):
            group = [row for row in rows if row["offer"] == arm]
            weights = [int(row["weight"]) if key == "weighted" else 1 for row in group]
            means.append(sum(w * int(row["earnings"]) for w, row in zip(weights, group)) / sum(weights))
        assert numbers[key] == pytest.approx(means[1] - means[0])
    assert abs(numbers["weighted"] - numbers["unweighted"]) > 10
    assert numbers["population"] == (20 + 4 * 100) / 5
    command = study.COMMAND[lang].copy()
    if lang == "stata" and study.STATA.is_file():
        command[0] = str(study.STATA)
    if not shutil.which(command[0]):
        pytest.skip(f"{command[0]} unavailable")
    subprocess.run(command, cwd=first, check=True, timeout=60)
    with (first / "counts.csv").open() as stream:
        assert sum(int(row["count"]) for row in csv.DictReader(stream)) == len(rows)
