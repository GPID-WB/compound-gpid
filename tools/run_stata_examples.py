"""Run reviewed, standalone Stata examples. This is not a sandbox for untrusted code."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import tempfile

PACK = Path(__file__).resolve().parents[1] / "packs/lang-stata"
BLOCK = re.compile(r"^```stata[ \t]*\n(.*?)^```", re.M | re.S)
# Only the command families used in the worked examples. Check prefixes too.
COMMANDS = set("""
args areg asdoc calculate_winsorized_mean assert binsreg binstest bootstrap clear coefplot correlate count cvplot
diagnostic_suite display drop egen elasticnet end estadd estat estimates estpost eststo
esttab etregress eventdd factor forvalues foreach format gcollapse gegen gen generate
generate_report gettoken graph heckman hettest histogram imtest linktest input isid ivregress jackknife
kdbwselect kdensity kdrobust keep kwallis label lasso lassocoef levelsof loadingplot
local log logit lowess lpbwselect lpoly lprobust margins marksample matrix mean median mi
missings ml mleval mlsum nlcom npregress outreg2 ovtest panel_diagnostics pca post
postclose postfile povdeco predict preserve probit program psmatch2 putdocx putexcel
pwcorr qreg range rangestat ranksum reg reghdfe regress rename replace restore return
roctab rreg save scalar scatter screeplot sem set signrank signtest simulate sort
spearman spset sts stset stsplit summarize svmat svar svydescribe svyset syntax sysuse
simple_byable swilk tab tabout tabstat tebalance teffects tempvar test tsset ttest twoway use var version
vif webuse winsor winsor2 xtabond xtabond2 xtcsd xtile xtreg xtscc xtserial xtset
xtsum xttest3 synth
""".split())
DONE = "STATA_EXAMPLE_COMPLETE"


def skip_reason(code):
    if re.search(r"<\w+>", code):
        return "placeholder"
    if not re.search(r"^\s*(sysuse|webuse|set obs|input)\b", code, re.M):
        return "needs setup"
    # Keep file names local and literal. Never expand a macro as a command.
    unsafe = "unsafe or unsupported"
    # A comment or quoted string can contain /// without continuing the command.
    for physical in code.splitlines():
        prefix, join, _ = physical.partition("///")
        if join and ("//" in prefix or prefix.lstrip().startswith("*") or prefix.count('"') % 2):
            return unsafe
    if re.search(r"^\s*!", code, re.M):
        return unsafe
    for raw in re.sub(r"[ \t]+///[^\n]*\n", " ", code).splitlines():
        line = re.split(r"\s+//", raw, maxsplit=1)[0].strip().lower()
        if not line or line.startswith(("*", "//")) or line in ("}", "else {", "quietly {"):
            continue
        if line.count('"') % 2:
            return unsafe
        if re.fullmatch(r"/\*[^*]*\*/", line):
            continue
        if re.fullmatch(r"""mata: st_matrix\("\w+", mean\(st_matrix\("\w+"\)'\)\)""", line):
            continue
        if re.fullmatch(r"matrix \w+ = \([., \\0-9]+\)", line):
            continue
        if re.search(r"(?<!if )!(?!=|missing\()|\.\.|/\*|\*/|~|\\(?![%$])|\b(sh|shell|erase|rm|winexec|install|filewrite|"
                     r"unlink|rmdir|mkdir|chdir|adopath|sysdir|python|plugin|mata|net|ssc|do|run)\b", line):
            return unsafe
        if re.search(r'"/|[(=]/|[a-z]:/|\$[\w{]', line.replace("$ml_y1", "")):
            return unsafe
        if re.search(r"""\b(?:using|save|saving|export|putexcel set|keep)\s*[( ]+["']?[^ ,)]*[/`$]""", line):
            return unsafe
        line = re.sub(r"^(?:(?:quietly|capture|noisily) +|(?:by|bysort) [^:]+: *)+", "", line)
        if re.fullmatch(r"(?:else )?if (?:[^!]|!=)+ (?:\{|exit _rc)", line) or re.fullmatch(r"if `todo' (?:quietly )?replace .+", line):
            continue
        if re.fullmatch(r'(?:"\w+" +)?[-.\d ]+', line):
            continue
        cmd = re.split(r"[ ,:]", line)[0]
        if cmd not in COMMANDS:
            return unsafe
        if cmd == "version" and not re.fullmatch(r"version [0-9.]+", line):
            return unsafe
        if cmd == "mi" and not re.match(r"mi (set |register |impute |estimate: xtreg )", line):
            return unsafe
        if cmd == "asdoc" and not re.match(r"asdoc (summarize|correlate|pwcorr|regress|tabstat|xtreg) ", line):
            return unsafe
        if cmd == "log" and not re.fullmatch(r"log (close|using [\w.\"]+, replace)", line):
            return unsafe
        if cmd == "graph" and not line.startswith("graph export "):
            return unsafe
        if cmd == "set" and not re.match(r"set (obs|seed) ", line):
            return unsafe
        if cmd in ("sysuse", "webuse", "use") and not re.fullmatch(r"\w+ \w+(?:\.dta)?(, clear)?", line):
            return unsafe
        if ":" in line and re.match(r"(bootstrap|simulate|jackknife|eststo)\b", line):
            if not re.search(r":\s*(?:quietly )?(areg|regress|summarize|spearman|sim_hetero|simreg|sim_power|heckman|reg|xtreg|logit|probit|ivregress|reghdfe)\b", line):
                return unsafe
    return None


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
    args, path, line, code = job
    reason = skip_reason(code)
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
            jobs.append((args, path, text.count("\n", 0, block.start(1)) + 1, block[1]))
    counts = Counter()
    failed = False
    with ThreadPoolExecutor(4) as pool:
        for path, line, status in pool.map(run, jobs):
            counts[status] += 1
            if status not in ("passed", "needs setup", "placeholder", "unsafe or unsupported"):
                print(f"{path}:{line}: {status}")
                failed |= not status.startswith("missing command ")
    for status, n in counts.items():
        print(f"{status}: {n}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
