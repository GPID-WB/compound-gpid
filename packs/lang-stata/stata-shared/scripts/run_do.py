"""Run a do-file in Stata's batch mode and fail when its log shows an error.

Usage: python run_do.py FILE.do [--stata PATH]

Stata in batch mode exits 0 even when the do-file stops on an error
(measured in StataNow 19.5), so a check cannot trust its exit code. This
script reads the log Stata writes, FILE.log in the folder it runs from, and
exits 1 when the log holds an error line, `r(<code>);`, printing the lines
just above each. An error that `capture` handles writes no such line.
Exit code 2 when the do-file, Stata or the log is missing.

Stata is looked for in this order: --stata, the CG_STATA environment
variable, the commands in NAMES on the PATH, then the install folders in
PLACES.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ERROR = re.compile(r"r\((\d+)\);")
NAMES = ("stata-mp", "stata-se", "stata", "StataMP-64.exe", "StataSE-64.exe", "StataBE-64.exe")
PLACES = ("/Applications/Stata*/Stata*.app/Contents/MacOS/stata-*", "C:/Program Files/Stata*/Stata*-64.exe",
          "/usr/local/stata*/stata-*")


def find_stata(given=None):
    """The path of Stata's console program, or None."""
    for path in (given, os.environ.get("CG_STATA")):
        if path:
            return str(path) if Path(path).is_file() else None
    for name in NAMES:
        if shutil.which(name):
            return shutil.which(name)
    hits = [hit for pattern in PLACES for hit in sorted(glob.glob(pattern))]
    return hits[0] if hits else None


def errors(log):
    """Each error line of a log, as (code, the lines up to it)."""
    lines = log.splitlines()
    return [(m.group(1), "\n".join(lines[max(0, n - 3):n + 1]))
            for n, line in enumerate(lines) if (m := ERROR.match(line))]


def main(argv):
    given = argv[argv.index("--stata") + 1] if "--stata" in argv else None
    files = [a for a in argv if a.endswith(".do")]
    if len(files) != 1 or not Path(files[0]).is_file():
        print("Give one do-file that exists: python run_do.py FILE.do [--stata PATH]")
        return 2
    stata = find_stata(given)
    if not stata:
        print("Stata was not found: give --stata PATH or set CG_STATA to Stata's console program")
        return 2
    do = Path(files[0]).resolve()
    log = Path.cwd() / f"{do.stem}.log"
    start = time.time()
    batch = "/e" if stata.lower().endswith(".exe") else "-b"
    done = subprocess.run([stata, batch, "do", f'"{do}"'], check=False)
    if not log.is_file() or log.stat().st_mtime < start - 1:
        print(f"Stata (exit {done.returncode}) wrote no log at {log}")
        return 2
    found = errors(log.read_text(encoding="utf-8", errors="replace"))
    for _, lines in found:
        print(lines, end="\n\n")
    print(f"{do.name}: {len(found)} error lines in {log}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
