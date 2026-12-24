"""Run the Stata examples of the pack that load or make their own data, and name each that stops (#297).

It runs text this repository has reviewed: it is no safe place for other code. A block that needs another
block, a value of the plan (<placeholder>) or something UNSAFE names is counted, not run, and so is a block of
Mata alone. A pass says that a block ran to its end, not that its numbers are right.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

PACK = Path(__file__).resolve().parents[1] / "packs/lang-stata"
BLOCK = re.compile(r"^[ \t]*```(stata|mata)[ \t]*\n(.*?)^[ \t]*```", re.M | re.S)
# What an example may not do here: read a project's own data, leave its folder, delete, install, or start another
# program or do-file.
UNSAFE = re.compile(r"^\s*(?:(?:qui\w*|cap\w*|noi\w*)\s+)*!|\"data/|\b(?:sh|shell|xshell|winexec|era|erase|copy +\"?https?|_unlink|rm|rmdir|unlink|cd|chdir|adopath|sysdir|net|ssc|install|do|run|"
                    r"python|rcall|filewrite|file open)\b|\.\./|~/|[\"(=\s]/\w|\b[A-Za-z]:[/\\]|\$(?!ML_)\{?\w", re.M)
DONE = "STATA_EXAMPLE_COMPLETE"


def skip_reason(code):
    """Why a block does not run here, or None. The comments of a block are not read."""
    code = re.sub(r"(?:^|(?<=\s))//(?!/).*$|^\s*\*.*$", "", code, flags=re.M)
    if re.search(r"<\w+>", code):
        return "placeholder"
    if not re.search(r"^\s*(sysuse|webuse|set obs|input)\b", code, re.M):
        return "needs setup"
    return "left out" if UNSAFE.search(code) else None


def result(log):
    error = re.search(r"^r\((\d+)\);", log, re.M)
    if error:
        if error[1] == "199":
            command = re.search(r"command (\w+) is unrecognized", log)
            if command:
                return f"missing command {command[1]} (r(199))"
        return f"r({error[1]})"
    return "passed" if DONE in log.splitlines() else "incomplete log"


def run(job):
    args, path, line, language, code = job
    reason = "Mata block" if language == "mata" else skip_reason(code)
    if reason:
        return path, line, reason
    with tempfile.TemporaryDirectory() as folder:
        cwd = Path(folder)
        plus = args.plus or cwd
        (cwd / "profile.do").write_text("version 19\n")  # Take precedence over a personal startup file.
        setup = f'version 19\nsysdir set PLUS "{plus}/"\nsysdir set PERSONAL "{cwd}/"\n'
        (cwd / "example.do").write_text(setup + code + f'\ndisplay "{DONE}"\n', encoding="utf-8")
        try:
            proc = subprocess.run([args.stata, "-b", "do", "example.do"], cwd=cwd,
                                  capture_output=True, timeout=180)
        except subprocess.TimeoutExpired:
            return path, line, "timeout"
        log = cwd / "example.log"
        status = result(log.read_text(errors="replace")) if log.exists() else "missing log"
        return path, line, f"exit {proc.returncode}" if proc.returncode else status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stata", required=True)
    parser.add_argument("--plus", type=Path)
    parser.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args()
    if args.plus:
        args.plus = args.plus.resolve()
        if not args.plus.is_dir() or re.search(r'["`$\r\n]', str(args.plus)):
            parser.error("expected a local package folder")
    jobs = []
    for path in args.files or sorted(PACK.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        for block in BLOCK.finditer(text):
            jobs.append((args, path, text.count("\n", 0, block.start(2)) + 1, *block.groups()))
    counts = Counter()
    failed = False
    with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(4) as pool:
        if args.plus:  # a package may write its settings, or install another one, beside itself
            args.plus = shutil.copytree(args.plus, Path(folder).resolve() / "plus")
        for path, line, status in pool.map(run, jobs):
            counts[status] += 1
            if status not in ("passed", "needs setup", "placeholder", "Mata block"):
                print(f"{path}:{line}: {status}")
                failed |= status != "left out" and not status.startswith("missing command ")
    for status, n in counts.items():
        print(f"{status}: {n}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
