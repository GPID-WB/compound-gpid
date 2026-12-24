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
    for line in ("!echo bad", "quietly shell cmd", "capture erase x", "ssc install x",
                 "save ../x", 'graph export "/tmp/x"', "net install x", "cd elsewhere",
                 "version 19: cd /tmp\nsave elsewhere", "mi xeq: cd /tmp",
                 'display " // " + filewrite("/tmp/x", "x")', "asdoc cd /tmp",
                 "display 1 // ///\nshell cmd", "cap noi sh cmd", "do other.do", "file open f using x, write"):
        assert reason(start + line) == "unsafe or unsupported"
    assert runner["result"]("r(111); t=0.01\n") == "r(111)"
    assert runner["result"]("") == "incomplete log"
