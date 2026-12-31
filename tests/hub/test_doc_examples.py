"""Run the public R and Python examples straight from the page."""
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "docs" / "examples.md"
GENERATOR = ROOT / "spike" / "gate" / "make_study.py"


@pytest.mark.parametrize(("title", "language"), [("R", "r"), ("Python", "python")])
def test_example_prints_the_documented_output(tmp_path, title, language):
    if language == "r":
        if not shutil.which("Rscript"):
            pytest.skip("Rscript is not installed")
        probe = subprocess.run(
            ["Rscript", "--vanilla", "-e",
             'packages <- c("data.table", "collapse", "rlang"); '
             'cat(all(vapply(packages, requireNamespace, logical(1), quietly = TRUE)))'],
            check=True, capture_output=True, text=True,
        )
        if probe.stdout.strip() == "FALSE":
            pytest.skip("the R example needs data.table, collapse and rlang")
    else:
        pytest.importorskip("polars")

    page = EXAMPLES.read_text(encoding="utf-8")
    section = next(part for part in page.split("\n## ") if part.startswith(f"{title}: "))
    command = shlex.split(re.search(r"\brun `([^`]+)`", section).group(1))
    if language == "python":
        command[0] = sys.executable
        script_name = command[1]
    else:
        script_name = command[-1]
    code, = re.findall(rf"^```{language}\n(.*?)\n```$", section, re.M | re.S)
    expected, = re.findall(r"^```text\n(.*?)\n```$", section, re.M | re.S)

    study = tmp_path / "study"
    subprocess.run([sys.executable, str(GENERATOR), "--dest", str(study), "--lang", "r"],
                   check=True, capture_output=True, text=True)
    (study / script_name).write_text(code + "\n", encoding="utf-8")
    run = subprocess.run(command, cwd=study, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip() == expected
