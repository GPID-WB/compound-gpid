"""C85 of the 2.0 release plan (R60, S16): the test install on a Windows machine, proved by records of cg.py evidence.

Reads the checklist .cg-docs/windows-install-checklist.md; the one-page start, the first path in backticks on the
checklist's first line; and the records of S16's work report under .cg-docs/evidence/, as cg.py writes them.

- A step is a line in a code block of the checklist that runs `cg.py evidence --report REPORT ... --run --% COMMAND`.
  After `--%` PowerShell passes the rest of the line as it is, so COMMAND is quoted as a Windows program reads one
  argument (subprocess.list2cmdline), and it reaches cg.py with its quotes intact.
- A page command is each line of a code block of the page. cg.py evidence runs a command through cmd on Windows, and
  the page's commands are PowerShell, so each runs as `powershell -NoProfile -Command "<the command>"` (wrap). The
  checklist holds no copy of them: --lines prints the line the maintainer types for each, read from the page.

Exit 0 when the first step is `cmd /c ver`, which exits 0 only on Windows, and the newest record of each step and of
each page command exited 0; 1 otherwise; 2 when the checklist or the page is missing. Reads no data file; writes
nothing.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packs" / "core" / "cg" / "scripts"))
import cg

CHECKLIST = ".cg-docs/windows-install-checklist.md"
VER = "cmd /c ver"
STEP = re.compile(r"(.*\bevidence\b.*--report (\S+) .*--run --% )(.+)$")


def code_lines(text):
    """The lines of the fenced code blocks of a Markdown text, in order: no blank line and no PowerShell comment."""
    inside = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            inside = not inside
        elif inside and line.strip() and not line.strip().startswith("#"):
            yield line.strip()


def step_numbers(text):
    """For each step, the number of the item of the checklist's list that holds it, so the output names it so."""
    numbers, number, inside = [], "", False
    for line in text.splitlines():
        inside ^= line.lstrip().startswith(("```", "~~~"))
        held = re.match(r"(\d+)\. ", line)
        number = held[1] if held and not inside else number
        numbers += [number or str(len(numbers) + 1)] * bool(inside and STEP.match(line.strip()))
    return numbers


def page_commands(text):
    return list(code_lines(text))


def wrap(command):
    """The command cg.py evidence records for a page command: PowerShell, run from cmd."""
    return "powershell -NoProfile -Command " + subprocess.list2cmdline([command])


def msvc_split(text):
    """The arguments a Windows program reads from a command line: the rules subprocess.list2cmdline writes for."""
    args, arg, quoted, slashes, started = [], [], False, 0, False
    for ch in text + " ":
        if ch == "\\":
            slashes += 1
            continue
        if ch == '"':
            arg.append("\\" * (slashes // 2) + '"' * (slashes % 2))
            quoted ^= slashes % 2 == 0
        elif ch in " \t" and not quoted:
            arg.append("\\" * slashes)
            if started or slashes:
                args.append("".join(arg))
            arg, slashes, started = [], 0, False
            continue
        else:
            arg.append("\\" * slashes + ch)
        slashes, started = 0, True
    return args


def read_checklist(text):
    """(the page's path, S16's work report, what each line types before the command, the steps' commands)."""
    first = (text.splitlines() or [""])[0]
    page = (re.findall(r"`([^`]+)`", first) or [None])[0]
    found = [m.groups() for m in map(STEP.match, code_lines(text)) if m]
    steps = [(lambda a: a[0] if len(a) == 1 else command)(msvc_split(command)) for _, _, command in found]
    return page, found[0][1] if found else None, found[0][0] if found else "", steps


def check(project, lines=False):
    """(exit code, what to print)."""
    if not (project / CHECKLIST).is_file():
        return 2, [f"missing: the checklist {CHECKLIST}"]
    text = (project / CHECKLIST).read_text(encoding="utf-8")
    page, report, prefix, steps = read_checklist(text)
    if not page or not (project / page).is_file():
        return 2, [f"missing: the one-page start {page or '(the first line of the checklist names no path)'}"]
    commands = page_commands((project / page).read_text(encoding="utf-8"))
    if lines:
        return (0, [prefix + subprocess.list2cmdline([wrap(c)]) for c in commands]) if prefix else \
            (1, ["no step of the checklist runs cg.py evidence --run --%, so no line can be printed"])
    out = [] if steps else ["no step: no line in a code block of the checklist runs cg.py evidence --run --%"]
    out += [f"the first step is not {VER}: {steps[0]}"] * bool(steps and steps[0] != VER)
    out += [f"no command in a code block of {page}"] * (not commands)
    others = {m[2] for m in map(STEP.match, code_lines(text)) if m} - {report}
    out += [f"the steps name more than one work report: {', '.join(sorted(others | {report}))}"] * bool(others)
    newest = {r.get("command-digest"): r for _, r in cg.records(project, {"name": Path(report).name}, "check")
              if r.get("report") == report} if report else {}
    for label, items, numbers in (("step", steps, step_numbers(text)),
                                  ("page command", [wrap(c) for c in commands], range(1, len(commands) + 1))):
        for n, command in zip(numbers, items):
            held = newest.get(cg.sha_of(command))
            if held is None or held.get("exit") != 0:
                out.append(f"{'no record' if held is None else 'exit ' + str(held.get('exit'))}: {label} {n}: {command}")
    return (1, out) if out else (0, [f"ok: {len(steps)} steps and {len(commands)} page commands of {page}, the newest "
                                     f"record of each in {report} exited 0"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--project", default=str(ROOT), help="the clone of the hub to read (default: this one)")
    parser.add_argument("--lines", action="store_true", help="print the line the maintainer types for each command "
                                                             "of the page, in order, and check nothing")
    args = parser.parse_args(argv)
    code, out = check(Path(args.project), args.lines)
    print("\n".join(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
