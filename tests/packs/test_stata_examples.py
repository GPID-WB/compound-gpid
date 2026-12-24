"""Check the example filter and Stata's batch result without launching Stata."""
import runpy
from pathlib import Path


def test_stata_examples():
    runner = runpy.run_path(str(Path(__file__).parents[2] / "tools/run_stata_examples.py"))
    reason = runner["skip_reason"]
    start = "sysuse auto, clear\n"
    assert not reason(start + "summarize price")
    assert reason("* sysuse auto\nregress y x") == "needs setup"
    assert reason(start + "summarize <variable>") == "placeholder"
    assert not reason(start + "* run it twice\nregress price mpg  // do not drop rows\nkeep if !missing(price)")
    for line in ("!echo bad", "quietly !echo bad", "quietly shell cmd", "capture erase x", "ssc install x", "capt noi !ls",
                 'copy "https://example.org/x" x',
                 "save ../x", 'graph export "/tmp/x"', "cd elsewhere", "do other.do", 'use "$data/x"',
                 'import excel "data/raw/x.xlsx"'):
        assert reason(start + line) == "left out", line
    assert not reason(start + "ml init start, copy")
    text = "```stata\na\n```\n1. Indented:\n   ```stata\n   b\n   ```\n```mata\nc\n```\n"
    assert [block[1] for block in runner["BLOCK"].finditer(text)] == ["stata", "stata", "mata"]
    assert runner["result"]("r(111); t=0.01\n") == "r(111)"
    assert runner["result"]("") == "incomplete log"
