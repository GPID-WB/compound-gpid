"""cg.py: the deterministic tooling of the core pack.

Usage, with the interpreter that ~/.cg/launcher.json records as <python>:
  "<python>" cg.py doctor [--project PATH]
  "<python>" cg.py status [--project PATH] [--json] [--guide [--playbook NAME]]
  "<python>" cg.py new TYPE TITLE... [--project PATH] [--date YYYY-MM-DD]
  "<python>" cg.py new plan TITLE... --intent INTENT [--other-work] [--project PATH] [--date YYYY-MM-DD]
  "<python>" cg.py new work-report TITLE... [--plan PLAN] [--project PATH] [--date YYYY-MM-DD]
  "<python>" cg.py decide TITLE... --decision TEXT --hard-to-reverse TEXT --surprising TEXT --trade-off TEXT
                      [--supersedes RECORD] [--project PATH] [--date YYYY-MM-DD]
  "<python>" cg.py decide TITLE... --out-of-scope TEXT [--project PATH] [--date YYYY-MM-DD]
  "<python>" cg.py validate [FILE...] [--strict] [--json] [--project PATH]
  "<python>" cg.py approve PLAN|INTENT|SOLUTION --reply "the human's reply, word for word" [--project PATH]
  "<python>" cg.py approve --reads FILE... --agent NAME --reply "..." [--project PATH]
  "<python>" cg.py approve REPORT [--stop] --reply "..." [--project PATH]
  "<python>" cg.py tier --fact NAME=yes|no... --touches FILE...|--slice ID --reads FILE|none... [--agent NAME]
                      [--report REPORT] [--json] [--project PATH]
  "<python>" cg.py evidence [CHECK-ID | --run COMMAND] [--verdict not-verified|inconclusive] --report REPORT
                      [--project PATH]
  "<python>" cg.py guard [--report REPORT] [--base COMMIT] [--project PATH]
  "<python>" cg.py repro --report REPORT [--project PATH]
  "<python>" cg.py scope --report REPORT [--project PATH]
  "<python>" cg.py claims --report REPORT [--project PATH]
  "<python>" cg.py check-push [--against REMOTE-BRANCH] [--project PATH]
  "<python>" cg.py verifiers PLAN|REPORT|SOLUTION --stage STAGE [--json] [--project PATH]
  "<python>" cg.py lessons [--like "A TITLE AND ITS TAGS"] [--project PATH]
  "<python>" cg.py conformance PLAN|REPORT|SOLUTION [--stage STAGE] [--verifier NAME --verdict VERDICT
                      --review independent|self-review [--finding "POINTER: WHAT"]... [--note TEXT]] [--json|--table]
  "<python>" cg.py route REPORT [--stage review|sign-off] [--json] [--decide "the coordinator's decisions"
                     | --reply "the human's reply, word for word"] [--project PATH]
  "<python>" cg.py packs [--json]
  "<python>" cg.py setup [--packs a,b] [--setting pack.key=value]... [--classification-levels "A;B"]
                       [--approved-tool "agent=level"]... [--data "path=level"]...
                       [--project PATH] [--dry-run]

What each command does and why is in docs/adr/0005-artifacts.md, 0006-evidence.md, 0008-verifiers.md,
0009 to 0013, 0017 and 0018, and in its --help.
PATH may be any folder inside the project: the commands use the nearest folder
above it that holds .cg-docs/, else the root of its git repository.
derived-from: addyosmani/agent-skills@e997ac5:skills/constraint-driven-development/SKILL.md; addyosmani/agent-skills@e997ac5:skills/doubt-driven-development/SKILL.md; addyosmani/agent-skills@e997ac5:skills/code-review-and-quality/SKILL.md; addyosmani/agent-skills@e997ac5:skills/code-simplification/SKILL.md; addyosmani/agent-skills@e997ac5:skills/documentation-and-adrs/SKILL.md; mattpocock/skills@d653911:skills/engineering/domain-modeling/SKILL.md; mattpocock/skills@d653911:skills/engineering/code-review/SKILL.md; addyosmani/agent-skills@fc5e54c:scripts/lib/skill-lint.js; addyosmani/agent-skills@98fcd37:skills/documentation-and-adrs/SKILL.md; addyosmani/agent-skills@3ae8214:skills/documentation-and-adrs/SKILL.md; mattpocock/skills@dc4eb4d:skills/engineering/setup-matt-pocock-skills/SKILL.md; cursor/plugins@ca782ed:pstack/skills/show-me-your-work/SKILL.md; cursor/plugins@ca782ed:pstack/skills/interrogate/SKILL.md; cursor/plugins@ca782ed:pstack/skills/create-verification-skill/SKILL.md; cursor/plugins@ca782ed:pstack/skills/maintain-verification-skill/SKILL.md; cursor/plugins@ca782ed:pstack/skills/reflect/SKILL.md; cursor/plugins@ca782ed:pstack/skills/correct/SKILL.md; v1:.agents/commands/cg-review.md; v1:.agents/commands/cg-fix-triage.md; v1:.agents/skills/cg-learnings-researcher.md
Standard library only, Python 3.9 or later, one implementation for every
operating system. Every write is atomic, and each record is its own file; a
verdict is one line added to the conformance record of its artifact.
"""
import argparse
import builtins
import datetime
import fnmatch
import hashlib
import json
import ntpath
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

CG_DIR = Path(__file__).resolve().parent.parent  # the cg skill folder
MIN_PYTHON = (3, 9)
PACK_KEYS = ("name", "version", "requires-core", "skills", "lenses", "tracks")

# The artifact schema. An artifact is a Markdown file under .cg-docs/ whose
# frontmatter is flat: one 'key: value' line per key, the value text or a
# one-line list. A file that says `schema: 2` is held to the tables below. A
# file with no `schema` key is version 1 and is read as it is (read_artifact).
SCHEMA = "2"
# Per type: the folder (version 1's, so old and new artifacts sit together),
# each status with what it means for status (waiting on the human, open or
# closed), and the headings the body must hold. The first status is the one
# `new` writes: the artifact is still being written.
ARTIFACTS = {
    "intent": {"folder": "brainstorms",
               "statuses": {"draft": "waiting", "decided": "closed", "dropped": "closed"},
               "sections": ["## Goal", "## Out of scope", "## A wrong result", "## Facts", "## Decisions",
                            "## Assumptions", "## Approaches considered"]},
    "plan": {"folder": "plans",
             "statuses": {"draft": "waiting", "approved": "open", "in-progress": "open",
                          "completed": "closed", "superseded": "closed", "dropped": "closed"},
             "sections": ["## Contract", "### Goal", "### Out of scope", "### Requirements", "### Checks",
                          "### Boundaries", "## Data register", "## Slices", "## Open questions"]},
    "work-report": {"folder": "work-reports",
                    "statuses": {"in-progress": "open", "completed": "closed", "dropped": "closed"},
                    "sections": ["## Changed", "## Checks", "## Evidence", "## Not checked"]},
    "review": {"folder": "reviews",
               "statuses": {"open": "waiting", "triaged": "open", "closed": "closed"},
               "sections": ["## Findings", "## Not checked"]},
    "decision": {"folder": "decisions",
                 "statuses": {"proposed": "waiting", "accepted": "closed", "superseded": "closed"},
                 "sections": ["## Decision"]},
    "solution": {"folder": "solutions",
                 "statuses": {"draft": "open", "verified": "closed", "superseded": "closed", "dropped": "closed"},
                 "sections": ["## Lesson", "## Enforced by"]},
}
ARTIFACT_FOLDERS = {kind: spec["folder"] for kind, spec in ARTIFACTS.items()}
COMMON_KEYS = ("type", "schema", "title", "date", "status")
# Each a path from the project root. `approval` is the record of the human's yes, written by approve.
LINK_KEYS = ("intent", "plan", "work-report", "review", "supersedes", "approval", "evidence")
KNOWN_KEYS = COMMON_KEYS + LINK_KEYS + ("size", "decided-by", "tags", "track")
SETTLED = ("dropped", "superseded")  # nobody will finish these, so unfilled text in them is no failure
# A decision is recorded only when all three hold (P8, #236): each begins its line under `## Why it is recorded`.
WHY_RECORDED = ("Hard to reverse", "Surprising without context", "A real trade-off")
# The artifacts that rest on the human's yes. Per type: the statuses a file may have when approve
# records a yes, the status code then writes over `draft`, and the statuses that need a yes on record.
APPROVED = {"plan": (("draft", "approved", "in-progress"), "approved", ("approved", "in-progress", "completed")),
            "intent": (("draft", "decided"), "decided", ("decided",)),
            "solution": (("draft", "verified"), "verified", ("verified",))}  # a lesson the human keeps (D246)
# Version 1 statuses that are open; `draft` waits on the human. Any other is closed.
V1_STATES = {"draft": "waiting", **dict.fromkeys(
    ("active", "in-progress", "planned", "open", "approved", "blocked", "handoff"), "open")}
# approve records a reply only when it is a plain yes and nothing else (the maintainer's decisions
# of 2026-11-26, #225): at least one of YES, and beside it only words of FILLER. Lists of what makes a
# reply not a yes kept missing cases, so the rule names what a yes is. grilling.md names each of YES,
# and each reply below, which only choose what the refusal says to ask next: a test holds them together.
YES = ("yes", "ok", "okay", "approved", "confirmed", "agreed", "i approve", "i confirm", "i agree", "go ahead",
       "sí", "si", "de acuerdo", "adelante")
FILLER = ("please", "thanks", "thank you", "gracias", "por favor", "it", "this", "that", "the", "intent", "plan",
          "as written", "as it is", "as it reads", "as shown", "proceed", "do it", "read it")
NOT_A_YES = {"sounds good": "vague", "looks good": "vague", "sure, go on": "vague", "sure, let's go": "vague",
             "i guess": "vague", "if you say so": "vague",
             "whatever you think": "handed-back", "up to you": "handed-back", "your call": "handed-back",
             "you decide": "handed-back"}
# What approve says of each kind of reply it refuses, with the question that comes next.
KINDS = {
    "vague": "agrees without deciding (P2); ask what they would change or what is unclear, and record "
             "the reply that settles it",
    "handed-back": "hands the decision back, and it stays the human's (P2); offer two concrete options as "
                   "a choice, say which you recommend, and record the reply that settles it",
    "no": "says no, or not yet; nothing is recorded, and nothing goes ahead on it",
    "no-yes": "holds no plain yes, so it is not recorded; ask whether it is a yes or what should change, "
              "and record the reply that settles it",
    "more": "says more than a plain yes, so it is not recorded; when it asks, corrects or adds something, "
            "deal with that and show what changed, then ask for a plain yes and record that reply",
}
# A reply that opens with one of these words is a no, or a not yet (#224).
SAYS_NO = r"(no|nope|not|don['’]?t|do not|stop|wait|hold on|cancel|never)\b"
# What stands in a table cell that nobody has filled in yet. The human's own words go in quotes.
NOT_FILLED = (r"(still |not yet |remains )?(open|pending|t\.?b\.?[dac]\.?|todo|fixme|xxx+|placeholder|unknown|"
              r"undecided|unanswered|unclear|unsure|unconfirmed|waiting|awaiting|later(?=\W*$)|n\.?/?a\.?|to be \w+|"
              r"to (decide|confirm|check|ask|answer|fill|follow)|ask( the human)?|fill( in)?(?=\W*$)|"
              r"not (yet )?(decided|answered|known|asked|given|sure|checked|confirmed)|not yet|"
              r"no (answer|reply|decision)( yet)?|none yet|nothing yet|don'?t know|no idea|"
              r"pendiente|por (decidir|confirmar|definir|ver|responder)|sin (respuesta|decidir|definir)|"
              r"abiert[oa]|desconocid[oa]|no s[eé])(?!\w)")
# A "Fails when" cell that says its check cannot fail: a bare word, or a claim about the check.
# "never converges" and "N/A values appear" are outcomes (review of #226). The rest is by judgement.
CANNOT_FAIL = (r"(there is )?((it|this|this check|the check)( will| would| can| does)? )?((never|n/a|not applicable|"
               r"none|nothing)(\W*$|\s*[,;:(]|\s+[-–—]\s)|(never|cannot|can ?not|can'?t|will not|won'?t|no)\s+"
               r"fail|always (passes|succeeds)\b|(passes|succeeds)\W*$|no (failing )?outcome\b)")
# A mark of something still open, inside other text. Capitals only, so "pending households" is prose.
# (Q1) stands where the answer to a question of the plan goes, until the answer is written there.
OPEN_MARK = (r"(?<![\"'])\b[A-Z0-9_-]*(TBD|TODO|FIXME|XXX|PENDING|PLACEHOLDER)[A-Z0-9_-]*\b(?![\"'])|\?\?\?|"
             r"<[A-Za-z][a-z]*( [A-Za-z][a-z]*)+>|\(Q\d+\)")
# What stands in a Source cell that names no source. "the human" is a source (grilling.md).
NO_SOURCE = (r"(none|no source|nowhere|not (found|checked|looked up|verified)|guess(ed)?|my guess|"
             r"assum(ed|ption)|(from )?memory|(general|common) knowledge|i think|i believe|presumably|"
             r"ninguna|ninguno|sin fuente)(?!\w)")
# The actions that cannot be undone (R70): D2 of #267's intent, the database or the store of Q19 and the push of
# R112. It is the meaning of the fact irreversible, the rule of repro on writing over an output reads it, and
# quick.md and rule 3 of worker.md write each item as it reads here. A commit or a push to the working branch, and
# a comment on this project's own issues and tasks, are not on it (D2, D12).
CANNOT_BE_UNDONE = (
    "deleting or overwriting data or a file that no commit or copy holds",
    "a merge or a push into main or into another shared branch that is not the working branch",
    "a tag or a release",
    "publishing a package, a dataset, a report, a site or an announcement",
    "an email or a message to people, a comment on another project's tracker included",
    "rewriting shared git history",
    "changing access or credentials",
    "a transfer or a rename of the repository",
    "reading a dataset that no data rule and no data register of the plan clears",
    "changing a database or a store outside the project, other than this project's own issues, labels, comments and "
    "ClickUp tasks and dates",
    "a push that cg.py check-push fails on",
)
# What the agent declares about a piece of work, each with what a yes means. tier adds what code
# can work out: whether this coding agent may read each data file, and the number of files.
FACTS = {
    "number": "it computes a number someone will read, or can change one",
    "personal": "it touches personal data, credentials or access rights",
    "irreversible": "it does an action that cannot be undone: " + "; ".join(CANNOT_BE_UNDONE),
    "interface": "it adds or upgrades a dependency, or alters something other code or other people rely on",
    "choice": "it needs a choice between real alternatives that the human has not made",
    "no-check": "no check would fail if the change were wrong",
}
MAX_FILES = 5  # a change that touches more files than this is not small
# A yes to one of these facts stops the work each time, on a plan too: no earlier approval covers it (#227).
ALWAYS_STOP = ("irreversible",)
# What guard looks for in a change (P4): per rule a pattern, whether only test files are searched,
# and whether more of it (True) or less of it (False) than the commit holds is the problem.
TEST_FILE = r"(^|/)(tests?|testthat|spec)/|(^|/)test[-_.][^/]*$|[-_.](test|spec)s?\.[^/.]+$"
GUARD = (
    ("test-removed", r"\btest_that\s*\(|^\s*(async\s+)?def test_\w+|^\s*(it|test|describe)\s*\(|^\s*func Test\w+|"
                     r"\btest_(check|dir|file)\s*\(|\bunittest\.main\s*\(", True, False),
    ("assertion-removed", r"\bexpect(_\w+)?\s*\(|\bassert\w*\b|\bstopifnot\s*\(", True, False),
    ("test-skipped", r"\b(skip(_\w+|If|Unless|Test)?|importorskip)\s*\(|\.skip\b|\bmark\.(skip|xfail)|\bx(it|describe)\s*\(|"
                     r"\bt\.Skip\(|\bif\s*\(\s*(FALSE|F|0)\s*\)|^\s*if\s+(False|0)\s*:", True, True),
    ("test-excluded", r"--(ignore|deselect)(-glob)?[=\s]|\bcollect_ignore(_glob)?\b", False, True),
    # A message is no warning and no error, so suppressMessages() is not here (review of #227).
    ("suppression-added", r"\bsuppress(Warnings)?\s*\(|#\s*(nolint|noqa|type:\s*ignore|pragma:\s*no cover)|pylint:\s*disable|"
                          r"\b(filterwarnings|simplefilter)\s*\(|\bwarn\s*=\s*-\s*\d|\bsilent\s*=\s*T(RUE)?\b|"
                          r"@ts-(ignore|nocheck|expect-error)|eslint-disable|\|\|\s*(true\b|:)|\bset\s+\+e\b|"
                          r"\bexcept\b[^:\n]*:\s*(pass|\.\.\.)\s*$|\berror\s*=\s*function\s*\([^)]*\)\s*(NULL|NA\b|\{\s*\})|"
                          # unless a later line, before the next capture and outside a comment or a string, reads its _rc (#239)
                          r"\bcap(t|tu|tur|ture)?\s+(noi(sily)?\s+)?(assert|confirm)\b(?!.*\n("
                          r"(?![ \t]*((qui|noi)\w*\s+)*cap(t|tu|tur|ture)?\b).*\n)*?"
                          r"(?![ \t]*(((qui|noi)\w*\s+)*cap(t|tu|tur|ture)?\b|\*|//))"
                          r'([^"/\n]|/(?![/*])|"[^"\n]*"|/\*.*?\*/)*\b_rc\b)', False, True),
)
# A line that is only a comment holds no test, assertion or skip: # in R, Python and the shell, * and // in Stata.
COMMENT = r"^[ \t]*(#|//|\*).*$"
# What git compares with before a repository's first commit: the empty tree.
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
# What repro looks for in the files of a change (P3, #229): per rule, the files it reads, the part of a file
# (code, or the prose of a report), a pattern, a pattern that clears every line from its own down, and the
# code that would replace what it finds. Which finding stands, and which is a line to judge, is the lens's.
# A seed with no value seeds from the clock, and a seed given to one call seeds that line alone (review of #229).
R_CODE, PY_CODE, STATA = (".r", ".rmd", ".qmd"), (".py", ".ipynb"), (".do", ".ado")
CODE_FILES = R_CODE + PY_CODE + STATA + (".sh", ".ps1", ".yml", ".yaml")
DETERMINISM = (
    ("unseeded", R_CODE, "code", r"^(?!.*\b(with_seed\s*\(|future\.seed\s*=|seed\s*=\s*(TRUE|\d))).*\b(sample(\.int|_n|"
     r"_frac)?|slice_sample|r(unif|norm|lnorm|binom|nbinom|pois|exp|gamma|beta|t|chisq|cauchy|logis|weibull|geom|hyper|"
     r"multinom)|rmvnorm|mvrnorm|boot|bootstraps|initial_split|vfold_cv|kmeans)\s*\(",
     r"\bset\.seed\s*\(\s*(?!NULL\b)[^)\s]|\blocal_seed\s*\(", "set.seed(<a seed>) above the first draw, with the seed "
     "in the work report"),
    ("unseeded", PY_CODE, "code", r"^(?!.*\brandom_state\s*=\s*(?!None\b)\w).*(\brandom\.(?!seed\b)\w+\s*\(|(?<![\w.])"
     r"default_rng\s*\(|\.rvs\s*\(|\btrain_test_split\s*\()", r"\.seed\s*\(\s*(?!None\b)[^)\s]|"
     r"default_rng\s*\(\s*(?!None\b)\w|\bRandom\s*\(\s*(?!None\b)\w", "rng = numpy.random.default_rng(<a seed>) and "
     "each draw from rng, or random.seed(<a seed>) above the first draw, with the seed in the work report"),
    ("unseeded", PY_CODE, "code", r"^(?!.*\b(random_state|seed)\s*=\s*(?!None\b)\w).*(?<!random)\.sample\s*\(",  # polars, R114
     r"\bset_random_seed\s*\(\s*(?!None\b)[^)\s]", "seed=<a seed> (random_state= in pandas) on each draw, "
     "such as df.sample(n=100, seed=<a seed>), or pl.set_random_seed(<a seed>) above the first draw, "
     "with the seed in the work report"),
    ("unseeded", STATA, "code", r"^(?!.*\bseed\s*\(\s*\d)(\s*((qui\w*|noi\w*|cap\w*)\s+|by\w*\b[^:]*:\s*)*(sample|bsample|"
     r"bootstrap|simulate|permute)\b|.*\b(r(uniform(int)?|normal|beta|binomial|chi2|exponential|gamma|logistic|"
     r"nbinomial|poisson|t|weibull)|uniform)\s*\()", r"\bset\s+seed\b", "set seed <a seed> above the first draw, "
     "with the seed in the work report"),
    ("home-path", CODE_FILES, "code", r"(?<![\w.])(/Users/|/home/|[A-Za-z]:[\\/]{1,2}Users[\\/]{1,2})[^\s\"'/\\]|"
     r"[\"']~[/\\]", None, 'a path from the project root, such as here::here("data", "survey.csv") in R, or a path from '
     'the folder of the script in Python; for data that its rule keeps outside the project, a folder that each machine '
     'sets, such as Sys.getenv("SURVEY_DIR")'),
    ("clock", CODE_FILES, "code", r"\bSys\.(time|Date)\s*\(|\b(datetime|date)\.(now|today|utcnow)\s*\(|"
     r"\btime\.time\s*\(|\bc\(current_(date|time)\)|\$S_(DATE|TIME)\b", None,
     "the date passed in as an input, and no clock in an output that is compared"),
    ("network", CODE_FILES, "code", r"https?://", None,
     "a copy of the download saved in the project and read from there, with its date and source in the data register"),
    ("unsorted", PY_CODE, "code", r"^(?!.*\bsorted\().*(\bos\.(listdir|scandir|walk)|\.(i?glob|rglob|iterdir))\s*\(", None,
     "sorted() around the listing"),
    ("typed-number", (".rmd", ".qmd"), "prose", r"(?<![\w.,])(\d+\.\d+|\d{1,3}(,\d{3})+)(?!\.?\d|\w)|\b\d+(\.\d+)?\s?%",
     None, "inline code that reads the number from the output, such as `r round(<the object>, 3)`"),
)
# A language the project holds needs a lockfile at its root; a do-file needs its version command.
LOCKFILES = ((R_CODE, ("renv.lock",), "renv::init() and renv::snapshot(), with renv.lock committed"),
             (PY_CODE, ("uv.lock", "poetry.lock", "Pipfile.lock", "pylock.toml", "pdm.lock", "pixi.lock", "conda-lock.yml",
                        "requirements.txt", "environment.yml"), "uv init --bare, uv add <each package the code imports> "
              "and uv lock, with pyproject.toml and uv.lock committed; or each package pinned with == in requirements.txt"))
STATA_PIN = "version <the Stata version, such as 18> as the first command of the do-file"
# What the two runs of repro can show of an output, each with the code that would replace it.
RUN_FIXES = {
    "no-run": "one command on one line under Run in .cg-docs/verification.md that makes every output from the inputs, "
              'such as Rscript run.R or Rscript -e "targets::tar_make()"',
    "run-failed": "a Run command that runs to its end from the project root on this machine",
    "missing": "the path of the output in the outputs map, or the step of the Run command that writes it",
    "not-written": "the step of the Run command that writes this output from the inputs; for a pipeline that keeps a "
                   "cache, a Run command that rebuilds every output, such as make -B",
    "once": "a Run command that writes every output on each run, so that the second run is a rerun; for a pipeline "
            "that keeps a cache, one that rebuilds every output, such as make -B",
    "differs": "one seed above the first draw, an order set before each write, such as arrange() or sort_values(), "
               "and no clock in the output",
    "changed": "the output as the Run command writes it, with nothing typed or edited in it afterwards",
    "unmapped": "a row of the outputs map for each output the runs wrote, and a temporary folder outside the project "
                "for the rest",
}
REPRO_RULES = tuple(dict.fromkeys([rule for rule, *_ in DETERMINISM] + ["unpinned", *RUN_FIXES]))
# What a verifier's rerun of the checks finds of P4 (#230): per rule, where it looks (a check's command, a line of the
# work report, a row of the outputs map), a pattern, and the change that would replace what it finds. Which finding
# stands is the lens's to say. A check that cannot fail: its exit code is set by what follows it, or by a default.
# A claim is a line of the work report with a word of success or of validation that no negation stands just before.
SUCCESS = (r"(verified|validated|pass(es|ed)?|green|ok|succeed(s|ed)?|holds|confirmed|match(es|ed)?|agree(s|d)?|"
           r"reproduc(es|ed))")
CLAIM = rf"^(?!.*\b(not|no|never|cannot|\w+n['’]t|fail(s|ed)?\s+to)\W+(\w+\W+){{0,3}}?{SUCCESS}\b).*\b{SUCCESS}\b"
VERIFY = (
    ("cannot-fail", "command", r"\|\|\s*(true|:|exit\s+0|echo)\b|;\s*(true|:|exit\s+0|echo\b[^|;&]*)\s*$|^\s*(true|:|"
     r"exit\s+0|echo\b[^|;&]*)\s*$|(?<![|>])\|(?![|>])\s*(tee|head|tail|cat|sort|uniq|wc|cut|tr|column|more)\b[^|;&]*$|"
     r"--exit-zero\b|\bpython[\d.]*\s+-O|\bdevtools::test\s*\((?![^)]*stop_on_failure\s*=\s*T)|\bstop_on_failure\s*="
     r"\s*F|\brcmdcheck\s*\((?![^)]*error_on)|\b(testthat::)?test_file\s*\((?![^)]*stop_on_failure\s*=\s*T)|\btry\s*\("
     r"|\btryCatch\s*\((?!.*\b(stop|quit|q)\s*\()", "a command whose exit code is the check's own: nothing after it that "
     "sets the exit code, such as || true, ; echo or a pipe; devtools::test(stop_on_failure = TRUE) and "
     'rcmdcheck::rcmdcheck(error_on = "warning") in R; no --exit-zero and no python -O'),
    ("proxy", "command", r"^\s*(test\s+-[edfs]|\[\s+-[edfs]|ls|stat|cat|head|wc|Test-Path)\b(?!.*(&&|;))|^\s*(grep|"
     r"findstr|Select-String)\b.*(\.([Rr]|py|do|ado|[Rq]md)\b|\btests?/|\btestthat/)|^\s*python[\d.]*\s+-c\s+[\"']\s*(import|"
     r"from)\s+[\w., ]+(\s+import\s+[\w., *]+)?\s*;?\s*[\"']\s*$|^\s*Rscript\s+-e\s+[\"']\s*((devtools|pkgload)::load_all|"
     r"library|require(Namespace)?|source)\s*\([^;]*\)\s*;?\s*[\"']\s*$|\b(file|dir)\.exists\s*\(|"
     r"\bos\.path\.(exists|isfile|isdir)\s*\(|\.(exists|is_file)\s*\(\s*\)|\b(py_compile|compileall)\b|\bR\s+CMD\s+"
     r"(build|INSTALL)\b|--(version|collect-only|no-tests)\b", "a check on the value of the real output, against an "
     "expected value from a source independent of the code, at the tolerance the plan sets"),
    ("unrecorded", "report", CLAIM, "the run of that check through evidence, or the claim taken out of the work report"),
    ("unbacked", "report", CLAIM, "the check of the plan that compares it, run through evidence, or the record of its run "
     "named in the line; or the claim taken out of the work report"),
    ("no-validation", "profile", "", "a reference value, a cross-check in a second software, or the expectation the "
     "human stated before the run, named in the outputs map and held by a check of the plan"),
    ("not-run", "run", "", "the check run through evidence on the files as they now are, before the work is called done"),
    ("fails", "run", "", "the fix in the code, at the first place where things go wrong, and the check run through "
     "evidence again; never a change to the check"),
)
VERIFY_RULES = tuple(rule for rule, *_ in VERIFY)
# What cg.py scope finds of P6 in a change (#231), each rule with the change that would replace what it finds; which
# finding stands is the lens's to say. A function and its arguments are read from a definition on one line, Python or R.
SCOPE = {
    "reformat": "the file put back as the commit the work began on holds it: a change of layout alone is no part of the task",
    "no-caller": "the function taken out, since no line of the project outside its tests calls it",
    "one-caller": "the body of the function written where its one caller is, unless its name tells a reader what they need",
    "unused-argument": "the argument taken out of the function, and out of every call that passes it",
}
DEFINES = r"^([ \t]*)(?:def\s+(\w+)\s*\(([^)]*)\)|([\w.]+)\s*(?:<-|=)\s*function\s*\(([^)]*)\))"
# What cg.py claims finds (#231): of P7 in the work report, and of P1 in the plan, each rule with its principle and the
# change that would replace what it finds. The verifier of each principle accounts for its rules. A file is named by a
# name with a suffix, after a folder or not, with a line or a range after a colon.
CLAIMS = {
    "no-such-file": ("P7", "the path of the file or of the record as the project holds it, and its line; or the claim "
                           "taken out"),
    "unchanged": ("P7", "the row taken out of the Changed table, since the change left that file as it was"),
    "unpointed": ("P7", "a pointer to what shows it, a check of the plan, the record of a run or a file and its line; "
                        "or the label inferred, with the reasoning, or guess"),
    "undefined": ("P7", "the name the project or its package defines, with the page of the package's documentation "
                        "that names it; or the claim taken out"),
    "unmatched": ("P7", "the number as the output holds it, read from the output by code, such as inline code in a "
                        "report; or the claim taken out"),
    "not-built": ("P1", "the file built as the plan names it; or an amendment the human approves that takes it out"),
}
FILE_NAME = (r"(?<![\w/.\-])((?:\.?[\w\-]+/)*[\w.\-]*[\w\-]\.(?:py|r|rmd|qmd|do|ado|csv|tsv|json|jsonl|md|txt|rds|rda|"
             r"dta|parquet|xlsx?|sav|ya?ml|toml|lock|sh|tex|html|pdf|png|svg))(?::(\d+)(?:-(\d+))?)?(?![\w/\-])")
TYPED = r"(?<![\w.,])([-−]?\d+(?:\.\d+)?\s?%|[-−]?\d+\.\d+)(?![\w.]*\d)"  # a share in % or a decimal, signed (#274)
MEASURED = r"(^[\s>*-]*|\(|\|\s*)\**measured\**\s*[:,)|]"  # the label of a claim (P7), and no verb
# The stages a principle file may name under `stages`, each with the type of artifact its verifiers
# look at. Which verifiers run at a stage is the principle files' to say, and no list here (#228).
STAGES = {"plan": "plan", "review": "work-report", "sign-off": "work-report", "compound": "solution"}
VERDICTS = ("PASS", "FLAG", "INCONCLUSIVE", "NOT-APPLICABLE")
REVIEWS = {"independent": "independent review", "self-review": "self-review"}
# A finding gives its priority, P0 to P3, in brackets with its fix, as verifier.md's block writes it: (P1; fix: ...).
# The bracket its fix follows comes first, so a fix that cites a principle, "(P3)", leaves it (review of #232).
PRIORITY = r"\(\s*(P[0-3])\b"
# What the human may decide on a finding of the review (#232), in English and in Spanish, and the word for every finding
# that waits. A principle file says `axis: contract` when its findings are on the contract; any other is a standard.
# The coordinator's own two (OWN, #271): amend, for a fix that needs a change to the plan's slices or checks, and
# dispute, for a finding it holds wrong, with a pointer (POINTER): name:line, where the name holds a letter and ends in
# no dot (R/a.R:12, Makefile:12); a URL anchor (#L12); a commit of 7 to 40 hex characters, with a digit and a letter;
# or another finding of the review (F5). Code checks the pointer's form, not that it is right.
DECIDE = {"fix": "fix", "arreglar": "fix", "corregir": "fix", "accept": "accept", "aceptar": "accept", "drop": "drop",
          "descartar": "drop", "amend": "amend", "dispute": "dispute"}
OWN, POINTER = ("amend", "dispute"), r"[\w./-]*[a-z][\w./-]*(?<!\.):\d+\b|#L\d+\b|\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b"
EVERY = ("all", "todos", "todas")
# A reason to accept that opens on one of these is a condition, and accepts nothing yet (review of #232).
CONDITION = r"(?:only |solo )?(?:if|unless|provided|as long as|when|until|once|si|salvo|a menos|siempre que|cuando|hasta)\b"
# Which playbook each phase opens: setup until .cg-docs/config.json exists, then quick work for a request. The human's
# words open any other through the guide (--playbook); a bare /cg opens status, which recommends the line to type, so
# the state routes through the human (#237). Understand only reads and explains, so it opens before setup too.
PHASE_PLAYBOOK, BEFORE_SETUP = {"setup": "playbooks/setup.md", "ready": "playbooks/quick.md"}, ("setup", "understand")
QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"(?:\s+#.*)?|\'((?:[^\']|\'\')*)\'(?:\s+#.*)?')  # YAML's escapes: \" and ''


# ---------------------------------------------------------------- helpers

def link_problem(path: Path, root: Path, rules=None, fail=False):
    """None, or why no write goes through path, a symbolic link: only into a file, or a new one in a folder that
    exists, inside root and not in .git, with no data by suffix or data rule (#283). With fail, it raises the reason."""
    target, top = Path(os.path.realpath(path)), Path(os.path.realpath(root))
    rel = target.relative_to(top).as_posix() if top in target.parents else ""  # or root in another case: refused (N4)
    if not path.is_symlink() or rel and fold(rel.split("/")[0]) != ".git" and (target.is_file() or not target.exists()
            and target.parent.is_dir()) and not (target.name.lower().endswith(DATA_SUFFIXES) or covers(
                data_rules(root) if rules is None else rules, rel)):
        return None
    problem = (f"{path.relative_to(root).as_posix()} is a symbolic link to {target}: cg.py writes through a link only "
               "into a project file with no data, and writes nothing: point it at one, or put a file in its place")
    if fail:
        raise PermissionError(problem)  # main() says it as a refusal
    return problem


def write_atomic(path: Path, text: str, root=None) -> None:
    """Write text through a temporary file in its folder; a file keeps its mode, a link stays as link_problem says."""
    link_problem(path, root or path.parent, fail=True)
    path = path.resolve() if path.is_symlink() else path
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        mask = os.umask(0o22)  # read by setting it, as Python has no other way; no thread runs beside this
        os.umask(mask)
        os.chmod(tmp, path.stat().st_mode & 0o7777 if path.exists() else 0o666 & ~mask)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def append_line(path: Path, line: str, root: Path) -> None:
    """Add one line at the end of a file. On POSIX an append is one step. On Windows it moves to the end
    and then writes, so two writers of one instant can land at one place, and one line is lost after its
    writer looked (CI, review of #228): there writers take turns, by a lock on one byte far past the end,
    which no reader touches. Closing the file lets the lock go in any case. A symbolic link as write_atomic (#283)."""
    link_problem(path, root, fail=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, lock = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_BINARY", 0)), None
    try:
        if os.name == "nt":
            import msvcrt
            lock = msvcrt
            os.lseek(fd, 1 << 40, os.SEEK_SET)
            lock.locking(fd, lock.LK_LOCK, 1)  # tries again each second, ten times, then raises OSError
        os.write(fd, line.encode("utf-8"))
        if lock:
            os.lseek(fd, 1 << 40, os.SEEK_SET)
            lock.locking(fd, lock.LK_UNLCK, 1)
    finally:
        os.close(fd)


def parse_version(text):
    """'2.0.0.9000' -> (2, 0, 0, 9000). Raises ValueError on anything else."""
    if not isinstance(text, str) or not re.fullmatch(r"\d+(\.\d+)*", text):
        raise ValueError(f"not a version: {text!r}")
    return tuple(int(part) for part in text.split("."))


def say(lines, word="refused") -> int:
    """Print each line behind the word that says what it is. Returns the exit code of a refusal."""
    for line in lines:
        print(f"{word}: {line}")
    return 1


def write_record(project: Path, path: Path, record: dict) -> str:
    """Write one record as its own file. Returns its path from the project root."""
    write_atomic(path, json.dumps(record, indent=2, ensure_ascii=False) + "\n", project)
    return path.relative_to(project).as_posix()


def git(project: Path, *args, encoding=""):
    """What a git command prints in a folder, or None when it fails or git is not installed: trimmed, each line end
    read as a line feed; with -z, whose names may start with a space, or with an encoding, as git prints it (check-push,
    #281). These commands only read, so none takes the index lock."""
    if shutil.which("git") is None:
        return None
    done = subprocess.run(["git", "--no-optional-locks", "-c", "core.quotepath=off", "-C", str(project), *args],
                          capture_output=True)
    out = done.stdout.decode(encoding or "utf-8", "replace")
    return None if done.returncode else out if encoding or "-z" in args else out.replace("\r\n", "\n").replace("\r", "\n").strip()


def article(kind: str) -> str:
    """'a plan', 'an intent': a type with its article, for a message."""
    return f"{'an' if kind[0] in 'aeiou' else 'a'} {kind}"


def version_lt(a: str, b: str) -> bool:
    va, vb = parse_version(a), parse_version(b)
    width = max(len(va), len(vb))
    return va + (0,) * (width - len(va)) < vb + (0,) * (width - len(vb))


def read_value(value: str):
    """One frontmatter value: text, or a list for a one-line list such as [a, "b, c"]; a bad quote, as typed (#283)."""
    quoted = QUOTED.fullmatch(value)
    if quoted:  # a quoted value ends at its closing quote; a '#' inside it is text
        return re.sub(r'\\(["\\])', r"\1", quoted.group(1)) if quoted.group(2) is None else quoted.group(2).replace(
            "''", "'")
    if value.startswith(("'", '"')):
        return value
    value = re.sub(r"\s+#.*$", "", value).strip()
    if value.startswith("[") and value.endswith("]"):
        items = re.findall(r'\s*(?:"((?:[^"\\]|\\.)*)"|\'((?:[^\']|\'\')*)\')\s*(?:,|$)|([^,]+)', value[1:-1])
        return [item for item in ((a or b.replace("''", "'") or c).strip() for a, b, c in items) if item]
    return value


def read_frontmatter(text: str):
    """Return (fields, body, problems) for the text of a Markdown file.

    fields maps each top-level key to text, or to a list for a one-line list.
    That is all schema 2 allows. Version 1 files also hold nested blocks: each
    is read as the list of its lines, so nothing is dropped, and is named in
    problems. Only a schema 2 artifact is failed for its problems.

    A byte order mark is no part of the text. A frontmatter that is never
    closed is read up to its first blank line, so a file that says `schema: 2`
    is still held to schema 2 (#224, review finding 4).
    """
    lines = text.removeprefix("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, ["no frontmatter: the first line is not ---"]
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
    fields, problems, key, nested = {}, [], None, set()
    if end is None:
        problems.append("the frontmatter is not closed by a --- line")
        end = next((i for i, line in enumerate(lines[1:], 1) if not line.strip()), len(lines))
    for number, line in enumerate(lines[1:end], 2):
        match = re.match(r"([A-Za-z][\w-]*):\s*(.*)$", line)
        if match:
            key, value = match.group(1), match.group(2).strip()
            if key in fields:
                problems.append(f"line {number}: the key '{key}' appears twice")
            if value.startswith("{"):
                problems.append(f"line {number}: '{key}' holds a map; a value is text or a one-line list")
            if value.startswith(("'", '"')) and not QUOTED.fullmatch(value):
                problems.append(f"line {number}: the quote of '{key}' does not close at the end of its value, which "
                                "YAML refuses; write ' as '' inside single quotes, \" as \\\" inside double")
            fields[key] = read_value(value)
        elif key is not None and line.strip() and line[0] in " \t-":
            if key not in nested:
                nested.add(key)
                problems.append(f"line {number}: '{key}' holds a nested block; a value is text or a one-line list")
                held = fields[key]
                fields[key] = held if isinstance(held, list) else [] if held in ("", "|", ">", "|-", ">-") else [held]
            fields[key].append(re.sub(r"^-\s+", "", line.strip()))
        elif line.strip() and not line.lstrip().startswith("#"):
            problems.append(f"line {number}: not a 'key: value' line")
    return fields, "\n".join(lines[end + 1:]), problems


def tree_digest(folder: Path) -> str:
    """A digest of every file name and content under folder, in sorted order."""
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        digest.update(path.relative_to(folder).as_posix().encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def home() -> Path:
    return Path.home()


# ---------------------------------------------------------------- packs

def pack_roots():
    """Folders to look in for pack lead skills, per ADR 0003.

    Installed: the folders beside the cg skill. In the hub: every pack folder.
    """
    parent = CG_DIR.parent
    if parent.name == "core" and parent.parent.name == "packs":
        return sorted(p for p in parent.parent.iterdir() if p.is_dir())
    return [parent]


def read_pack(manifest: Path):
    """Return (data, problems) for one pack.json."""
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return None, [f"{manifest}: unreadable ({error})"]
    if not isinstance(data, dict):
        return None, [f"{manifest}: not a JSON object"]
    problems = []
    missing = [k for k in PACK_KEYS if k not in data]
    extra = sorted(set(data) - set(PACK_KEYS))
    if missing:
        problems.append(f"{manifest}: missing keys {', '.join(missing)}")
    if extra:
        problems.append(f"{manifest}: keys outside the contract {', '.join(extra)}")
    for key in ("version", "requires-core"):
        try:
            parse_version(data.get(key))
        except ValueError as error:
            problems.append(f"{manifest}: {key}: {error}")
    return data, problems


def discover_packs():
    """Return (packs, problems). packs: list of dicts sorted by name."""
    packs, problems = [], []
    for root in pack_roots():
        for manifest in sorted(root.glob("*/pack.json")):
            data, found = read_pack(manifest)
            problems += found
            if data is None:
                continue
            packs.append({
                "name": data.get("name"),
                "version": data.get("version"),
                "requires-core": data.get("requires-core"),
                "skills": list(data.get("skills") or []),
                "lenses": len(data.get("lenses") or []),
                "tracks": [t.get("track") for t in data.get("tracks") or [] if isinstance(t, dict)],
                "lead": manifest.parent.name,
                "path": str(manifest.parent),
            })
    packs.sort(key=lambda p: str(p["name"]))
    names = [p["name"] for p in packs]
    for name in sorted({n for n in names if names.count(n) > 1}):
        problems.append(f"pack '{name}' is installed more than once")
    core = next((p for p in packs if p["name"] == "core"), None)
    if core is None:
        problems.append("the core pack was not found beside the cg skill")
    else:
        for pack in packs:
            try:
                if version_lt(core["version"], pack["requires-core"]):
                    problems.append(f"pack '{pack['name']}' needs core {pack['requires-core']}, "
                                    f"installed core is {core['version']}")
            except ValueError:
                pass
    return packs, problems


def cmd_packs(args) -> int:
    packs, problems = discover_packs()
    if args.json:
        print(json.dumps({"packs": packs, "problems": problems}, indent=2, sort_keys=True))
        return 1 if problems else 0
    for p in packs:
        print(f"{p['name']} {p['version']} (needs core {p['requires-core']}): "
              f"skills {', '.join(p['skills']) or '-'}; lenses {p['lenses']}; "
              f"tracks {', '.join(map(str, p['tracks'])) or '-'}")
    for line in problems:
        print(f"PROBLEM {line}")
    return 1 if problems else 0


# ---------------------------------------------------------------- status

def git_facts(project: Path) -> dict:
    if shutil.which("git") is None:
        return {"git": "not found"}
    if git(project, "rev-parse", "--is-inside-work-tree") != "true":
        return {"git": "not a repository"}
    # symbolic-ref names the branch before the first commit too; detached HEAD has none.
    branch = git(project, "symbolic-ref", "--short", "-q", "HEAD") or "HEAD (detached)"
    facts = {"git": "repository", "branch": branch}
    if git(project, "rev-parse", "--verify", "-q", "HEAD") is None:
        facts["commits"] = "none"
    changed = git(project, "status", "--porcelain")
    facts["changed-files"] = len(changed.splitlines()) if changed else 0
    return facts


def read_artifact(path: Path, kind: str, project: Path) -> dict:
    """One artifact as status and validate see it, whichever schema wrote it.

    This is the version 1 reader too. A file with no `schema` key is version 1:
    its type is its folder's, its status is read through V1_STATES, and nothing
    in it is an error, so a version 1 folder needs no conversion.
    """
    try:
        raw = path.read_bytes()
    except OSError:
        raw = b""
    try:
        text, encoding = raw.decode("utf-8"), []
    except UnicodeDecodeError:  # read it all the same, so a schema 2 file is still checked (#224)
        text, encoding = raw.decode("utf-8", errors="replace"), ["the file is not UTF-8; save it as UTF-8"]
    fields, body, problems = read_frontmatter(text)
    problems = encoding + problems
    schema = str(fields["schema"]) if "schema" in fields else "1"
    status = fields.get("status", "")
    status = status.lower() if isinstance(status, str) else ""
    # A schema 2 status that nobody defined stays in view until validate's message is acted on.
    state = (V1_STATES.get(status, "closed") if schema == "1"
             else ARTIFACTS[kind]["statuses"].get(status, "open"))
    title = fields.get("title", "")
    if kind == "work-report" and isinstance(fields.get("plan"), str):
        fields["plan"] = link_path(project, fields["plan"])
    return {"project": project, "type": kind, "schema": schema, "path": path.relative_to(project).as_posix(), "name": path.name,
            "status": status, "state": state, "title": title if isinstance(title, str) else "",
            "fields": fields, "body": body, "problems": problems}


def artifacts(project: Path):
    """Every artifact of the project, newest file name first.

    Folders inside an artifact folder are read too: version 1 keeps its solutions by category.
    """
    docs = project / ".cg-docs"
    found = [read_artifact(path, kind, project) for kind, folder in sorted(ARTIFACT_FOLDERS.items())
             for path in sorted((docs / folder).rglob("*.md"))]
    # Dated names (YYYY-MM-DD-...) first, newest first; undated names after them.
    found.sort(key=lambda a: (bool(re.match(r"\d{4}-\d{2}-\d{2}-", a["name"])), a["name"], a["path"]),
               reverse=True)
    return found


def read_config(project: Path):
    """Return (config or None, problems). A key of the wrong shape is dropped and named."""
    path = project / ".cg-docs" / "config.json"
    if not path.is_file():
        return None, []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("not a JSON object")
    except (OSError, ValueError) as error:
        return {}, [f".cg-docs/config.json is unreadable ({error})"]
    problems = []
    packs = data.get("packs", [])
    if not isinstance(packs, list) or not all(isinstance(n, str) for n in packs):
        problems.append('.cg-docs/config.json packs must be a list of pack names, such as ["core", "lang-r"]')
        data = {**data, "packs": []}
    if "requires-core" in data and not isinstance(data["requires-core"], str):
        problems.append('.cg-docs/config.json requires-core must be a version in quotes, such as "2.0.0"')
        data = {k: v for k, v in data.items() if k != "requires-core"}
    return data, problems


def read_settings(config):
    """Flatten config['settings'] to sorted 'pack.key=value' lines (ADR 0003, rule 7)."""
    settings = (config or {}).get("settings", {})
    lines, problems = [], []
    if not isinstance(settings, dict):
        return [], [".cg-docs/config.json settings must be an object keyed by pack name"]
    for pack, values in sorted(settings.items()):
        if not isinstance(values, dict) or not all(isinstance(v, str) for v in values.values()):
            problems.append(f".cg-docs/config.json settings.{pack} must map names to text values")
            continue
        lines += [f"{pack}.{key}={value}" for key, value in sorted(values.items())]
    return lines, problems


# The data rules that tier reads (#223, #224), with the shape each must have.
RULE_KEYS = {"data": "map file paths to a classification level",
             "approved-tools": "map coding agent names to a classification level"}


def rule_problems(config, project: Path):
    """Shape problems in the data rules of a config, worded as stops; two rules for one path in two spellings too."""
    problems = []
    for key, shape in RULE_KEYS.items():
        value = (config or {}).get(key, {})
        if not isinstance(value, dict) or not all(isinstance(v, str) for v in value.values()):
            problems.append(f".cg-docs/config.json {key} must {shape}, as text")
    levels = (config or {}).get("classification-levels", [])
    if not isinstance(levels, list) or not all(isinstance(v, str) for v in levels):
        problems.append('.cg-docs/config.json classification-levels must be a list of level names, '
                        'from public to most restricted, such as ["Public", "Internal"]')
    data, twins = (config or {}).get("data"), {}
    for key in data if isinstance(data, dict) else []:  # macOS and Windows read both as one file (#277)
        twins.setdefault(fold(data_path(project, key)), []).append(key)
    return problems + [f".cg-docs/config.json data names one path more than once, as {' and '.join(keys)}; keep one"
                       for keys in twins.values() if len(keys) > 1]


def rule_lines(config, key):
    """config[key] as sorted 'name=level' lines, or [] when its shape is wrong."""
    value = (config or {}).get(key, {})
    if not isinstance(value, dict):
        return []
    return [f"{name}={level}" for name, level in sorted(value.items()) if isinstance(level, str)]


def playbooks():
    """The names of the installed playbooks."""
    return sorted(path.stem for path in (CG_DIR / "playbooks").glob("*.md"))


def compute_status(project: Path, guide: bool = False, asked=None) -> dict:
    packs, pack_problems = discover_packs()
    core = next((p for p in packs if p["name"] == "core"), None)
    config, stops = read_config(project)
    stops = list(stops) + pack_problems
    installed = {p["name"] for p in packs}
    expected = sorted(set((config or {}).get("packs") or []))
    missing = [name for name in expected if name not in installed]
    needs = (config or {}).get("requires-core")
    if needs and core:
        try:
            if version_lt(core["version"], needs):
                stops.append(f"this project needs core {needs}, installed core is {core['version']}")
        except ValueError as error:
            stops.append(f".cg-docs/config.json requires-core: {error}")
    settings, problems = read_settings(config)
    stops += problems
    stops += rule_problems(config, project)
    found = artifacts(project)
    open_ones = [a for a in found if a["state"] != "closed"]
    plans = [a for a in found if a["type"] == "plan" and a["status"] != "dropped"]
    planned = {path for plan in plans for path in plan_intents(plan)}
    dated_lines = [line for plan in plans for line in amendments(plan["body"])]
    planned.update(a["path"] for a in found if a["type"] == "intent"
                   and any(a["path"] in line for line in dated_lines))
    waiting = [f"{a['path']} (status {a['status']})" for a in open_ones if a["state"] == "waiting"]
    waiting += [f"{a['path']} (status {a['status']}, not approved as it now reads)" for a in found
                if a["schema"] == SCHEMA and a["status"] in APPROVED.get(a["type"], ((), "", ()))[2]
                and not is_approved(project, a) and not (a["type"] == "solution" and artifact_problems(  # #237, R6, N2:
                    project, a, approving=True)[0] + unheard(project, a))]  # a lesson approve would refuse waits on compound
    waiting += [f"{a['path']} ({why})" for a in found if a["type"] == "plan" and (why := intent_moved(project, a))]
    for a in (a for a in open_ones if a["type"] == "work-report" and a["schema"] == SCHEMA):
        held = tier_of(project, a)
        if held and held[1].get("stop") and not held[3]:
            waiting.append(f"{a['path']} (stops for the human's yes: {'; '.join(held[1]['stop'])})")
    for a in (a for a in found if a["type"] == "work-report" and a["schema"] == SCHEMA and a["status"] != "dropped"):
        final = final_of(project, a)
        if final and final["written"] and not final["stale"] and (
                not final["confirmed"] or any(x["answer"] is None for x in final["actions"])):
            waiting.append(f"{a['path']} (its final report waits for the human's one reply; approve records it)")
        plan = final and final["confirmed"] and a["status"] == "completed" and plan_of(project, a)
        if plan and plan["status"] == "in-progress" and amended_by(project, a, final, plan):  # #237, R1
            waiting.append(f"{plan['path']} (a proposed amendment of {a['path']} waits for the human's yes through "
                           f"/cg plan)")
    for a in (a for a in found if a["type"] == "work-report" and a["schema"] == SCHEMA and a["status"] != "dropped"
              and verdicts(project, a)[1]):  # the human ended dropped work: nothing of it waits (review of #232)
        unheard_ones, listed = review_of(project, a)  # a review whose every verifier spoke waits for /cg review (#232; G12)
        left = [f["id"] for f in listed if not f["decision"]]  # which the coordinator decides (#271; review of #237, R2)
        if left and not unheard_ones:
            waiting.append(f"{a['path']} (the coordinator decides on {len(left)} findings of its review, as the review "
                           f"playbook says; route lists them)")
    waiting += [f"{a['path']} (its verifiers have spoken: the human keeps the lesson with a plain yes, which approve "
                f"records)" for a in found if a["type"] == "solution" and a["schema"] == SCHEMA and a["status"] == "draft"
                and not artifact_problems(project, a, approving=True)[0] + unheard(project, a)]  # #237
    phase = "setup" if config is None else "ready"
    # The work playbook needs a plan to work on; with none, a request for a change is quick work (gate rerun 22).
    # A plan approved and changed since is one: the work playbook sends the human to /cg plan (review of #230).
    idle = asked == "work" and phase != "setup" and not any(a["type"] == "plan" and a["schema"] == SCHEMA and (
        a["status"] == "in-progress" or a["status"] == "approved" and approvals(project, a)) for a in found)
    # The playbook the human asked for by name, once the project is set up or when it opens before; else the phase's.
    playbook = PHASE_PLAYBOOK["ready"] if idle else f"playbooks/{asked}.md" if asked and (
        phase != "setup" or asked in BEFORE_SETUP) else PHASE_PLAYBOOK[phase]
    if stops:
        step = "stop and show the human the stops"
    elif guide and idle:
        step = (f"read {playbook}; no plan is approved as it now reads, so the work playbook has nothing to work on: "
                f"a request for a change is quick work, and /cg plan makes a plan when the human wants one")
    elif guide and asked and phase == "setup" and asked not in BEFORE_SETUP:
        step = f"read {playbook}; {asked} opens once setup is done"  # a bare /cg asks for status too (#237, R9)
    elif guide:
        step = f"read {playbook}"
    else:
        step = "the human types /cg to run the work through the guide"
    state = {
        "project": str(project),
        "core": core["version"] if core else None,
        "phase": phase,
        "reason": "no .cg-docs/config.json" if config is None else ".cg-docs/config.json found",
        "active": next((a["path"] for a in open_ones if a["type"] != "solution"), None),  # a lesson is no work (R7)
        "open-artifacts": len(open_ones),
        "waiting-on-human": waiting,
        # A decided intent is closed, so nothing above shows it: name each one no plan is built on yet.
        "ready-to-plan": [a["path"] for a in found if a["schema"] == SCHEMA and a["type"] == "intent"
                          and a["status"] == "decided" and is_approved(project, a) and a["path"] not in planned],
        "packs-expected": expected,
        "packs-missing": missing,
        "add-command": add_command(missing) if missing else None,
        "settings": settings,
        "data": rule_lines(config, "data"),
        "approved-tools": rule_lines(config, "approved-tools"),
        "data-decisions": [f"{r['reads'] or '.'} ({r['agent']}, {r['name']}, {r['time'][:10]})"
                           for r in data_decisions(project)],
        "stops": stops,
        "next": step,
        **git_facts(project),
    }
    if guide:
        state["playbook"] = str(CG_DIR / playbook)
    return state


def add_command(missing, windows=None) -> str:
    """The install.py line that adds the missing packs, from the install record if there is one.

    In PowerShell a line that starts with a quoted path needs '&' to run it.
    """
    try:
        hub = json.loads((home() / ".cg" / "installed.json").read_text(encoding="utf-8"))["hub"]
        script = f'"{Path(hub) / "install.py"}"'
    except (OSError, ValueError, KeyError, TypeError):
        script = "install.py"
    # The interpreter running this script, not a fixed command name, which Windows may lack (ADR 0001).
    packs = ",".join(missing)
    call = "& " if (os.name == "nt" if windows is None else windows) else ""
    return f'{call}"{sys.executable}" {script} --add {packs}'


def find_root(folder: Path) -> Path:
    """The nearest folder at or above folder that holds .cg-docs/, else its git root (#218)."""
    for candidate in (folder, *folder.parents):
        if (candidate / ".cg-docs").is_dir():
            return candidate
    top = git(folder, "rev-parse", "--show-toplevel")
    return Path(top).resolve() if top else folder


def project_from(arg):
    """The project root for --project, or None when the folder does not exist."""
    folder = Path(arg).resolve()
    if not folder.is_dir():
        print(f"no such folder: {folder}")
        return None
    return find_root(folder)


def cmd_status(args) -> int:
    project = project_from(args.project)
    if project is None:
        return 2
    if args.playbook and not args.guide:
        print("--playbook goes with --guide: only the guide opens a playbook")
        return 2
    if args.playbook and args.playbook not in playbooks():
        print(f"no playbook named '{args.playbook}'; the installed playbooks are: {', '.join(playbooks())}")
        return 2
    state = compute_status(project, guide=args.guide, asked=args.playbook)
    if args.json:
        print(json.dumps(state, indent=2, sort_keys=True))
        return 1 if state["stops"] else 0
    order = ["project", "core", "phase", "reason", "active", "open-artifacts", "waiting-on-human", "ready-to-plan",
             "packs-expected", "packs-missing", "add-command", "settings", "data", "approved-tools",
             "data-decisions", "git", "branch", "commits", "changed-files",
             "stops", "next", "playbook"]
    for key in order:
        if key not in state:
            continue
        value = state[key]
        if isinstance(value, list):
            value = "; ".join(value) if value else "none"
        print(f"{key}: {'none' if value is None else value}")
    return 1 if state["stops"] else 0


# ---------------------------------------------------------------- new

def slugify(title: str) -> str:
    folded = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii")  # Ñandú: nandu (#236)
    slug = re.sub(r"[^a-z0-9]+", "-", folded.lower()).strip("-")
    return slug[:60].rstrip("-") or "untitled"


def date_of(arg):
    """The date given, or today's, as YYYY-MM-DD; None, said, when it is no date."""
    date = arg or datetime.date.today().isoformat()
    try:
        return datetime.date.fromisoformat(date) and date
    except ValueError:
        print(f"not a date: {date} (use YYYY-MM-DD)")


def cmd_new(args) -> int:
    project = project_from(args.project)
    if project is None:
        return 2
    title = " ".join(args.title).strip()
    if not title:
        print("give a title: cg.py new TYPE TITLE...")
        return 2
    date = date_of(args.date)
    if date is None:
        return 2
    target = project / ".cg-docs" / ARTIFACT_FOLDERS[args.type] / f"{date}-{slugify(title)}.md"
    if target.exists():
        print(f"exists, not overwritten: {target.relative_to(project).as_posix()}")
        return 1
    intent = decided_intent(project, args.intent) if args.type == "plan" and args.intent else None
    if args.type == "plan":  # what a plan is built on, and what it must not push aside (#226)
        unfinished = [f"{a['path']} (status {a['status']})" for a in artifacts(project)
                      if a["type"] == "plan" and a["schema"] == SCHEMA and a["state"] != "closed"]
        if intent is None:
            print("refused: a plan is built on a decided intent; give its path with --intent. An intent is "
                  "decided by the human's recorded yes to its text. When no decided intent covers this work, "
                  "the human starts one with /cg brainstorm")
            return 1
        if unfinished and not args.other_work:
            print(f"refused: a plan is not finished: {'; '.join(unfinished)}\nThe same work goes on in that file: "
                  "a draft is edited, and an approved plan takes an amendment. When this is other work, ask the "
                  "human whether the new plan stands beside it, and after their yes add --other-work")
            return 1
    plan = None
    if args.type == "work-report" and args.plan:  # what holds the work to the plan (#227)
        plan = plan_of(project, {"fields": {"plan": args.plan}}, True)
        going = [a["path"] for a in artifacts(project) if a["type"] == "work-report" and a["state"] != "closed"
                 and plan and a["fields"].get("plan") == plan["path"]]
        if plan is None or going:
            print(f"refused: the work on this plan has a work report that is not finished: {going[0]}; continue in "
                  f"that file" if going else
                  "refused: work starts on a plan the human approved as it now reads; show them the plan, and "
                  "record their reply with approve. A change to an approved plan is an amendment")
            return 1
    template = CG_DIR / "templates" / f"{args.type}.md"
    safe_title = title.replace("\\", "\\\\").replace('"', '\\"')
    values = {"type": args.type, "title": safe_title, "heading": title, "date": date,
              "intent": intent["path"] if intent else "", "plan": plan["path"] if plan else "",
              "size": "standard" if plan else "quick"}
    # One pass, so a title that itself holds "{date}" is kept as written (#218).
    text = re.sub(r"\{(type|title|heading|date|intent|plan|size)\}", lambda m: values[m.group(1)],
                  template.read_text(encoding="utf-8"))
    if plan:  # on a plan the verdicts are in the conformance record, which says who gave each (#228)
        text = re.sub(r"^## Self-review\n.*?(?=^## )", "", text, flags=re.M | re.S)
    if track := (plan or intent or {"fields": {}})["fields"].get("track"):  # the work stays on its track (#294)
        text = text.replace("\nschema:", f"\ntrack: {track}\nschema:", 1)
    write_atomic(target, text, project)
    if plan and plan["status"] == "approved":
        set_front(project / plan["path"], {"status": "in-progress"}, project)
    print(f"created {target.relative_to(project).as_posix()}")
    if not track and args.type in ("intent", "plan", "work-report") and (  # agents forget it (#298, D724)
            tracks := [name for pack in discover_packs()[0] for name in pack["tracks"]]):
        print(f"track: none. If the human started this work with a track's command, such as /cr, write `track: <name>` "
              f"({', '.join(tracks)}) in its frontmatter now")
    return 0


def cmd_decide(args) -> int:
    """Write a decision record whole, or an out-of-scope record, under the human's name (P8, #236): a decision record
    only with a reason for each of the three conditions, as validate holds of any. No record is written over: a
    changed decision is a new record that supersedes the old one."""
    project, date = project_from(args.project), date_of(args.date)
    if project is None or date is None:
        return 2
    title, said = " ".join(" ".join(args.title).split()), {key: " ".join((value or "").split()) for key, value in vars(
        args).items() if key in ("decision", "hard_to_reverse", "surprising", "trade_off", "out_of_scope")}
    refused, name, _ = who(project)
    refused += [] if slugify(title) != "untitled" else ["give a title in Latin letters or digits: it names the file"]
    left = unfilled("decision", "\n".join([title, *said.values()]))  # validate would fail it (review F2, re-check R2)
    refused += [f"still holds a request in angle brackets, first: {left[0]}; write what it asks for"] if left else []
    at = artifact_at(project, args.supersedes) if args.supersedes else None
    try:
        old = read_artifact(at[0], at[1], project) if at else None
    except ValueError:  # in a folder linked from outside the project: none of its records (review F9)
        old = None
    if args.out_of_scope is not None:  # one file for each idea the human turned down, by its name (mattpocock's triage)
        refused += ["an out-of-scope record takes its reason alone"] if args.supersedes or any(
            said[key] for key in said if key != "out_of_scope") else []
        refused += [] if a_reason(said["out_of_scope"]) else ["--out-of-scope gives no reason of three words or more"]
        target = project / ".cg-docs" / "out-of-scope" / f"{slugify(title)}.md"
        text = (f"# {title}\n\nTurned down by {name} on {date}, so that it is not proposed again.\n\n"
                f"## Why this is out of scope\n\n{said['out_of_scope']}\n")
    else:
        refused += [] if not args.supersedes or old and old["type"] == "decision" and old["status"] == "accepted" and not old[
            "problems"] else [f"{args.supersedes} is not an accepted decision record of this project; a record is "
                              "superseded once"]
        refused += [] if a_reason(said["decision"]) else ["--decision gives no reason of three words or more"]
        target, quoted = project / ".cg-docs" / "decisions" / f"{date}-{slugify(title)}.md", [
            text.replace("\\", "\\\\").replace('"', '\\"') for text in (title, name, old["path"] if old else "")]
        body = (f"# {title}\n\n## Decision\n\n{said['decision']}\n\n## Why it is recorded\n\n" + "".join(
            f"- {label}: {said[key]}\n" for label, key in zip(WHY_RECORDED, ("hard_to_reverse", "surprising", "trade_off"))))
        refused += unreasoned(body)  # the rule validate holds every decision record to
        text = (f'---\ntype: decision\nschema: {SCHEMA}\ntitle: "{quoted[0]}"\ndate: {date}\nstatus: accepted\n'
                f'decided-by: "{quoted[1]}"\n' + (f'supersedes: "{quoted[2]}"\n' if old else "") + f"---\n\n{body}")
    where = target.relative_to(project).as_posix()
    refused += [f"exists, not overwritten: {where}"] if target.exists() else []
    if refused:
        return say(refused)
    write_atomic(target, text, project)
    if old:  # a refusal above leaves an out-of-scope record nothing to supersede
        set_front(project / old["path"], {"status": "superseded"}, project)
    print(f"created {where}" + (f"\nsuperseded {old['path']}" if old else ""))
    return 0


# ---------------------------------------------------------------- validate

def headings(body: str):
    """The level 2 and 3 headings of a body, outside fenced code."""
    found, fenced = [], False
    for line in body.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced and re.match(r"#{2,3} \S", line):
            found.append(" ".join(line.split()))
    return found


def table_rows(body: str, heading: str):
    """The rows of the table under a heading, as lists of cells, without the table's two header lines.

    A | inside backticks or after a backslash belongs to its cell, so a command may hold a pipe.
    Every table under the heading counts, a table under a deeper heading too, and each one
    drops its own two header lines (review of #225: a second round under `### Round 2`). Lines after a blank line
    that bring no header of their own go on with the table above: dropping two of them lost two outputs (#298, D727).
    """
    rows, table, level, above = [], [], 0, False
    for line in body.splitlines() + [""]:
        mark = re.match(r"(#{1,6}) ", line)
        if not (level and mark is None and line.lstrip().startswith("|")):
            header = len(table) > 1 and all(re.fullmatch(r":?-+:?", cell) for cell in table[1])
            rows, above, table = rows + (table if above and not header else table[2:]), not line.strip() and (above or bool(table)), []
        if mark and not (level and len(mark.group(1)) > level):
            level = len(mark.group(1)) if " ".join(line.split()) == heading else 0
        elif level and mark is None and line.lstrip().startswith("|"):
            cells, cell, code, escaped = [], "", False, False
            for char in line.strip():
                code = code != (char == "`")
                if char == "|" and not code and not escaped:
                    cells.append(cell.strip())
                    cell = ""
                else:
                    cell += char
                escaped = char == "\\" and not escaped
            table.append(cells[1:] + ([cell.strip()] if cell.strip() else []))
    return rows


def rows_of(body: str, heading: str, width: int, problems: list):
    """The rows of the table under a heading, each `width` cells wide. A row with more cells is
    named: a | outside backticks split a cell, and what followed it is out of view (review of #226)."""
    rows = [row for row in table_rows(body, heading) if row]
    problems += [f"the row {row[0]} under '{heading}' has {len(row)} cells and the table {width}; a | inside a "
                 f"cell goes in backticks" for row in rows if len(row) > width]
    return [(row + [""] * width)[:width] for row in rows]


def id_problems(ids, letter: str):
    """What is wrong with the IDs of one table: each is the letter and a number, and none appears twice."""
    return ([f"'{i}' is not an ID such as {letter}1" for i in ids if not re.fullmatch(letter + r"\d+", i)]
            + [f"the ID {i} appears twice" for i in sorted({i for i in ids if ids.count(i) > 1})])


def command_of(cell: str):
    """What a Command cell declares: its one text in backticks, with a \\| read as the table shows
    it. None when it holds no such text or more than one: code would run a file name or prose
    (gate rerun 17, review of #227)."""
    spans = [span.strip() for span in re.findall(r"`([^`]+)`", cell)]
    return spans[0].replace("\\|", "|") if len(spans) == 1 and spans[0] else None


def sha_of(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def shell(command: str, project):
    """Run a command line through the shell. On Windows through cmd /s /c, since without /s cmd keeps the outer quotes
    of a line such as `cmd /c ver` and runs `ver"` (the Windows test install, #263)."""
    if os.name != "nt":
        return subprocess.run(command, shell=True, cwd=project, capture_output=True, stdin=subprocess.DEVNULL)
    comspec = os.environ.get("ComSpec") or "cmd.exe"
    return subprocess.run(f'"{comspec}" /s /c "{command}"', cwd=project, capture_output=True, stdin=subprocess.DEVNULL)


def contract_problems(body: str):
    """What P1 asks of a contract that code can check: requirements and checks carry IDs, every
    requirement has a check that names it, and every check has a command and a failing outcome."""
    problems, ids, covered = [], [], set()
    rows = rows_of(body, "### Requirements", 2, problems)
    requirements, checks = [rid for rid, _ in rows], rows_of(body, "### Checks", 4, problems)
    problems += [f"requirement {rid} says nothing" for rid, text in rows if nothing(text)]
    if not requirements or not checks:
        problems.append("the Requirements table and the Checks table each need a row")
    for cid, serves, command, fails in checks:
        named = re.findall(r"R\d+", serves)
        unknown = [rid for rid in named if rid not in requirements]
        if not named:
            problems.append(f"check {cid} names no requirement")
        if unknown:
            problems.append(f"check {cid} names {', '.join(unknown)}, which the Requirements table does not hold")
        if nothing(command):
            problems.append(f"check {cid} has no command")
        elif command_of(command) is None and not re.match(r"<[^<>]+>$", command.strip()):  # a request: unfilled()
            problems.append(f"check {cid}: its command is not one text in backticks; code runs what stands between "
                            f"them, so write the command as it is run in one pair of backticks")
        if nothing(fails):
            problems.append(f"check {cid} does not say which outcome means failure")
        elif re.match(CANNOT_FAIL, bare(fails)):
            problems.append(f"check {cid} cannot fail: '{fails}' names no outcome that means failure")
        covered.update(named)
        ids.append(cid)
    # A slice ends in a check, and a check that no slice ends in is never run (P4). Each slice says
    # which files it may touch (P6) and whether it is done by code, with the tool, or by judgement (P3).
    slices, run = rows_of(body, "## Slices", 5, problems), set()
    problems += [] if slices else ["the Slices table needs a row"]
    for sid, _, files, checked, how in slices:
        named = re.findall(r"C\d+", checked)
        if not named:
            problems.append(f"slice {sid} ends in no check")
        if set(named) - set(ids):
            problems.append(f"slice {sid} names {', '.join(sorted(set(named) - set(ids)))}, which the Checks "
                            f"table does not hold")
        if nothing(files):
            problems.append(f"slice {sid} names no file")
        if not re.search(r"\bby (code|judgement)\b", bare(how)):
            problems.append(f"slice {sid} does not say whether it is done by code or by judgement")
        elif "by judgement" not in bare(how) and nothing(bare(how).replace("by code", "")):
            problems.append(f"slice {sid} is done by code and names no tool")
        run.update(named)
    problems += [f"check {cid} is run by no slice" for cid in ids if slices and cid not in run]
    problems += id_problems(requirements, "R") + id_problems(ids, "C") + id_problems([s[0] for s in slices], "S")
    problems += [f"requirement {rid} has no check" for rid in requirements if rid not in covered]
    return problems


def link_path(project: Path, target: str) -> str:
    """Use the name on disk for a file in the project. Keep a missing link as written for validate."""
    spelled = target.replace("\\", "/")
    if not spelled or posixpath.isabs(spelled) or ntpath.isabs(spelled):
        return target
    try:
        path = (project / spelled).resolve(strict=True)
        if not path.is_file():
            return target
        parent = project
        for part in path.relative_to(project).parts:
            names = set(os.listdir(parent))
            if part not in names:  # some filesystems find the file even with different case
                part = next(name for name in names if fold(name) == fold(part))
            parent /= part
        return parent.relative_to(project).as_posix()
    except (OSError, ValueError, RuntimeError, StopIteration):
        return target


def plan_intents(plan: dict) -> list[str]:
    """The paths a plan names under intent, each file once (Z7 of #268 and #293)."""
    named = plan["fields"].get("intent") or []
    targets = [named] if isinstance(named, str) else named
    return list(dict.fromkeys(link_path(plan["project"], target) for target in targets))


PROPOSED_DATA_SOURCE = "proposed: made only from "


def plan_inputs(project: Path, a: dict):
    """What a plan rests on that code can check before the human's yes: a decided intent (P1),
    the classifications recorded or proposed under P12, and answers to open questions (P2)."""
    named = plan_intents(a)
    problems = [] if named else ["it names no intent; a plan is built on a decided intent, linked under 'intent'"]
    problems += [f"the intent {target} is not decided as it now reads; the human confirms it first, in a brainstorm"
                 for target, digest in intents_held(project, a).items() if not digest]
    config = read_config(project)[0]
    config = {} if rule_problems(config, project) else config or {}
    # A row of the template is skipped: unfilled() names it. Any other row is a dataset (review of #226).
    rows = [[cell.strip("`\"'*~<> ") for cell in row] for row in rows_of(a["body"], "## Data register", 6, problems)
            if not unfilled("plan", "| " + " | ".join(row) + " |")]
    rules, listed = rule_paths(project, config), {data_path(project, row[0]) for row in rows}
    scheme = [level.strip().casefold() for level in config.get("classification-levels") or ["public"]]
    lowest = scheme[0] if scheme and all(scheme) and len(scheme) == len(set(scheme)) and "public" not in scheme[1:] else None
    inputs = {fold(data_path(project, name)) for name, _, source, *_ in rows
              if name.lower() != "none" and not source.startswith(PROPOSED_DATA_SOURCE)}
    # A rule above the lowest stops every proposal: its data may be an input the register leaves out (T2, #294).
    all_lowest = bool(lowest and inputs) and all(same_level(level, lowest) for level in [
        *rules.values(), *(clearance(project, config, place, "")["level"] for place in inputs)])
    for name, level, source, *cells in rows:
        if name.lower() == "none":  # no dataset
            continue
        place = data_path(project, name)
        recorded = None if nothing(name) else clearance(project, config, place, "")["level"]
        # A folder is read with every file in it, as tier reads it (#224, #277): a file at another level needs a row.
        hidden = [f"{key} in it is recorded as {rules[key]}" for key in sorted(rules) if key != place and within(
            fold(key), fold(place)) and key not in listed and not same_level(rules[key], level)]
        proposed = source.startswith(PROPOSED_DATA_SOURCE)
        if any(nothing(cell) for cell in [name, level, source, *cells]):
            problems.append(f"the data register leaves a cell of {name or 'a row'} unfilled")
        elif recorded is None and not proposed:
            problems.append(f"no classification is recorded for {name}, which the data register lists; ask the "
                            f"human for its level, and record it with setup --data")
        elif recorded is not None and not same_level(recorded, level):
            problems.append(f"the data register gives {name} as {level}, and the recorded classification is "
                            f"{recorded}; write the recorded one, or record the human's with setup --data")
        elif hidden:
            problems.append(f"the data register gives {name} as {level}, and {'; '.join(hidden)}; give it a row "
                            f"of its own")
        elif proposed:
            parts = (part.strip("`'\" ") for part in source[len(PROPOSED_DATA_SOURCE):].split(","))
            sources = {fold(data_path(project, part)) for part in parts if part}
            if not (all_lowest and same_level(level, lowest) and place and within(place, "")
                    and not (project / place).exists() and sources and sources <= inputs and fold(place) not in sources):
                problems.append(f"{name} can have a proposed level only when it does not exist yet, every data rule is "
                                f"at the scheme's lowest level and the proposal names its inputs; otherwise ask the human for its "
                                f"level, and record it with setup --data")
    asked = rows_of(a["body"], "## Open questions", 5, problems)
    problems += [] if asked else ['the Open questions table needs a row: a question, or "none" in each cell']
    return problems + asked_problems([q for q in asked if any(bare(c).strip(".") != "none" for c in q)], "question")


def predictions(body: str):
    """The IDs of the human's predictions in a plan (D4 of #233), E1, E2 and so on: [] when it says that the work reports
    no number, and None when the plan holds no part `### Predictions`, as one written before the part existed."""
    return [row[0].strip("`*★ ") for row in table_rows(body, "### Predictions") if row] \
        if "### Predictions" in headings(body) else None


def prediction_problems(project: Path, a: dict):
    """What the human's predictions need before their yes (D1, D4 of #233): for each number of the work that would
    surprise them, its ID, the number, what they expect, in their words or "no expectation", and what result would
    change their decision; or the line "none: this work reports no number". A plan whose first yes was given to a text
    with no such part keeps the rules of that yes (assumption 3), the 2.0 release plan among them."""
    first, problems = (approvals(project, a)[:1] or [{}])[0], []
    if first and predictions(str(first.get("text", ""))) is None:
        return []
    if predictions(a["body"]) is None:
        return ['the Contract has no part "### Predictions": what the human expects of each number of the work that '
                'would surprise them, asked before their yes, or "none: this work reports no number"']
    rows = rows_of(a["body"], "### Predictions", 4, problems)
    told = re.search(r"^### Predictions[ \t]*$(.*?)(?=^#{1,3} |\Z)", a["body"], re.M | re.S).group(1)
    if not rows and not re.search(r"^\W*none\b.*\bno numbers?\b", told, re.I | re.M):
        problems.append('nothing is written under "### Predictions": a row for each number of the work that would '
                        'surprise the human, or "none: this work reports no number"')
    problems += [f"the prediction {row[0]} leaves a cell unfilled: the number, what the human expects in their words or "
                 f'"no expectation", and what result would change their decision' for row in rows
                 if any(nothing(cell, opens=True) for cell in row[1:])]
    return problems + id_problems([row[0] for row in rows], "E")


def decided_intent(project: Path, target: str):
    """The intent a path names, when it is decided on the human's yes to its text; else None."""
    at = artifact_at(project, target)
    intent = read_artifact(at[0], "intent", project) if at and at[1] == "intent" else None
    return intent if intent and intent["status"] == "decided" and is_approved(project, intent) else None


def intents_held(project: Path, plan: dict) -> dict:
    """The digest of each intent a plan is built on, those it links and those its amendments name, or an empty text for
    one that is not decided or not there. One that the human dropped and an earlier amendment names is left out."""
    named = [target for target in re.findall(r"\.cg-docs/brainstorms/[\w.-]+\.md", " ".join(amendments(plan["body"])))
             if not (project / target).is_file() or read_artifact(project / target, "intent", project)["status"] != "dropped"]
    found = {target: decided_intent(project, target) for target in plan_intents(plan) + named}
    return {target: text_hash(intent["body"]) if intent else "" for target, intent in found.items()}


def intent_moved(project: Path, plan: dict) -> str:
    """Why the human's yes to an unfinished plan no longer holds although its text stands: an intent it was approved on is
    open again, reads otherwise or is gone, and the work would build the old one (D705). Else an empty text."""
    held = (approvals(project, plan) or [{}])[-1].get("intents") if plan["status"] in ("approved", "in-progress") else {}
    for target, digest in (held or {}).items():
        intent = decided_intent(project, target)
        if not intent or text_hash(intent["body"]) != digest:
            return (f"its intent {target} changed after the human approved the plan; once the intent is decided, "
                    f"/cg plan amends the plan")
    return ""


def held_back(project: Path, report: dict) -> str:
    """Why the work of a report does not go on: the human ended it, or its plan waits for their yes or for its intent. Else
    an empty text."""
    plan = plan_of(project, report)
    for a in (report, plan):
        if a and a["status"] in SETTLED:
            return f"{a['path']} is {a['status']}: the human ended this work"
    if plan and plan["status"] != "completed" and not is_approved(project, plan):
        return (f"the plan {plan['path']} is not approved as it now reads; a change to an approved plan is an amendment, "
                f"which the human approves before the work goes on")
    why = intent_moved(project, plan) if plan else ""
    return why and f"the plan {plan['path']} waits: {why}"


def bare(text: str) -> str:
    """A cell or a line without marks of emphasis, HTML comments, one-word tags such as <br> or
    <open>, entities, and the list mark or bracket before its first word, in lower case."""
    text = re.sub(r"<!--.*?-->|</?\w+\s*/?>|&#?\w+;", "", text)  # a template's request of several words stays
    text = re.sub(r"[`*_~()\[\]{}]", "", text).strip().lower()
    return re.sub(r"^(\d+[.)]\s+|[^\w\"'“‘«])+", "", text)


def nothing(cell: str, opens: bool = False, source: bool = False) -> bool:
    """True when a cell says nothing: no word, or only a placeholder such as `open`, pending, TBD
    or ?. A cell that only starts with such a word is content: "unknown codes are left in the
    output" names an outcome. With opens, for an answer or a source, it is nothing too, and the
    human's own words go in quotes. With source, "none" or "a guess" is nothing as well."""
    text = bare(cell)
    return (not re.search(r"\w", text) or bool(re.match(NOT_FILLED + ("" if opens else r"[\W_]*\Z"), text))
            or (source and bool(re.match(NO_SOURCE, text))))


def a_reason(text: str) -> bool:
    """True when a text gives a reason: three words or more, which a placeholder is not (review of #234, R5; #236)."""
    return not nothing(text) and len(re.findall(r"\w+", text)) >= 3


def unreasoned(body: str):
    """Each condition of P8 that a decision record gives no reason for under `## Why it is recorded` (#236)."""
    said = section(body, "## Why it is recorded")
    return [f"'## Why it is recorded' gives no reason for '{label}' in a line '- {label}: ...'; a decision is recorded "
            f"only when it is hard to reverse, surprising without context and a real trade-off (P8)" for label in
            WHY_RECORDED if not any(a_reason(why) for why in re.findall(rf"^\W*{re.escape(label)}\s*:(.*)$", said,
                                                                         re.M | re.I))]


def avoided(project: Path):
    """The words the project's GLOSSARY.md lists under _Avoid_ with no condition, each with its term; its terms; and why
    it was not read (P11, #236). A word with a condition in brackets is the language verifier's, as
    tools/check_glossary.py leaves it to a reviewer."""
    try:
        lines, found, terms, term = (project / "GLOSSARY.md").read_text(encoding="utf-8").splitlines(), {}, [], ""
    except ValueError:  # an older editor's encoding must not turn the check off unseen (review F7)
        return {}, [], ["GLOSSARY.md is not UTF-8, so no word of it is checked: save it as UTF-8 (P11)"]
    except OSError:
        return {}, [], []
    for line in lines:
        bold = re.match(r"\*\*(.+?)\*\*:", line)  # its definition may follow on the same line (review F4)
        term, terms = (bold[1], terms + [bold[1].lower()]) if bold else (term, terms)
        avoid = re.match(r"[-*\s]*_avoid_:(.*)", line, re.I) if term else None  # `- _Avoid_:` too (review F8)
        for word in re.split(r",(?![^(]*\))", avoid[1]) if avoid else []:  # a comma in brackets splits nothing
            bare = word.split("(")[0].strip(" \"'`“”").lower()
            if bare and "(" not in word:
                found[bare] = term
    return found, terms, []


def filler(line: str) -> bool:
    """True when a line under a heading says nothing. In a table row, every cell must say nothing."""
    cells = line.strip().strip("|").split("|") if line.lstrip().startswith("|") else [line]
    return all(nothing(cell) for cell in cells)


def empty_sections(body: str, wanted):
    """The wanted headings with nothing written under them: no line of text, and no table row
    below a table's two header lines. What is under a deeper heading counts for the one above.
    A line of filler, such as TBD, an HTML comment or a bare mark, is nothing (review of #225)."""
    lines, found, fenced = re.sub(r"<!--.*?-->", "", body, flags=re.S).splitlines(), [], False
    rule = re.compile(r"\|?[\s:|-]*-[\s:|-]*\|?")
    level, name, holds = 0, None, False
    for number, line in enumerate(lines + ["# end"]):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        mark = None if fenced else re.match(r"(#{1,6}) ", line)
        if mark and name and len(mark.group(1)) <= level:
            found += [] if holds else [name]
            name = None
        if mark and not name and " ".join(line.split()) in wanted:
            level, name, holds = len(mark.group(1)), " ".join(line.split()), False
        elif name and not mark and not filler(line) and not rule.fullmatch(line.strip()):
            after = lines[number + 1].strip() if number + 1 < len(lines) else ""
            holds = holds or not (line.lstrip().startswith("|") and rule.fullmatch(after))
    return found


def asked_problems(rows, word: str):
    """What is wrong with rows that were put to the human (P2), an intent's decisions or a plan's open
    questions: the last two cells are the recommended answer and the human's answer, and a cell that
    only stands for "not yet" is neither. The IDs are the word's first letter and a number."""
    problems = []
    for rid, *_, recommended, answer in rows:
        if nothing(recommended, opens=True):
            problems.append(f"{word} {rid} has no recommended answer")
        if nothing(answer, opens=True):
            problems.append(f"{word} {rid} has no answer from the human yet"
                            + (f"; when '{answer}' is what they said, put it in quotes" if answer else ""))
    return problems + id_problems([row[0] for row in rows], word[0].upper())


def intent_problems(body: str):
    """What grilling must leave settled that code can check (P2): each fact names its source, and
    each decision was put to the human with a recommended answer and has their answer."""
    facts = [(row + [""] * 2)[:2] for row in table_rows(body, "## Facts") if row]
    decisions = [(row + [""] * 4)[:4] for row in table_rows(body, "## Decisions") if row]
    problems = [] if facts and decisions else ["the Facts table and the Decisions table each need a row"]
    problems += [f"the fact '{fact}' names no source" for fact, source in facts if nothing(source, True, True)]
    return problems + asked_problems(decisions, "decision")


def one_way(path) -> str:
    """A path as a lesson cites it, read one way: slashes, and no `.` or `..` (review of #234, R3)."""
    return posixpath.normpath(str(path).replace("\\", "/")) if path else ""


def judged(a: dict):
    """The reason a lesson gives after "By judgement" at the start of its `## Enforced by`; None when it starts so not."""
    found = re.match(r"by judge?ment\b\W*(.*)", bare(section(a["body"], "## Enforced by")), re.S)
    return found.group(1) if found else None


def enforced_by(a: dict):
    """What enforces a lesson (P9, #234): None when its `## Enforced by` begins "By judgement", else each name in
    backticks that could be a path, the file of its check among them."""
    return None if judged(a) is not None else [name for name in re.findall(r"`([\w./-]+)`", section(
        a["body"], "## Enforced by")) if not name.startswith("-")]


def lesson_problems(project: Path, a: dict, held: bool, named: bool):
    """What keeps a lesson from being kept (P9): it names the work report that fixed the mistake; "By judgement" says
    why no check can catch it, in three words or more that a placeholder is not (review of #234, R5); else, with held,
    it cites under `evidence` two records of one command from that work's folder of records, the earlier failed and the
    later passed (D244), read in the order they ran, by their names (R3); and, with named, `## Enforced by` names the
    file of the check. A draft waits for its pair and its check with no warning (R7)."""
    report, cited, reason = one_way(a["fields"].get("work-report")), a["fields"].get("evidence") or [], judged(a)
    at = artifact_at(project, report) if report else None
    problems = [] if at and at[1] == "work-report" else [
        "a lesson names under 'work-report' the work report of the work that fixed the mistake"]
    if reason is not None:
        return problems + ([] if a_reason(reason) else ["'By judgement' says why no check can catch the mistake"])
    if not held:
        return problems
    paths = sorted((one_way(c) for c in ([cited] if isinstance(cited, str) else cited)), key=posixpath.basename)
    got = [record_at(project / c) if posixpath.dirname(c) == f".cg-docs/evidence/{Path(report).stem}" and re.match(
        r"\d{4}-", posixpath.basename(c)) else {} for c in paths]
    if not (len(got) == 2 and all(r.get("kind") == "check" and r.get("report") == report for r in got)
            and got[0].get("command-digest") == got[1].get("command-digest") and got[0].get("exit") not in (0, None)
            and got[0].get("verdict") == "not verified" and (got[1].get("exit"), got[1].get("verdict")) == (0, "verified")):
        problems.append("a lesson enforced by a check cites under 'evidence', by their paths from the project root, two "
                        "records of one command from the folder of records of the work report it names, the earlier "
                        "failed before the fix and the later passed after it (D244); with no such pair it stays a "
                        "draft, or its '## Enforced by' begins 'By judgement:' with why no check can catch the mistake")
    return problems + ([] if not named or any((project / f).is_file() for f in enforced_by(a)) else [
        "'## Enforced by' names the file of the check in backticks, from the project root"])


def unfilled(kind: str, body: str):
    """The lines of a body that still hold one of the template's requests to fill a part in.

    One request left in a line counts, so a table row is not filled until each of its cells is
    (#224, review finding 7). A test holds every template to a request in each cell."""
    try:
        template = (CG_DIR / "templates" / f"{kind}.md").read_text(encoding="utf-8")
    except OSError:
        return []
    asks = set(re.findall(r"<[^<>]+>", template))
    if kind in ("intent", "decision"):  # grilling.md's assumptions block and decide lines hold requests too (#225, #236)
        try:
            asks |= set(re.findall(r"<[^<>]+>", (CG_DIR / "grilling.md").read_text(encoding="utf-8")))
        except OSError:
            pass
    return [line.strip() for line in body.splitlines() if any(ask in line for ask in asks)]


def open_marks(body: str):
    """The lines of a body, outside fenced code and comments, that mark something as still open
    inside other text: a word in capitals such as TBD or VALUE-PENDING, ???, a request such as
    <the expected value>, or the ID of an open question, (Q1). A value in quotes is data (gate rerun 16, #226)."""
    lines, fenced = [], False
    for line in re.sub(r"<!--.*?-->", "", body, flags=re.S).splitlines():
        fenced = fenced != line.lstrip().startswith(("```", "~~~"))
        if not fenced and re.search(OPEN_MARK, line):
            lines.append(line.strip())
    return lines


def artifact_problems(project: Path, a: dict, approving: bool = False):
    """(errors, warnings) for one schema 2 artifact, against ARTIFACTS.

    approving judges a plan or an intent the way approve must: its text has to
    be complete, and the approval it is about to get is not yet asked for.
    """
    spec, fields = ARTIFACTS[a["type"]], a["fields"]
    if a["schema"] != SCHEMA:
        return [f"schema is {a['schema']}; this core reads schema {SCHEMA} and version 1, which has no "
                f"schema key, so a higher number needs a newer core"], []
    errors = list(a["problems"])
    errors += [f"the key '{key}' is missing or empty" for key in COMMON_KEYS
               if not isinstance(fields.get(key), str) or not fields[key]]
    if fields.get("type") and fields["type"] != a["type"]:
        errors.append(f"type is {fields['type']}, but {spec['folder']}/ holds {a['type']} artifacts")
    if fields.get("date"):
        try:
            datetime.date.fromisoformat(str(fields["date"]))
        except ValueError:
            errors.append(f"date is not YYYY-MM-DD: {fields['date']}")
    if a["status"] and a["status"] not in spec["statuses"]:
        errors.append(f"status is {a['status']}; {article(a['type'])} is one of: {', '.join(spec['statuses'])}")
    for key in LINK_KEYS:
        value = plan_intents(a) if key == "intent" else fields.get(key) or []
        for target in [value] if isinstance(value, str) else value:
            if os.path.isabs(target) or not (project / target).is_file():
                errors.append(f"{key}: no such file from the project root: {target}")
            elif key == "approval":  # the artifact names its own record, and the record holds its text (#226)
                held = record_at(project / target)
                if held.get("artifact") != a["path"]:
                    errors.append(f"approval: {target} is not a record of this {a['type']}")
                elif "text" in held and text_hash(str(held["text"])) != held.get("hash"):
                    errors.append(f"approval: {target} does not hold the text it was approved for")
                elif held.get("hash") != text_hash(a["body"]) and is_approved(project, a):
                    errors.append(f"approval: {target} names the record of an earlier text; the newest one is in force")
    held = headings(a["body"])
    missing = [f"the section '{heading}' is missing" for heading in spec["sections"] if heading not in held]
    errors += missing
    warnings = [f"the key '{key}' is not part of schema {SCHEMA}" for key in fields if key not in KNOWN_KEYS]
    rests_on_yes = a["status"] in APPROVED.get(a["type"], ((), "", ()))[2]
    if a["type"] == "plan" and not missing:  # a plan set aside half written is left as it is (review of #226)
        (warnings if a["status"] in SETTLED else errors).extend(contract_problems(a["body"]))
        if approving or a["status"] == "draft":  # a draft's inputs may still be open; a yes needs them settled
            (errors if approving else warnings).extend(plan_inputs(project, a) + prediction_problems(project, a))
    if a["type"] == "intent" and not missing:  # an open decision is a draft's normal state
        (errors if approving or rests_on_yes else warnings).extend(intent_problems(a["body"]))
    if a["type"] in ("intent", "plan") and (approving or a["status"] == "draft"):  # a yes was to the words it read
        words, terms, unread = avoided(project)
        try:  # a line the template gives, and the glossary's own terms, hold no word to avoid (review F1)
            given = {line.strip() for line in (CG_DIR / "templates" / f"{a['type']}.md").read_text(encoding="utf-8")
                     .splitlines()}
        except OSError:
            given = set()
        prose = re.sub(r"```.*?```|~~~.*?~~~|`[^`\n]*`|\"[^\"\n]*\"|“[^”\n]*”|<!--.*?-->", " ", "\n".join(
            line for line in a["body"].splitlines() if line.strip() not in given), flags=re.S).lower()
        def bound(text):  # a word or a term whole, its words split by any space or line break
            return r"(?<![\w-])" + r"\s+".join(map(re.escape, text.split())) + r"(?![\w-])"
        warnings += unread
        (errors if approving else warnings).extend(  # the human's words in quotes, and code, stay as they are (#236)
            f"uses '{word}', which GLOSSARY.md says to avoid: use '{term}', or ask the human which they mean (P11)"
            for word, term in words.items() if re.search(bound(word), re.sub("|".join([bound(own) for own in sorted(
                terms, key=len, reverse=True) if re.search(bound(word), own)] + ["(?!)"]), " ", prose)))
    if a["type"] == "solution" and not missing and a["status"] not in SETTLED and not unfilled("solution", a["body"]):
        (errors if approving or rests_on_yes else warnings).extend(  # after the yes, `lessons` names a moved file
            lesson_problems(project, a, approving or rests_on_yes, approving))
    if rests_on_yes and not approving and not is_approved(project, a):
        errors.append(f"its status is {a['status']}, but no approval is recorded for the {a['type']} as it now "
                      f"reads; show the human the {a['type']}, and record their reply with approve")
    if a["type"] == "work-report" and a["status"] == "completed":
        errors += unproven(project, a)
    final = a["type"] == "work-report" and a["status"] not in SETTLED and final_of(project, a)
    if final and (final["written"] or a["status"] == "completed"):  # R106; and R76, once the work is completed
        warnings += [f"the final report: {gap}" for gap in final_gaps(project, a, final)]
        warnings += [] if a["status"] != "completed" or final["confirmed"] else [
            "no plain yes or 'confirm all' is recorded for the decisions list as it now reads; show the human the final "
            "report and record their one reply with approve"]
    if a["type"] == "decision" and a["status"] == "accepted" and not fields.get("decided-by"):
        errors.append("an accepted decision names the person who decided, in 'decided-by'")
    # What is unfinished is a warning while the artifact is being written, and an error after.
    being_written = (a["status"] == next(iter(spec["statuses"])) or a["status"] in SETTLED) and not approving
    unfinished = [f"nothing is written under '{heading}'" for heading in empty_sections(a["body"], spec["sections"])]
    unfinished += unreasoned(a["body"]) if a["type"] == "decision" and not missing else []
    left = unfilled(a["type"], a["body"])
    if left:
        unfinished.append(f"the template's text is still in it, first: {left[0]}")
    marked = [line for line in open_marks(a["body"]) if line not in left] if a["type"] == "plan" else []
    unfinished += [f"it still marks something as open, first: {marked[0]}"] if marked else []
    (warnings if being_written else errors).extend(unfinished)
    return errors, warnings


def artifact_at(project: Path, arg: str):
    """(path, type) for a file named on the command line, or None when it is in no artifact folder."""
    path = Path(arg)
    if not path.is_absolute():
        path = project / path if (project / path).is_file() else Path.cwd() / path
    path = path.resolve()
    for kind, folder in ARTIFACT_FOLDERS.items():
        if path.is_file() and (project / ".cg-docs" / folder).resolve() in path.parents:
            return path, kind
    return None


def cmd_validate(args) -> int:
    project = project_from(args.project)
    if project is None:
        return 2
    found = artifacts(project)
    if args.paths:
        chosen = [(arg, artifact_at(project, arg)) for arg in args.paths]
        for arg, at in chosen:
            if at is None:
                print(f"not an artifact of this project: {arg}")
                return 2
        found = [read_artifact(path, kind, project) for _, (path, kind) in chosen]
    report = []
    for a in sorted((a for a in found if a["schema"] != "1"), key=lambda a: a["path"]):
        errors, warnings = artifact_problems(project, a)
        report.append({"path": a["path"], "type": a["type"], "status": a["status"],
                       "errors": errors, "warnings": warnings})
    problems = sum(len(r["errors"]) for r in report)
    warnings = sum(len(r["warnings"]) for r in report)
    failed = problems + (warnings if args.strict else 0)
    if args.json:
        print(json.dumps({"artifacts": report, "version-1": len(found) - len(report), "strict": args.strict,
                          "problems": problems, "warnings": warnings}, indent=2, sort_keys=True))
        return 1 if failed else 0
    for r in report:
        for line in r["errors"]:
            print(f"FAIL {r['path']}: {line}")
        for line in r["warnings"]:
            print(f"{'FAIL' if args.strict else 'warn'} {r['path']}: {line}")
    print(f"schema-{SCHEMA}: {len(report)}\nversion-1: {len(found) - len(report)} (read as they are)\n"
          f"problems: {problems}\nwarnings: {warnings}")
    return 1 if failed else 0


# ---------------------------------------------------------------- approve

def text_hash(body: str) -> str:
    """The digest an approval is recorded against.

    It covers the body below the frontmatter, so a status can move on without
    voiding the approval. Line ends, trailing spaces and blank lines at either
    end are left out, so a sync or an editor cannot void it either.
    """
    return "sha256:" + hashlib.sha256(approved_text(body).encode("utf-8")).hexdigest()


def approved_text(body: str) -> str:
    """A body as an approval holds it: without trailing spaces and without blank lines at either end."""
    return "\n".join(line.rstrip() for line in body.splitlines()).strip("\n")


def amendments(body: str):
    """The dated lines under `## Amendments`, such as `- 2026-11-26: what changes and why`. A date
    alone says nothing, so it is no amendment (review of #226)."""
    return [line.rstrip() for line in re.findall(r"^[-*] \d{4}-\d\d-\d\d:[ \t]*\S.*$",
                                                 section(body, "## Amendments"), re.M)]


def section(body: str, heading: str) -> str:
    """What stands under a level 2 heading, up to the next one; nothing when the heading is not there."""
    found = re.search(rf"^{re.escape(heading)}[ \t]*$(.*?)(?=^## |\Z)", body, re.M | re.S)
    return found.group(1).strip("\n") if found else ""


def json_object(text: str) -> dict:
    """A text read as JSON, or {} when it is no JSON object: a record, or a config as a commit holds it."""
    try:
        found = json.loads(text)
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def record_at(path: Path) -> dict:
    """A JSON record, or {} when the file is no record."""
    try:
        return json_object(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):  # a file that is no UTF-8 is no record
        return {}


def approvals(project: Path, artifact: dict):
    """Every approval record of an artifact. One approval is one file under .cg-docs/approvals/."""
    found, stem = [], Path(artifact["name"]).stem
    for path in sorted((project / ".cg-docs" / "approvals").glob("*.json")):
        record = record_at(path) if path.name.startswith(stem + ".") else {}
        if record.get("artifact") == artifact["path"]:
            found.append((str(record.get("time", "")), path.stat().st_mtime_ns, path.name, record))
    # Oldest first. The time is to the second; within one second the file written last is the newer.
    return [record for *_, record in sorted(found, key=lambda item: item[:3])]


def is_approved(project: Path, artifact: dict) -> bool:
    """True when the human's newest approval is for the artifact as it now reads.

    An amendment replaces the text approved before it. Putting that text back is
    a change the human has not approved (#224, review finding 5).
    """
    found = approvals(project, artifact)
    return bool(found) and found[-1].get("hash") == text_hash(artifact["body"])


def plain(text):
    """Lower case, without punctuation, so "Sure go on!" is "sure, go on"; "sí" keeps its accent."""
    return " ".join(re.sub(r"[^\w ]+", " ", re.sub(r"['’]", "", text.lower())).split())


def who(project: Path):
    """(refused, name, email): who gives a reply, from git; a record that would name nobody is refused."""
    name, email = (git(project, "config", "--get", key) or "" for key in ("user.name", "user.email"))
    return ([] if name else ['git has no user.name here, so the record would name nobody; the human sets it with: '
                             'git config user.name "Their Name"']), name, email


def the_yes(project: Path, reply: str, asked: str = ""):
    """What keeps a reply from being recorded as the human's yes (P2), and who gave it, from git.

    A reply is recorded only when it is a plain yes and nothing else: it holds one of YES, and every other word is of
    FILLER, or names what was asked, the intent or the plan (#286). Everything else is refused, with what to ask next."""
    refused, said = [], reply.strip()
    words, filler = plain(said), tuple(w for w in FILLER if w not in ("intent", "plan") or w == asked)
    opens = next((kind for phrase, kind in NOT_A_YES.items() if f"{words} ".startswith(plain(phrase) + " ")), None)
    yes = re.search(any_of(YES), words)
    if not said:
        refused.append("give the human's reply, word for word, with --reply")
    elif re.match(SAYS_NO, said.lower()):
        refused.append(f'"{said}" {KINDS["no"]}')
    elif not yes:
        refused.append(f'"{said}" {KINDS[opens or "no-yes"]}')
    elif re.sub(any_of(YES + filler), " ", words).strip() or re.search(r"[?¿]", said):  # "Ok?" asks
        refused.append(f'"{said}" {KINDS["more"]}')
    more, name, email = who(project)
    return refused + more, name, email


def any_of(phrases):
    """A pattern that finds any of the phrases in a reply as plain() writes it, the longest first."""
    return r"\b(?:" + "|".join(re.escape(plain(p)) for p in sorted(phrases, key=len, reverse=True)) + r")\b"


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def unheard(project: Path, lesson: dict):
    """Why a lesson waits on its verifiers and not on the human: one of compound has not spoken on its text (D251), or
    holds a finding of P0 or P1 (review of #234, R1). Status lists a draft lesson with none, and no other refusal (#237)."""
    refused = []
    for _, v, given in standing(project, lesson, "compound"):
        held = given or {}
        said = [f.get("priority") for f in (held.get("findings") or []) + (held.get("unverified") or [])
                if isinstance(f, dict)]
        refused += [f"the verifier {v['verifier']} has given no verdict on this lesson as it now reads; run "
                    f"verifiers with --stage compound first"] if not given or given["earlier"] else [
            f"the verifier {v['verifier']} holds a finding of {p} on this lesson: fix what it names and have the "
            f"verifier check the lesson once more, or leave the lesson a draft" for p in ("P0", "P1") if p in said][:1]
    return refused


def cmd_approve(args) -> int:
    """Record the human's yes to a plan or to an intent: their reply word for word, who gave it,
    when, and the digest of the text they said yes to. Run again on the same text, it changes
    nothing. With --reads, record their decision on data instead (approve_reads)."""
    project = project_from(args.project)
    if project is None:
        return 2
    if args.stop and (args.reads or not args.artifact):
        print("--stop goes with a work report")
        return 2
    if bool(args.artifact) == bool(args.reads):
        print("give a plan or an intent, or --reads with the data the human decided on, and not both")
        return 2
    if args.reads:
        return approve_reads(project, args)
    at = artifact_at(project, args.artifact)
    if args.stop and (not at or at[1] != "work-report"):
        print("--stop goes with a work report")
        return 2
    if at and at[1] == "work-report":
        report = read_artifact(at[0], "work-report", project)
        if why := held_back(project, report):
            return say([why])
        final = None if args.stop else final_of(project, report)
        if not final or not final["written"]:
            return approve_stop(project, report, args.reply)
        code = approve_final(project, report, final, args.reply)
        if code and unanswered_irreversible(project, report):
            print(f"If the human answered the newest stop, record that reply with: approve {report['path']} --stop --reply. "
                  "For an earlier stop, run tier again before asking for a reply. For either stop, leave "
                  "'## Final report' as it is.")
        return code
    if at is None or at[1] not in APPROVED:
        print(f"not a plan, an intent, a solution or a work report of this project: {args.artifact}")
        return 2
    kind = at[1]
    takes, written, _ = APPROVED[kind]
    plan = read_artifact(at[0], kind, project)
    refused = []
    if plan["schema"] == "1":
        refused.append(f"this is a version 1 {kind}, which holds nothing code can check before a yes; "
                       f"write the {kind} with new")
    else:
        refused += artifact_problems(project, plan, approving=True)[0] + (unheard(project, plan) if kind == "solution"
                                                                          else [])
        if plan["status"] not in takes:
            refused.append(f"its status is {plan['status']}; {article(kind)} takes an approval while it is "
                           f"{', '.join(takes[:-1])} or {takes[-1]}")
    more, name, email = the_yes(project, args.reply, kind)
    refused += more
    digest = text_hash(plan["body"])
    known, stamp, earlier = is_approved(project, plan) and not intent_moved(project, plan), now(), approvals(project, plan)
    # The name holds the number of the approval, so a text approved a second time gets a record of its own.
    record_path = project / ".cg-docs" / "approvals" / f"{at[0].stem}.{digest[7:23]}.{len(earlier) + 1}.json"
    dated, before = amendments(plan["body"]), amendments(str(earlier[-1].get("text", "")) if earlier else "")
    if kind == "plan" and earlier and not known and (len(dated) <= len(before) or not set(before) <= set(dated)):
        refused.append("this plan was approved before, and a change to an approved plan is an amendment (P1); add "
                       "a line under a heading '## Amendments' at its end, such as '- 2026-11-26: what changes, "
                       "and why', keep the earlier lines, and show the human what changed")
    if refused:
        return say(refused)
    if known:
        print(f"already approved as it now reads: {plan['path']}")
    else:
        # The record keeps the text the human said yes to, so what was approved stays readable (P1).
        record = {"artifact": plan["path"], "hash": digest, "reply": args.reply, "name": name, "email": email,
                  "time": stamp, "text": approved_text(plan["body"])}
        if kind == "plan":  # what the yes rests on (D705)
            record["intents"] = intents_held(project, plan)
        print(f"approved {plan['path']}\nrecord: {write_record(project, record_path, record)}\n"
              f"hash: {digest}\nby: {name} <{email}>")
    # The two lines of the file that code changes: its status, and the record of the yes just written.
    set_front(at[0], {**({} if known else {"approval": record_path.relative_to(project).as_posix()}),
                      **({"status": written} if plan["status"] == "draft" else {})}, project)
    return 0


def set_front(path: Path, keys: dict, root: Path) -> None:
    """Set keys in the frontmatter of an artifact of the project at root, and change nothing else in the file."""
    lines = path.read_text(encoding="utf-8-sig").split("\n")
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    for key, value in keys.items():
        spot = next((i for i in range(1, end) if lines[i].startswith(f"{key}:")), end)
        lines[spot:spot + (spot < end)] = [f"{key}: {value}"]
        end += spot == end
    if keys:
        write_atomic(path, "\n".join(lines), root)


# ---------------------------------------------------------------- tier

def fold(text: str) -> str:
    """The caseless form in which macOS and Windows match a name: no case, and each accent apart (NFD; #277)."""
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", text).casefold())


def data_path(project: Path, arg: str) -> str:
    """A path as the data rules write it: from the project root, named in any case (#277), with forward slashes."""
    path = Path(arg)
    if path.is_absolute():
        parts, root = path.resolve().parts, project.parts
        if [fold(part) for part in parts[:len(root)]] == [fold(part) for part in root]:
            arg = Path(*parts[len(root):]).as_posix()
    arg = posixpath.normpath(arg.replace("\\", "/"))
    return "" if arg == "." else arg


def registered(project: Path, plan) -> list:
    """The paths that the data register of a plan names, as the data rules write them."""
    rows = rows_of(plan["body"], "## Data register", 6, []) if plan else []
    return [path for path in (data_path(project, row[0].strip("`\"'*~<> ")) for row in rows) if path]


def within(path: str, place: str) -> bool:
    """True when a path, as data_path writes it, is place or is under it.

    The place "" is the project root, so it covers no path outside the project:
    none that starts with ../ and none that is absolute (#224, review finding 1).
    """
    if place == "":
        return not (path == ".." or path.startswith("../") or posixpath.isabs(path) or ntpath.isabs(path))
    return path == place or path.startswith(place + "/")


def same_level(a, b) -> bool:
    """Levels are compared without regard to case; no level (None) is a level of its own."""
    return a is None and b is None or a is not None and b is not None and a.casefold() == b.casefold()


def data_decisions(project: Path):
    """Every decision of the human that a coding agent reads data it is not cleared for (P12).
    One decision is one file, .cg-docs/approvals/data.<digest>.json."""
    found = [record_at(path) for path in sorted((project / ".cg-docs" / "approvals").glob("data.*.json"))]
    return [record for record in found if all(isinstance(record.get(key), str)
                                              for key in ("reads", "agent", "name", "time"))]


def decision_for(decisions, found: dict, agent: str):
    """The decision that covers one file: for this agent, for the file or a folder
    above it, and for the level the file has now. A new level asks for a new decision."""
    for record in decisions:
        if (record["agent"].casefold() == agent.casefold() and same_level(record.get("level"), found["level"])
                and within(found["path"], record["reads"])):
            return record
    return None


def approve_reads(project: Path, args) -> int:
    """Record that the human lets a coding agent read data it is not cleared for: the place,
    the agent, the level it had, their reply word for word, who gave it and when."""
    config, stops = read_config(project)
    stops = stops + rule_problems(config, project)
    if stops:
        return say(stops, "stop")
    if not args.agent:
        print("give --agent with the name of this coding agent, as tier takes it")
        return 2
    refused, name, email = the_yes(project, args.reply)
    if refused:
        return say(refused)
    for arg in args.reads:
        found = clearance(project, config or {}, data_path(project, arg), args.agent)
        shown = found["path"] or "."
        if found["cleared"]:
            print(f"{shown} is cleared for {args.agent} ({found['why']}); there is nothing to record")
        elif decision_for(data_decisions(project), found, args.agent):
            print(f"already recorded: {args.agent} reads {shown}")
        else:
            key = "\n".join([found["path"], args.agent.casefold(), found["level"] or ""])
            record_path = (project / ".cg-docs" / "approvals"
                           / f"data.{hashlib.sha256(key.encode('utf-8')).hexdigest()[:16]}.json")
            record = {"reads": found["path"], "agent": args.agent, "level": found["level"],
                      "reply": args.reply, "name": name, "email": email, "time": now()}
            print(f"recorded: {args.agent} reads {shown}, which is not cleared ({found['why']})\n"
                  f"record: {write_record(project, record_path, record)}\nby: {name} <{email}>")
    return 0


def rule_paths(project: Path, config: dict) -> dict:
    """The data rules, each path as data_path writes it."""
    return {data_path(project, key): level for key, level in config.get("data", {}).items()}


def data_rules(project: Path, config=None):
    """The paths the project's data rules name, or a config's, which code never reads; a rule for the root names none
    (#228)."""
    data = ((read_config(project)[0] or {}) if config is None else config).get("data")
    return [key for key in rule_paths(project, {"data": data}) if key] if isinstance(data, dict) else []


def clearance(project: Path, config: dict, path: str, agent: str) -> dict:
    """Whether the recorded data rules let this coding agent read one file (P12).

    The rule for the file wins, then the rule for the nearest folder above it, in any case: macOS and Windows find
    a file whatever its case (#277). A file is cleared when its level is Public, or when approved-tools gives
    this agent that level or a more restricted one in classification-levels.
    """
    rules = rule_paths(project, config)
    over = [key for key in rules if within(fold(path), fold(key))]
    if not over:
        return {"path": path, "level": None, "cleared": False, "why": "no classification is recorded for it"}
    level = rules[max(over, key=lambda key: len(fold(key)))]  # the nearest, as folded; rule_problems stops a tie
    found = {"path": path, "level": level, "cleared": True, "why": f"its level is {level}"}
    if level.casefold() == "public":
        return found
    tools = {name.casefold(): (name, allowed) for name, allowed in config.get("approved-tools", {}).items()}
    if agent.casefold() not in tools:
        return {**found, "cleared": False, "why": f"its level is {level}, and no level is recorded for {agent}"}
    name, allowed = tools[agent.casefold()]
    order = [item.casefold() for item in config.get("classification-levels", [])]
    if level.casefold() == allowed.casefold():
        return {**found, "why": f"{name} may read {allowed}"}
    if level.casefold() not in order or allowed.casefold() not in order:
        return {**found, "cleared": False, "why": f"its level is {level}, and classification-levels does not "
                                                  f"rank it against what {name} may read ({allowed})"}
    if order.index(level.casefold()) < order.index(allowed.casefold()):
        return {**found, "why": f"{name} may read up to {allowed}"}
    return {**found, "cleared": False, "why": f"its level is {level}, above what {name} may read ({allowed})"}


def cmd_tier(args) -> int:
    """The risk level of a piece of work, from declared facts and never from an opinion.

    The agent declares every fact in FACTS as yes or no, the files the change
    touches and the data files it reads. Code adds the data rules and the file
    count. Any yes makes the tier elevated. A data file that is not cleared
    raises it until the human's decision to read it is recorded; after that,
    every run names the decision. With --report, code writes these lines as a
    record of the work report and names the reasons that stop the work until
    the human's yes is recorded: every reason in quick work, and on an approved
    plan those of ALWAYS_STOP, which no earlier approval covers.
    """
    project = project_from(args.project)
    if project is None:
        return 2
    config, stops = read_config(project)
    stops = stops + rule_problems(config, project)
    if stops:
        return say(stops, "stop")
    facts = pairs(args.fact, "--fact")
    if facts is None:
        return 2
    config, facts = config or {}, {name: value.lower() for name, value in facts.items()}
    reads, usage, touches = args.reads or [], [], args.touches or []
    report = report_at(project, args.report) if args.report else None
    if args.report and report is None:
        return 2
    if report and (why := held_back(project, report)):
        return say([why])
    plan = plan_of(project, report, True) if report else None  # a plan that is not approved covers nothing
    if plan or args.slice:  # the files of a slice are the plan's to say (P6)
        files = {row[0]: row[2] for row in rows_of(plan["body"], "## Slices", 5, [])} if plan else {}
        if args.slice not in files:
            usage.append(f"give --slice with the slice this work is on, and not --touches: '{args.slice or ''}' is "
                         f"no slice of the plan the work report names; its slices are: "
                         f"{', '.join(files) or 'none, until the human approves the plan as it now reads'}")
        touches = listed(project, files.get(args.slice, ""))
    if len(facts) < len(args.fact or []):
        usage.append("a fact is declared more than once; declare each fact once")
    usage += [f"'{name}' is not a fact; the facts are: {', '.join(FACTS)}" for name in facts if name not in FACTS]
    usage += [f"--fact {name} must be yes or no" for name, value in facts.items() if value not in ("yes", "no")]
    usage += [f"declare --fact {name}=yes or --fact {name}=no; a yes means {meaning}"
              for name, meaning in FACTS.items() if name not in facts]
    if not touches and not args.slice:
        usage.append("give --touches once for each file the change will create, change or delete")
    if not reads or ("none" in reads and len(reads) > 1):
        usage.append("give --reads once for each data file the work will open or that code it runs will read, "
                     "or --reads none alone when there is none")
    elif reads != ["none"] and not args.agent:
        names = ", ".join(sorted(config.get("approved-tools", {})))
        usage.append("give --agent with the name of this coding agent, as setup recorded it"
                     + (f": {names}" if names else ""))
    if usage:
        for line in usage:
            print(line)
        return 2
    # No check runs past this stop, so the review could not start: the action waits for the final report (#298, D736).
    others = [c for row in rows_of(plan["body"], "## Slices", 5, []) if row[0] != args.slice for c in re.findall(
        r"\bC\d+\b", row[3])] if plan and facts["irreversible"] == "yes" else []
    ran = runs(project, report) if others else {}
    if others and all((ran.get(c) or {}).get("verdict") == "verified" for c in others) and not any(
            verdict for _, _, verdict in standing(project, report, "review")):
        return say(["nothing is recorded: the other slices are done, so nothing but the review and the final report is "
                    "left, and no check runs past this stop until the human's yes. Leave the action undone, and go on "
                    "with the close and the review (section 6 of the work playbook). Run this line again when you "
                    "write the final report, which asks for the action in its one question"])
    # A folder that is read is read with every file in it, so each rule below it is checked too, in any case (#224, #277).
    places, rules = [] if reads == ["none"] else [data_path(project, r) for r in reads], rule_paths(project, config)
    places += sorted({key for place in places for key in rules if fold(key) != fold(place) and within(
        fold(key), fold(place))} - set(places))
    data = [clearance(project, config, place, args.agent) for place in places]
    decisions = data_decisions(project)
    for d in data:
        made = None if d["cleared"] else decision_for(decisions, d, args.agent)
        d["decision"] = made and {key: made.get(key) for key in ("name", "time", "reply")}
    files = sorted({data_path(project, f) for f in touches})
    reasons = [f"{name}: {FACTS[name]}" for name in FACTS if facts[name] == "yes"]
    reasons += [f"data: {d['path']} is not cleared for {args.agent}" for d in data
                if not d["cleared"] and not d["decision"]]
    if len(files) > MAX_FILES:
        reasons.append(f"size: the change touches {len(files)} files, more than {MAX_FILES}")
    state = {"tier": "elevated" if reasons else "low", "reasons": reasons, "data": data, "files": files,
             "facts": {name: facts[name] for name in FACTS}}
    if report:  # the start of a slice, or of quick work: what was declared, and what had changed before it
        # The plan's approval covers a data file its register lists; one it does not list stops (review of #227).
        unlisted = {f"data: {d['path']} is not cleared for {args.agent}" for d in data
                    if not covers(registered(project, plan), d["path"])}
        state["stop"] = [r for r in reasons if plan is None or r.split(":")[0] in ALWAYS_STOP or r in unlisted]
        kept = {key: state[key] for key in ("tier", "reasons", "stop", "files", "facts")}
        if not first_tier(project, report, True):
            kept["run-digest"] = sha_of(profile(project)[0] or "")
        commit = git(project, "rev-parse", "--verify", "-q", "HEAD")
        state["record"] = add_record(project, report, "tier", {
            "kind": "tier", "slice": args.slice, **kept, "commit": commit, "before": {
                name_key(name): held for name, held in digests(project, changed_files(project, commit or EMPTY_TREE)
                                                                or []).items()},
            "data": [{key: d[key] for key in ("path", "level", "cleared")} for d in data]})
    if args.json:
        print(json.dumps(state, indent=2, sort_keys=True))
        return 0
    shown = [f"{d['path']}{'=' + d['level'] if d['level'] else ''}: "
             f"{'cleared' if d['cleared'] else 'not cleared'} ({d['why']})"
             + (f"; read on the decision of {d['decision']['name']}, {d['decision']['time'][:10]}"
                if d["decision"] else "") for d in data]
    print(f"tier: {state['tier']}\nreasons: {'; '.join(reasons) or 'none'}\n"
          f"data: {'; '.join(shown) or 'none'}\nfiles: {len(files)}")
    alone = [f for f in unheld(project, files) if os.path.lexists(project / f)]
    if alone and facts["irreversible"] == "no":  # an agent deleted such a file as "in git's history" (#298)
        print(f"no copy: no commit holds {', '.join(alone)} as it now stands. If the change deletes or replaces it, that "
              "cannot be undone: run this line again with irreversible=yes")
    if report:
        print(f"stop: {'; '.join(state['stop']) or 'none'}\nrecord: {state['record']}")
        if state["stop"] and not any(r.startswith("data: ") for r in state["stop"]):  # a yes to Risk answers it (#260)
            print(f"ask: when you ask the human for this yes, show what '## Risk' in {report['path']} says, as the "
                  f"file reads, and name that path, so that they can open the text they approve")
    return 0


# ---------------------------------------------------------------- evidence and guard

def report_at(project: Path, arg: str):
    """The work report a path names, as read_artifact reads it. When it names none, a line says so."""
    at = artifact_at(project, arg)
    if at and at[1] == "work-report":
        return read_artifact(at[0], "work-report", project)
    print(f"not a work report of this project: {arg}")


def plan_of(project: Path, report: dict, in_force: bool = False):
    """The plan a work report names under `plan`, or None. With in_force, only a plan that work may go on under:
    the human approved it as it now reads, on the intent it still has, and it is not finished."""
    at = artifact_at(project, str(report["fields"].get("plan") or ""))
    plan = read_artifact(at[0], "plan", project) if at and at[1] == "plan" else None
    live = plan and plan["status"] in ("approved", "in-progress") and is_approved(project, plan) and not intent_moved(
        project, plan)
    return plan if live or not in_force else None


def listed(project: Path, cell: str):
    """The files a slice lists in its Files cell: paths, folders or patterns, apart by commas or spaces."""
    parts = (part.strip("`\"'") for part in re.split(r"[\s,;]+|<br\s*/?>", cell))
    return [data_path(project, part) for part in parts if part]


def covers(names, path: str) -> bool:
    """True when a path is one of the names, is under one that is a folder, or fits one that is a pattern, as written
    or folded, on every system: macOS and Windows find a file whatever its case (#277)."""
    return any(within(fold(path), fold(name)) or fnmatch.fnmatchcase(path, name) or fnmatch.fnmatchcase(
        fold(path), fold(name)) for name in names)


def new_files(project: Path):
    """The files that git neither holds nor ignores, outside .cg-docs/; None when git cannot say."""
    found = git(project, "ls-files", "-z", "--others", "--exclude-standard")
    return None if found is None else {name for name in found.split("\0") if name and not name.startswith(".cg-docs/")}


def changed_files(project: Path, base: str = "HEAD"):
    """Every file that differs from a commit, new files too, outside .cg-docs/; None when git cannot say."""
    known, new = git(project, "diff", "--name-only", "--no-renames", "--relative", "-z", base, "--"), new_files(project)
    if known is None or new is None:
        return None
    return sorted({name for name in known.split("\0") if name and not name.startswith(".cg-docs/")} | new)


def digests(project: Path, names) -> dict:
    """A digest of each named file as it now is, so that code can tell later whether it changed.
    A data file can be large, so it is read a block at a time."""
    found = {}
    for name in names:
        held = hashlib.sha256()
        try:
            with open(project / name, "rb") as handle:
                for block in iter(lambda: handle.read(1 << 20), b""):
                    held.update(block)
            found[name] = held.hexdigest()[:16]
        except OSError:
            found[name] = "gone"
    return found


def name_key(name: str) -> str:
    """How the tier record names a file it did not declare: by a digest, so no name of a file the work
    does not touch, a data file named after a person among them, is written down (review of #227)."""
    return sha_of(name)[7:23]


def first_tier(project: Path, report: dict, whole: bool = False, before: str = "") -> dict:
    """The commit the work began on: the one the first tier record of this slice holds, so that a commit
    in the slice hides nothing from guard (review of #227); before a first commit, the empty tree.
    With whole, the commit the first slice began on: what a verifier compares the whole change with.
    With before, the name of a record: the slice in force when that record was written."""
    tiers = [r for p, r in records(project, report, "tier") if not before or p.name < before][:1 if whole else None]
    while len(tiers) > 1 and tiers[-2].get("slice") == tiers[-1].get("slice"):  # back to the start of this slice
        tiers.pop()
    return tiers[-1] if tiers else {}


def base_of(project: Path, report: dict, whole: bool = False, before: str = "") -> str:
    tier = first_tier(project, report, whole, before)
    return (tier.get("commit") if tier else git(project, "rev-parse", "--verify", "-q", "HEAD")) or EMPTY_TREE


def changes(project: Path, report: dict, base: str, boundary=None):
    """The change, earlier edits left alone, and earlier edits the work changed again (#272)."""
    whole = boundary is None
    files = changed_files(project, base) if whole else boundary
    before = first_tier(project, report, whole).get("before")
    if files is None or not before:
        return files, [], [], 0
    # Restoring a file to the commit is a change too. The record keeps only a key for its name.
    tracked = (git(project, "ls-tree", "-r", "--name-only", "-z", base, "--", ".") or "").split("\0")
    earlier = {name for name in files + tracked if name and (name_key(name) in before or name in before)}
    # A late declaration cannot take a file out of review. Guard checks only this slice's boundary.
    declared = declared_files(project, report) if whole else ()
    same = {name for name, digest in digests(project, earlier).items()
            if digest in (before.get(name_key(name)), before.get(name)) and not covers(declared, name)}
    return sorted((set(files) | earlier) - same), sorted(same), sorted(earlier - same), len(before) - len(earlier)


def slice_files(project: Path, plan: dict):
    return [name for row in rows_of(plan["body"], "## Slices", 5, []) for name in listed(project, row[2])]


def declared_files(project: Path, report: dict):
    names = {name for _, tier in records(project, report, "tier") for name in tier.get("files") or []}
    plan = plan_of(project, report)
    return names.union(slice_files(project, plan)) if plan else names


def run_files(project: Path, report: dict):
    """Watch declared files and untracked files (marked ? by git), including logs left by checks."""
    names = declared_files(project, report)
    names.update(profile(project)[1])
    paths = git(project, "ls-files", "-t", "-z", "--cached", "--others", "--exclude-standard") or ""
    return digests(project, [name for row in paths.split("\0") if (name := row[2:]) and not name.startswith(".cg-docs/")
                             and (row[0] == "?" or covers(names, name)) and (project / name).is_file()])


def run_writes(project: Path, report: dict, before, approved: bool) -> dict:
    """Saving the same bytes cannot make a hand edit count as an approved result.
    A deletion, failure or other command cancels the last writer's claim on changed bytes."""
    after = run_files(project, report)
    return {name_key(name): after.get(name) if approved else None
            for name in sorted(before.keys() | after.keys()) if before.get(name) != after.get(name)}


def original_run(project: Path, report: dict, command: str) -> bool:
    """An older record cannot vouch for the Run command."""
    if first_tier(project, report, True).get("run-digest") == sha_of(command):
        return True
    print("Cannot confirm this is the Run command the work began with. What it writes does not count. "
          "Run the checks again.", flush=True)
    return False


def work_state(project: Path, report: dict, declared, base: str, pending=None) -> str:
    """Count an output again as soon as it differs from the last approved write (#295).
    Include writes of the command whose record is still being built."""
    writes = {key: value for _, r in records(project, report, "any") for key, value in (r.get("writes") or {}).items()}
    writes.update(pending or {})
    changed = digests(project, [name for name in changed_files(project, base) or [] if covers(declared, name)])
    held = {name: digest for name, digest in changed.items() if digest != writes.get(name_key(name))
            or name.lower().endswith(CODE_FILES) or re.search(TEST_FILE, name, re.I)}
    return "sha256:" + hashlib.sha256(json.dumps(held, sort_keys=True).encode("utf-8")).hexdigest()


def records(project: Path, report: dict, kind: str):
    """The records of one kind that code wrote for a work report, oldest first, as (path, record). A
    record is one file under .cg-docs/evidence/<the work report's name>/, named by its number."""
    folder = project / ".cg-docs" / "evidence" / Path(report["name"]).stem
    found = [(path, record_at(path)) for path in sorted(folder.glob("*.json"))]
    return [(path, record) for path, record in found if kind in ("any", record.get("kind"))]


def add_record(project: Path, report: dict, label: str, record: dict) -> str:
    """Write one more record for a work report, and never over another. Returns its path."""
    record = {"report": report["path"], **record, "time": now()}
    name = f"{len(records(project, report, 'any')) + 1:04d}-{re.sub(r'[-:]', '', record['time'])}-{label}.json"
    return write_record(project, project / ".cg-docs" / "evidence" / Path(report["name"]).stem / name, record)


def runs(project: Path, report: dict) -> dict:
    """The newest record of each check that ran: under its ID when the plan declares it, else under its command."""
    return {r.get("check") if r.get("label") == "declared" else r.get("command-digest"): r
            for _, r in records(project, report, "check")}


def tier_of(project: Path, report: dict):
    """The newest tier record of a work report as (path, record, digest, yes), or None. yes says
    whether the human's yes to that record is on file: to that file and to what it holds, since
    two records of one second hold the same text."""
    found = records(project, report, "tier")
    if not found:
        return None
    name, digest = found[-1][0].relative_to(project).as_posix(), text_hash(found[-1][0].read_text(encoding="utf-8"))
    return (*found[-1], digest, answer_to(approvals(project, report), name, digest) == "yes")


def answer_to(found, name: str, digest: str):
    """The human's answer to the stop of one tier record, from approval records: yes once a yes is on file, from
    approve_stop or from a part of the final reply (R100); else the newest no; else None."""
    said = [x.get("answer", "yes") for a in found for x in [a, *(a.get("actions") or [])]
            if isinstance(x, dict) and x.get("tier") == name and x.get("hash") == digest]
    return "yes" if "yes" in said else said[-1] if said else None


def unanswered_irreversible(project: Path, report: dict, earlier_only: bool = False) -> str:
    """The newest tier record for an action that cannot be undone and has no reply, or an empty string."""
    tiers = records(project, report, "tier")
    found = approvals(project, report)
    for path, tier in reversed(tiers[:-1] if earlier_only else tiers):
        if any(str(s).startswith("irreversible") for s in tier.get("stop") or []):
            name = path.relative_to(project).as_posix()
            if answer_to(found, name, text_hash(path.read_text(encoding="utf-8"))) is None:
                return name
    return ""


def open_stop(project: Path, report: dict):
    """What keeps a piece of work from going on, or None: no risk computed for it yet, or a stop
    of its newest tier record that the human has not said yes to. No check is recorded past it."""
    if why := held_back(project, report):
        return why
    held = tier_of(project, report)
    if held is None:
        return "no risk is computed for this work yet; run tier with --report first"
    if held[1].get("stop") and not held[3]:
        return (f"this work stops for the human's yes ({'; '.join(held[1]['stop'])}). Write under '## Risk' in the "
                f"work report what will be done, show it as the file reads, with the path of the work report, ask, "
                f"and end your turn. Record their reply with: approve {report['path']} --stop --reply")
    return None


def approve_stop(project: Path, report: dict, reply: str) -> int:
    """Record the human's yes to go on past a stop of tier: their reply word for word, who gave it, when, the tier record
    it answers, and what the work report said under Risk. The yes holds for that record alone: the next stop asks again."""
    held = tier_of(project, report)
    recorded = held[0].relative_to(project).as_posix() if held and held[3] else ""
    if recorded and re.match(SAYS_NO, reply.strip().lower()):
        return say([f"the human now says no. Do not take the action. Write the human's no in the work report {report['path']}."])
    if not held or not held[1].get("stop") or recorded:
        if earlier := unanswered_irreversible(project, report, earlier_only=True):
            yes = f"The yes on file belongs to {recorded}. " if recorded else ""
            return say([f"the earlier stop in {earlier} still needs a reply for an action that cannot be undone. "
                        f"{yes}If the human already said no, leave the action out. To ask for it, run tier again and ask again."])
        if not recorded:
            print("nothing stops this work: its newest tier record names no reason that needs the human's yes, so "
                  "there is nothing to record")
            return 0
    refused, name, email = the_yes(project, reply)
    if recorded:
        if refused:
            return say(refused)
        print(f"already recorded: the human's yes to the stop in {recorded}")
        return 0
    path, tier, digest, _ = held
    if any(reason.startswith("data: ") for reason in tier["stop"]):  # a yes to the contract opens no file (P12)
        refused.append("a data file that is not cleared stops this work, and a yes to the contract does not open it; "
                       "record the human's decision to read it with approve --reads, or leave the file out, and run "
                       "tier again")
    asked = section(report["body"], "## Risk")
    if not asked.strip() or unfilled("work-report", asked):
        refused.append("the work report does not say under '## Risk' what the human is asked to say yes to; write "
                       "it there, show it to them as the file reads, with the path of the work report, and ask again")
    if refused:
        return say(refused)
    record = {"artifact": report["path"], "tier": path.relative_to(project).as_posix(), "hash": digest, "reply": reply,
              "name": name, "email": email, "time": now(), "text": asked}
    target = (project / ".cg-docs" / "approvals"
              / f"{Path(report['name']).stem}.{digest[7:23]}.{len(approvals(project, report)) + 1}.json")
    print(f"recorded: the human's yes to {'; '.join(tier['stop'])}\nrecord: {write_record(project, target, record)}\n"
          f"by: {name} <{email}>")
    return 0


def final_of(project: Path, report: dict):
    """The final report of work on a plan (#267, R74), or None for quick work and for a report written before S31, which
    hold no row D1 or A1 under `## Decisions`. Its rows by ID; the digest of that list, which the reply is recorded
    against; whether the final report is written; whether a plain yes or "confirm all" holds for the list as it reads;
    and the actions that cannot be undone: A1, A2 and so on, the tier records that stop for one, oldest first."""
    rows = {row[0].strip("`*★ "): " ".join(row) for row in table_rows(report["body"], "## Decisions") if row}
    rows = {rid: row for rid, row in rows.items() if re.fullmatch(r"[DA]\d+", rid)}
    if not report["fields"].get("plan") or not rows:
        return None
    listed, told, found = section(report["body"], "## Decisions"), section(report["body"], "## Final report"), \
        approvals(project, report)
    actions = []
    for path, tier in records(project, report, "tier"):
        stops = tier.get("stop") or []
        if any(str(s).startswith("irreversible") for s in stops):
            name, digest = path.relative_to(project).as_posix(), text_hash(path.read_text(encoding="utf-8"))
            actions.append({"id": f"A{len(actions) + 1}", "tier": name, "file": path.name, "hash": digest,
                            "data": any(str(s).startswith("data: ") for s in stops),
                            "answer": answer_to(found, name, digest)})
    digest, plan = text_hash(listed), plan_of(project, report)
    now_reads = text_hash(plan["body"]) if plan else ""
    # The newest reply counts: a change the human asks for after a yes to the same list takes that yes back, and so does
    # a plan that reads otherwise since (D707). A reply on record without a plan holds while the plan was never amended.
    last = ([r for r in found if r.get("kind") == "final-reply" and r.get("hash") == digest and (
        r.get("confirms") or r.get("changes"))] or [{}])[-1]
    given = {last["plan-hash"]} if "plan-hash" in last else {r.get("hash") for r in approvals(project, plan)} if plan else set()
    declared = {row[0] for row in rows_of(plan["body"], "### Checks", 4, [])} if plan else ()
    return {"rows": rows, "digest": digest, "listed": listed, "actions": actions,
            "written": bool(told.strip()) and not unfilled("work-report", told) and not all(map(filler, told.splitlines())),
            "confirmed": bool(last.get("confirms")) and given <= {now_reads},
            "stale": any(run.get("plan-hash", now_reads) != now_reads  # a check of an amended plan runs again before a reply
                         for cid, run in runs(project, report).items() if cid in declared)}


def final_gaps(project: Path, report: dict, final: dict):
    """What the decisions list leaves out of the records, or numbers otherwise (R106): each finding of the review that
    is P0 or P1 or that route decided, cited by its ID or its pointer, in a row marked ★★ when it is decided amend or
    dispute, an amend's a proposed amendment, and in `## Final report` with ★★ before any other finding (#271); each
    finding of the newest ownership verdict, by O1, O2 and so on or its pointer, and of record that route decided, by K1;
    and each action that waits, by its number and its tier record. For work on a plan with predictions (#233), the final
    report names each by its ID and holds the table of verdicts as the record now reads, and each flag of record has a
    decision (D2, D5, D6), or goes to the human, cited there as a flag of ownership is (R3, R7 of the review)."""
    def cited(ref, where, rows="\n".join(final["rows"].values())):  # in a row: the text above the table names F1, O1
        return re.search(rf"\b{ref}\b", rows) or where and where in rows
    found, signed = review_of(project, report)[1], review_of(project, report, "sign-off")[1]
    gaps = [f"{f['id']} ({f['priority']}, {f['verifier']}) is not cited under '## Decisions' by its ID or its pointer"
            for f in found + signed if (f["priority"] in ("P0", "P1") and f["id"][0] == "F" or f["decision"])
            and not cited(f["id"], f["where"])]
    gaps += [f"{f['id']} is decided {f['decision']}: cite it in a row with ★★ in its Decision or action cell" + (
        " that says proposed amendment" * (f["decision"] == "amend")) for f in found if f["decision"] in OWN and not any(
            "★★" in row and cited(f["id"], f["where"], row) and (f["decision"] != "amend" or "proposed amendment" in
                                                                 row.lower()) for row in final["rows"].values())]
    other, told = "|".join(f["id"] for f in found if f["decision"] not in OWN) or "(?!)", section(
        report["body"], "## Final report").splitlines()  # read up to the first unmarked line that names another finding
    told = told[:next((n for n, line in enumerate(told) if "★★" not in line and re.search(rf"\b(?:{other})\b", line)),
                      len(told))]
    gaps += [f"{f['id']} is decided {f['decision']}: cite it in '## Final report' on a line with ★★, before any "
             f"unmarked line that names another finding" for f in found if f["decision"] in OWN and not any(
                 "★★" in line and re.search(rf"\b{f['id']}\b", line) for line in told)]
    gaps += [(f"{f['id']}, a finding of the ownership verdict," if f["id"][0] == "O" else f"{f['id']} ({f['priority']}, "
              f"{f['verifier']}) goes to the human and") + f" is not cited under '## Decisions' by {f['id']} or its pointer"
             for f in signed if to_human(f) and not cited(f["id"], f["where"])]
    plan, told = plan_of(project, report), section(report["body"], "## Final report")
    left = set() if final["confirmed"] else {key for _, r in records(project, report, "any") for key, held in [
        *dict.fromkeys(r.get("wrote") or [], True).items(), *(r.get("writes") or {}).items(), *(r.get("outputs") or {}).items()]
        if (held["runs"][1] if isinstance(held, dict) else held)}  # each file that a recorded run left there
    gaps += [f"{name}, a result that a recorded run of this work left in the project, is gone: run its command again and "
             f"leave the file there for the human, or ask for the list that names it to be amended"
             for name in profile(project)[1] + registered(project, plan)  # an agent had deleted `effect.csv` (#298, D723)
             if left & {name, name_key(name)} and not (project / name).exists()]
    expected = predictions(plan["body"]) if plan else None
    if expected is not None:  # #233: work on a plan with predictions; one approved before them keeps the rules it had
        gaps += [f"{e}, a prediction of the plan, is not set beside its result in '## Final report'" for e in expected
                 if not re.search(rf"\b{e}\b", told)]
        rows = [[" ".join(bare(cell).split()) for cell in row[:4]] for row in table_rows(report["body"], "## Final report")]
        gaps += [f"the table of verdicts in '## Final report' has no row for the verifier {v['verifier']} at the {s} stage "
                 f"as the record holds it; paste what conformance --table prints" for s, v, g in record_rows(project, report)
                 if [s, v["principle"].lower(), v["verifier"].lower(), (g["verdict"] if g else "no verdict").lower()]
                 not in rows]
        gaps += [f"{f['id']} ({f['priority']}, {f['verifier']}) has no decision: fix what it names by writing the record and "
                 f"run the verifiers of sign-off once more, or accept or drop it with route --stage sign-off --decide"
                 for f in signed if not to_human(f) and not f["decision"]]
        gaps += [(f"{f['id']}, a flag of ownership, is not cited in '## Final report': bring the final report up to date "
                  f"with each row you add" if f["id"][0] == "O" else f"{f['id']} ({f['priority']}, {f['verifier']}) is not "
                  f"cited in '## Final report' among the findings of P0 or P1 still unfixed") for f in signed
                 if to_human(f) and not re.search(rf"\b{f['id']}\b", told)]  # R7, R3 of #233's review
        rules, mapped = data_rules(project), profile(project)[1]  # #274: each decimal or share of a result, held to
        for line in told.splitlines():  # an output of the outputs map that its line names, in backticks or in prose
            ids, names = [e for e in expected if re.search(rf"\b{e}\b", line)], [m.group(1) for m in re.finditer(
                FILE_NAME, line, re.I) if data_path(project, m.group(1)) in mapped]
            words = re.sub(r'"[^"]*"|“[^”]*”|‘[^’]*’|«[^»]*»|`[^`]*`|' + FILE_NAME, " ", line, flags=re.I)  # no result
            gaps += [f"{', '.join(ids)}: the result {n} is not in {', '.join(names)}, the output its line names; write the "
                     f"result as the output holds it, or put a number that is no result in quotes" for n in re.findall(
                         TYPED, words) if ids and names and not any(held(project, rules, n, name) for name in names)]
    for a in final["actions"]:
        if a["answer"] != "yes" and a["file"] not in final["rows"].get(a["id"], ""):
            gaps.append(f"{a['id']} is the action of the tier record {a['file']}, which waits; its row names that record")
    return list(dict.fromkeys(gaps + [f"{rid} names no tier record that stops for an action that cannot be undone as "
                                      f"{rid}" for rid, row in final["rows"].items() if rid[0] == "A" and not any(
                                          a["id"] == rid and a["file"] in row for a in final["actions"])]))  # once each


def amended_by(project: Path, report: dict, final: dict, plan) -> bool:
    """Whether the work proposes an amendment of its plan that waits for the plan's next yes (assumption 1 of #233,
    narrowed by R2 and S1 of its review): a finding decided amend, or a row that says proposed amendment and that no
    reply confirmed before the plan's newest yes: on another text of it, or by the time. Status lists it (#237, R1)."""
    newest = ((approvals(project, plan) if plan else []) or [{}])[-1]
    settled = {" ".join(row) for r in approvals(project, report) if r.get("kind") == "final-reply" and r.get("confirms") and (
        r["plan-hash"] != newest.get("hash") if r.get("plan-hash") else str(r.get("time", "")) <= str(newest.get("time", "")))
               for row in table_rows("## Decisions\n" + str(r.get("text", "")), "## Decisions") if row}
    return any(f["decision"] == "amend" for f in review_of(project, report)[1]) or any(
        "proposed amendment" in row.lower() and row not in settled for row in final["rows"].values())


def approve_final(project: Path, report: dict, final: dict, reply: str) -> int:
    """Record the human's one reply to the final report (R74, Q17), read part by part, a part ending at ; or a new
    line: a plain yes alone confirms every decision and lets every action go ahead but a read of data that is not
    cleared; "confirm all" confirms the decisions; `A1 yes` or `A2 no` decides an action by name; `D3: <change>` changes
    a decision, and `F2 fix` decides a finding, which route records (#271): neither confirms anything. Any other part,
    or a question, refuses the whole reply (R75)."""
    said, refused, changes, answers, confirms = reply.strip(), [], {}, {}, False
    waiting = {a["id"]: a for a in final["actions"] if a["answer"] != "yes"}
    parts = [part.strip() for part in re.split(r"[;\n]+", said) if part.strip()]
    whole = len(parts) == 1 and not the_yes(project, said)[0]
    if not said or re.search(r"[?¿]", said):
        refused.append(f'"{said}" is empty or asks something; answer it, then ask for the one reply again')
    for part in [] if refused or whole else parts:
        named = re.match(r"([AD]\d+(?:\s*(?:,|&|\band\b)\s*[AD]\d+)*)\b\s*[:\-–]?\s*", part, re.I)
        ids, rest = (re.findall(r"[AD]\d+", named.group(1).upper()), part[named.end():].strip()) if named else ([], "")
        word = "yes" if rest and not the_yes(project, rest)[0] else "no" if re.fullmatch(SAYS_NO + r"( yet)?", plain(rest)) \
            else None
        if re.sub(any_of(set(FILLER) - {"intent", "plan"}), " ", plain(part)).split() == ["confirm", "all"]:  # #286
            confirms = True
        elif len(ids) == 1 and ids[0][0] == "D" and rest and ids[0] in final["rows"]:
            changes[ids[0]] = rest
        elif ids and {i[0] for i in ids} == {"A"} and word and all(i in waiting for i in ids) and not any(
                answers.setdefault(i, word) != word for i in ids):
            refused += [f"{i} reads data that is not cleared, which no reply to the final report opens; record the "
                        f"human's decision to read it with approve --reads" for i in ids if word == "yes" and waiting[i]["data"]]
        elif re.match(r"F\d+\b", part, re.I):  # the human's decision on findings, which route records (#271)
            told = the_answer(project, part, [f["id"] for f in review_of(project, report)[1]], [])
            refused += told[1]
            changes.update(dict.fromkeys(told[0], part))
        else:
            refused.append(f'"{part}" is no part this final report takes: a plain yes alone, "confirm all", A1 yes, A2 '
                           f'no, D3: the change or F2 fix, for a decision, an action or a finding, each once')
    answers.update({i: "yes" for i, a in waiting.items() if whole and not a["data"]})
    asked = section(report["body"], "## Risk")
    if "yes" in answers.values() and (not asked.strip() or unfilled("work-report", asked)):
        refused.append("the work report does not say under '## Risk' what the human lets go ahead; write it there, "
                       "show it as the file reads, with the path of the work report, and ask again")
    more, name, email = who(project)
    refused += more + final_gaps(project, report, final) + [  # D3 of #233: INCONCLUSIVE with its note is a verdict
        f"{v['verifier']} ({v['principle']}) has given no verdict at sign-off on this work; start it as section 7 of the "
        f"work playbook says, record its verdict, then ask again" for _, v, g in standing(project, report, "sign-off") if not g]
    if refused:
        return say(refused)
    plan = plan_of(project, report)
    record = {"artifact": report["path"], "kind": "final-reply", "hash": final["digest"], "reply": reply, "name": name,
              "plan-hash": text_hash(plan["body"]) if plan else "",
              "email": email, "time": now(), "confirms": (whole or confirms) and not changes, "changes": changes,
              "actions": [{"id": i, "tier": waiting[i]["tier"], "hash": waiting[i]["hash"], "answer": answers[i]}
                          for i in sorted(answers)], "text": approved_text(final["listed"]), "risk": asked}
    folder, stem = project / ".cg-docs" / "approvals", Path(report["name"]).stem
    target = folder / f"{stem}.final.{len(list(folder.glob(stem + '.final.*.json'))) + 1}.json"
    print(f"recorded: the human's reply to the final report: the decisions "
          f"{'are confirmed' if record['confirms'] else 'wait'}" + "".join(f"; {i} {w}" for i, w in sorted(answers.items()))
          + "".join(f"; {i} changes" for i in changes) + f"\nrecord: {write_record(project, target, record)}\n"
          f"by: {name} <{email}>")
    if record["confirms"] and report["status"] == "completed" and plan and plan["status"] != "completed":
        close_plan(project, report)
    return 0


def close_plan(project: Path, report: dict) -> int:
    """Set the plan of a work report completed when the reply on record confirms the decisions of completed work, or say
    what keeps it open: at that reply, or after an action it let go ahead and that action's check (D707)."""
    plan, final, named = plan_of(project, report, True), final_of(project, report), plan_of(project, report)
    if named and named["status"] == "completed":
        print(f"plan: {named['path']} is completed already")
        return 0
    left = [held_back(project, report) or "the work report names no plan that is open and approved as it now reads"] * (not plan)
    left += [] if report["status"] == "completed" else ["the work report is not completed"]
    left += artifact_problems(project, report)[0]
    left += [] if final and final["confirmed"] else [
        "no reply confirms the decisions list as it now reads, on the plan as it now reads"]
    left += [f"{a['id']} waits for the human's reply" for a in (final or {"actions": []})["actions"] if a["answer"] is None]
    if plan and final and amended_by(project, report, final, plan):  # it stays open until the plan's next yes
        left.append("a proposed amendment waits for /cg plan")
    if left:
        print("\n".join(f"the plan stays open: {why}" for why in left))
        return 1
    set_front(project / plan["path"], {"status": "completed"}, project)
    print(f"plan: {plan['path']} is completed, since the reply confirms the decisions of the completed work")
    return 0


def cmd_close(args) -> int:
    """Close the plan of a work report on the reply on record; it records no reply."""
    project = project_from(args.project)
    report = report_at(project, args.report) if project else None
    return close_plan(project, report) if report else 2


def unproven(project: Path, report: dict):
    """What keeps a work report from being completed: completion follows from evidence, never from
    a status typed into the file (P4). Every check of its plan is verified; in quick work, one is."""
    stop, plan = open_stop(project, report), plan_of(project, report)
    declared = {row[0]: command_of(row[2]) or "" for row in rows_of(plan["body"], "### Checks", 4, [])} if plan else {}
    # A declared run counts under its own plan as it now reads, for the command it declares (review of #227; D707).
    text = text_hash(plan["body"]) if plan else None
    verified = {key for key, run in runs(project, report).items() if run.get("verdict") == "verified" and (
        run.get("label") != "declared" or plan and run.get("plan") == plan["path"] and run.get("plan-hash") in (None, text)
        and run.get("command-digest") == sha_of(declared.get(key, "")))}
    wanted = list(declared)
    problems = [stop] * bool(stop) + [f"check {cid} of the plan has no verified evidence on its text of now; run it with evidence {cid}"
                                      for cid in wanted if cid not in verified]
    if not plan and not verified:
        problems.append("no check is verified in the evidence of this work; run each check through evidence, and "
                        "with no verified check leave the status in-progress")
    return problems


def cmd_evidence(args) -> int:
    """Run a check and record that it ran: the command, the exit code, the verdict, a digest and
    two counts of what it printed, and the commit. What it printed is shown and never stored.

    A check ID runs the command the approved plan declares for it. Any other command is given
    with --run and labelled ad hoc. With neither, the records of the work report are listed.
    """
    project = project_from(args.project)
    report = report_at(project, args.report) if project else None
    if report and args.run and (args.check or args.rerun):
        print("give a check ID of the plan, or --run with another command, and not both")
    if report is None or (args.run and (args.check or args.rerun)):
        return 2
    plan = plan_of(project, report)
    checks = {row[0]: row[2] for row in rows_of(plan["body"], "### Checks", 4, [])} if plan else {}
    if not args.check and not args.run and not args.rerun:
        held, text = runs(project, report), text_hash(plan["body"]) if plan else ""
        for path, r in records(project, report, "any"):
            print(f"{path.name}: " + (f"tier {r.get('tier')}; stop: {'; '.join(r.get('stop') or []) or 'none'}"
                                      if r.get("kind") == "tier" else
                                      f"{r.get('check')} ({r.get('label')}), exit {r.get('exit', r.get('exits'))}, "
                                      f"{r.get('verdict')}: {r.get('command')}"))
        for row in rows_of(plan["body"], "## Slices", 5, []) if plan else []:
            print(f"{row[0]}: " + "; ".join(f"{cid} {held[cid]['verdict'] if cid in held else 'not run'}" + (
                ", before the plan changed: run it again" if held.get(cid, {}).get("plan-hash", text) != text else "")
                for cid in re.findall(r"C\d+", row[3])))
        return 0
    refused, wanted = [open_stop(project, report)], [args.check] if args.check else list(checks) * args.rerun
    unclear = [cid for cid in wanted if cid in checks and command_of(checks[cid]) is None]
    if (args.check or args.rerun) and plan is None:
        refused.append("this work report names no plan, so no check is declared for it; give the command with "
                       "--run, and it is recorded as ad hoc")
    elif (args.check or args.rerun) and not plan_of(project, report, True):
        refused.append(f"the plan {plan['path']} is {plan['status']}, so no check of it runs")
    elif args.check and args.check not in checks:
        refused.append(f"{args.check} is not a check of the approved plan, whose checks are {', '.join(checks)}; any "
                       f"other command is given with --run and recorded as ad hoc")
    elif unclear:
        refused.append(f"the Command cell of {unclear[0]} is not one text in backticks, so what it runs is not "
                       f"clear; that is a change to the plan, an amendment the human approves")
    if any(refused):
        return say(filter(None, refused))
    if args.rerun:
        return rerun(project, report, plan, {cid: command_of(checks[cid]) for cid in wanted})
    command = args.run or command_of(checks[args.check])  # the command is what the plan holds in backticks
    made = new_files(project) or set()  # the files a run makes are kept by a digest of their names, for guard
    run, mapped = profile(project)
    approved = bool(args.check) or command == run and original_run(project, report, command)
    before = run_files(project, report)
    done = shell(command, project)
    printed = done.stdout + done.stderr
    sys.stdout.buffer.write(printed + b"\n" * (printed[-1:] not in (b"", b"\n")))
    sys.stdout.buffer.flush()
    verdict = (args.verdict or ("verified" if done.returncode == 0 else "not verified")).replace("-", " ")
    writes = run_writes(project, report, before, approved and verdict == "verified")
    sha = "sha256:" + hashlib.sha256(printed).hexdigest()
    record = {"kind": "check", "check": args.check or "ad hoc", "label": "declared" if args.check else "ad hoc",
              **({"plan": plan["path"], "plan-hash": text_hash(plan["body"])} if args.check else {}),
              "command": command[:300], "command-digest": sha_of(command),
              "exit": done.returncode, "verdict": verdict,
              "output": {"digest": sha, "lines": printed.count(b"\n"), "bytes": len(printed)},
              "wrote": [name_key(name) for name in sorted((new_files(project) or set()) - made)],
              # each output of the map as the run left it, so that repro need not guard what a run wrote (#230)
              "outputs": {output_key(name, mapped): held[1] for name, held in snapshot(project, mapped).items() if held},
              "commit": git(project, "rev-parse", "--short", "HEAD") or "none",
              "writes": writes, "state": work_state(project, report, tier_of(project, report)[1].get("files") or [],
                                                     base_of(project, report), writes)}
    print(f"check: {record['check']} ({record['label']})\nexit: {done.returncode}\nverdict: {verdict}\n"
          f"output: {record['output']['lines']} lines, {len(printed)} bytes, {sha}\n"
          f"record: {add_record(project, report, args.check or 'ad-hoc', record)}")
    return 0 if verdict == "verified" else 1


def said(text: str):
    """(number, heading, line) for each line of a work report in which the agent can make a claim (#231): none of its
    frontmatter, none the template holds as it stands, none under "## Asked", which holds the human's words, and no
    heading, header or rule of a table, fenced code or HTML comment."""
    fixed = {line.strip() for line in (CG_DIR / "templates" / "work-report.md").read_text(encoding="utf-8").splitlines()}
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    lines, heading, fenced, rule = text.splitlines(), "", False, r"\|?[\s:|-]*-[\s:|-]*\|?"
    head = text[:text.find("\n---\n", 3) + 1].count("\n") + 1 if text.startswith("---\n") else 0
    for n, line in enumerate(lines, 1):
        fence = line.lstrip().startswith(("```", "~~~"))
        fenced = fenced != fence
        heading = line.strip() if re.match(r"#{1,6} ", line) and not fenced else heading
        if n > head and not (fence or fenced or line.startswith("#") or heading == "## Asked" or line.strip() in fixed
                             or re.fullmatch(rule, line.strip()) or n < len(lines) and re.fullmatch(rule, lines[n].strip())):
            yield n, heading, line


def line_at(text: str, pattern: str) -> int:
    """The number of the first line of a text that a pattern finds, else 1."""
    return next((n for n, line in enumerate(text.splitlines(), 1) if re.search(pattern, line)), 1)


def current(project: Path, report: dict, path: Path, record: dict, pending=None) -> bool:
    """True when the record of a run holds the files as they now are: the files of the slice in force when it ran, from
    the commit that slice began on (#230); for repro, the whole change. A run on another state proves nothing now."""
    if record.get("kind") == "repro":
        return record.get("state") == seen(project, report)
    tier = ([r for p, r in records(project, report, "tier") if p.name < path.name] or [{}])[-1]
    return record.get("state") == work_state(project, report, tier.get("files") or [],
                                             base_of(project, report, before=path.name), pending)


def rerun(project: Path, report: dict, plan: dict, wanted: dict) -> int:
    """A verifier reruns the checks of the plan itself (P4, #230): each command as the approved plan declares it, on
    the files as they now are. The record is the verifier's, apart from the evidence of the work, and holds no line of
    what a check printed, which is never shown either (P12). Each check is compared with the work's newest run of it
    and the state of the files that run covered; then code names what a rule can find of P4 (VERIFY)."""
    at_profile, (run, _), made = ".cg-docs/verification.md", profile(project), new_files(project) or set()
    texts = {name: (project / name).read_text(encoding="utf-8", errors="replace") if (project / name).is_file() else ""
             for name in (plan["path"], report["path"], at_profile)}
    rules = {rule: (pattern, fix) for rule, _, pattern, fix in VERIFY}
    newest = {r.get("check"): (p, r) for p, r in records(project, report, "check") if r.get("label") == "declared"
              and r.get("plan") == plan["path"] and r.get("command-digest") == sha_of(wanted.get(r.get("check")) or "")}
    results, found, writes = {}, [], {}
    for cid, command in wanted.items():
        before = run_files(project, report)
        done = shell(command, project)
        writes.update(run_writes(project, report, before, not done.returncode))
        printed, (path, work) = done.stdout + done.stderr, newest.get(cid, (None, None))
        sha, row = "sha256:" + hashlib.sha256(printed).hexdigest(), line_at(texts[plan["path"]], f"^[|] *{cid} *[|]")
        at = f"{plan['path']}:{row}"
        results[cid] = {"exit": done.returncode, "output": {"digest": sha, "lines": printed.count(b"\n"),
                                                            "bytes": len(printed)}, "work": None}
        if work:
            now = current(project, report, path, work, writes)
            results[cid]["work"] = {"record": path.relative_to(project).as_posix(), "exit": work.get("exit"),
                                    "verdict": work.get("verdict"), "same-output": (work.get("output") or {}).get(
                                        "digest") == sha, "on": "the files as they now are" if now else
                                    "an earlier state of its files"}
        rule = "fails" if work and done.returncode else "not-run" if not work else ""
        found += [{"rule": rule, "where": at, "fix": rules[rule][1]} for rule in [rule] if rule]
        found += [{"rule": rule, "where": at, "fix": fix} for rule, part, pattern, fix in VERIFY if part == "command"
                  and (re.search(pattern, command) or rule == "proxy" and command == run)]
    verified, own = {cid for cid, (_, r) in newest.items() if r.get("verdict") == "verified"}, records(project, report, "any")
    for n, _, line in said(texts[report["path"]]):  # a claim of a check with no verified run, or of no check (#231)
        named = set(re.findall(r"\bC\d+\b", line))
        rule = "unrecorded" if named - verified else "" if named or any(p.name in line for p, _ in own) else "unbacked"
        if rule and re.search(CLAIM, line, re.I):
            found.append({"rule": rule, "where": f"{report['path']}:{n}", "fix": rules[rule][1]})
    found += [{"rule": "no-validation", "where": f"{at_profile}:{line_at(texts[at_profile], '^[|] *' + re.escape(cell))}",
               "fix": rules["no-validation"][1]} for cell, _, proof in rows_of(texts[at_profile], "## Outputs map", 3, [])
              if nothing(proof, source=True) or re.fullmatch(r"<[^<>]*>", proof.strip())]
    exits = [r["exit"] for r in results.values()]
    verdict = "inconclusive" if not exits else "not verified" if any(exits) else "verified"
    record = {"kind": "rerun", "check": "rerun", "label": "by a verifier", "plan": plan["path"],
              "plan-hash": text_hash(plan["body"]), "command": ", ".join(wanted), "exits": exits, "verdict": verdict,
              "checks": results, "findings": found, "commit": git(project, "rev-parse", "--short", "HEAD") or "none",
              "wrote": [name_key(name) for name in sorted((new_files(project) or set()) - made)],
              "writes": writes, "state": seen(project, report, writes)}
    shown = {cid: f"the work's run: exit {w['exit']}, {w['verdict']}, on {w['on']}" + ", and it printed other bytes"
             * (not w["same-output"]) if w else "the work has no run of it"
             for cid, w in ((cid, r["work"]) for cid, r in results.items())}
    print("".join(f"{cid}: exit {r['exit']}; {shown[cid]}\n" for cid, r in results.items())
          + "".join(f"FLAG {f['rule']}: {f['where']}; fix: {f['fix']}\n" for f in found)
          + f"verdict: {verdict}\nrecord: {add_record(project, report, 'rerun', record)}")
    return 0 if verdict == "verified" and not found else 1


def cmd_guard(args) -> int:
    """Fail when a change lowers the bar or leaves what was declared (P4, P6).

    In the diff against a commit, new files included: a test file deleted, tests or assertions taken out or rewritten
    (#286), a test skipped, a checker silenced (GUARD). With --report, also: a stop the human has not answered, a file
    changed since the slice started that the slice does not list (in quick work, that tier was not given), and a check
    with no verified evidence on the files as they now are. It names the rule and the file, never a line. Exit code 2:
    guard could not run."""
    project = project_from(args.project)
    report = report_at(project, args.report) if project and args.report else None
    base = args.base  # with --report, the commit the slice began on (review of #227); before any commit, none
    if project and base == "HEAD":
        base = base_of(project, report) if report else "HEAD" if git(project, "rev-parse", "--verify", "-q", "HEAD") \
            else EMPTY_TREE
    files = changed_files(project, base) if project else None
    if files is None or (args.report and report is None):
        print(f"guard cannot run: git cannot compare the files of this project with {args.base}")
        return 2
    found, shown = [], "the first commit" if base == EMPTY_TREE else args.base if base == args.base else base[:12]
    for name in files:
        file, test = project / name, bool(re.search(TEST_FILE, name, re.I))
        if not file.is_file():
            found += [f"test-deleted: {name}"] * test
        elif file.suffix.lower() not in (".md", ".txt", ".rst") and file.stat().st_size < 1_000_000:
            new, old = file.read_text(encoding="utf-8", errors="replace"), git(project, "show", f"{base}:./{name}") or ""
            if file.suffix.lower() in STATA:  # a /* */ block is a comment in Stata, also over several lines (#239)
                new, old = (re.sub(r"/\*.*?\*/", lambda m: "\n" * m[0].count("\n"), t, flags=re.S) for t in (new, old))
            # A test, an assertion or a skip in a comment is not run (review of #227); a suppression is a comment.
            run = [re.sub(COMMENT, "", text, flags=re.M) for text in (new, old)]
            for rule, pattern, tests_only, more in GUARD:
                now, then = run if tests_only else (new, old)
                was = len(re.findall(pattern, then, re.M))
                lines = [str(now.count("\n", 0, m.start()) + 1) for m in re.finditer(pattern, now, re.M)]
                if (test or not tests_only) and (len(lines) > was if more else len(lines) < was):
                    found.append(f"{rule}: {name} holds {len(lines)} where {shown} holds {was}"
                                 + f"; see lines {', '.join(lines)}" * more)
                elif test and rule == "assertion-removed" and {s.strip() for s in then.split("\n") if re.search(pattern, s)} \
                        - {s.strip() for s in now.split("\n")}:  # what a test expects, changed (#286)
                    found.append(f"assertion-changed: {name} rewrites an assertion that {shown} holds")
    held = tier_of(project, report) if report else None
    stop = open_stop(project, report) if report else None
    found += [f"stop: {stop}"] * bool(stop)
    if held:
        tier, plan = held[1], plan_of(project, report)
        declared = tier.get("files") or []
        where = f"slice {tier['slice']} does not list it" if tier.get("slice") else "tier was not given it"
        # A file that a recorded run made, such as the folder of R CMD check, is no change of the slice (gate rerun 21).
        made = {key: r.get("check") for _, r in records(project, report, "any") for key in r.get("wrote") or []}
        # What the work is for is never to be deleted (#298, D723): an output that the map names, or a file that the
        # plan's data register names and that was not there when the work began. A file that was there is an input.
        mapped, register = profile(project)[1], registered(project, plan)

        def there(name, whole):  # when the work began, or when this slice did
            return name_key(name) in (first_tier(project, report, whole).get("before") or {}) or git(
                project, "cat-file", "-e", f"{base_of(project, report, whole)}:./{name}") is not None

        def stays(name):  # a run can also write over what an earlier slice left, by mistake
            return "if the work calls for this change, " * there(name, False) + "leave it in place and " + (
                "name it in a row under '## Decisions'" if plan else "run tier again with it") + (
                "; if not, bring back what it held" * there(name, False))
        found += [f"result: {name} is an output that the plan or the outputs map names, and {where}: {stays(name)}"
                  if (here := (project / name).exists()) and (
                      covers(mapped, name) or covers(register, name) and not there(name, True)) else
                  f"written: {name} was written by a run of {made[name_key(name)]}, and {where}: " + (
                      stays(name) if there(name, False) else f"if the work delivers it, {stays(name)}; if not, delete it, "
                                                             f"which running that again undoes")
                  if here and name_key(name) in made and not covers(register, name) else
                  f"outside: {name} changed and {where}; undo it, or run tier again with it, which may stop the work"
                  for name in changes(project, report, base, files)[0] if not covers(declared, name)]
        rows = {row[0]: row[3] for row in rows_of(plan["body"], "## Slices", 5, [])} if plan else {}
        state, text = work_state(project, report, declared, base), text_hash(plan["body"]) if plan else None
        fresh = {key for key, run in runs(project, report).items() if run.get("verdict") == "verified"
                 and run.get("state") == state and run.get("plan-hash") in (None, text)}
        wanted = re.findall(r"C\d+", rows.get(tier.get("slice"), ""))
        found += [f"no-evidence: check {cid} is not verified on the files as they now are; run it with evidence {cid}"
                  for cid in wanted if cid not in fresh]
        if not wanted and not fresh:
            found.append("no-evidence: no check is verified on the files as they now are; run each through evidence")
    for line in found:
        print(f"FAIL {line}")
    print(f"guard: {len(found)} problem{'s' * (len(found) > 1)}" if found else "guard: clean")
    return 1 if found else 0


# ---------------------------------------------------------------- repro

def pins(path: Path) -> bool:
    """True when a file pins an environment: a lockfile; a requirements.txt in which every package pins its version
    with ==; an environment.yml whose dependencies each carry a version (review of #229, R17)."""
    if path.name not in ("requirements.txt", "environment.yml") or not path.is_file():
        return path.is_file()
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.name == "environment.yml":  # each item under dependencies up to the next key, a pip: list among them
        block = re.split(r"^\S", text.partition("dependencies:")[2], flags=re.M)[0]
        items = [i for i in re.findall(r"^\s*-\s+([^#\s][^#]*?)\s*$", block, re.M) if not i.endswith(":")]
        return bool(items) and all(re.match(r"([\w.\-]+::)?[\w.\-\[\]]+\s*={1,3}\s*\d[^*]*$", i) for i in items)
    items = [line.split("#")[0].strip() for line in text.splitlines()]  # an option, such as --hash, is no package;
    items = [i for i in items if i and (not i.startswith("-") or re.match(r"-[re]|--(requirement|editable)", i))]
    return bool(items) and all(re.match(r"[\w.\-\[\], ]+={2,3}\s*\d[^*]*$", item) for item in items)  # -r, -e: no pin


def unheld(project: Path, names):
    """The files and folders among names that no commit holds as they now are: changed since the last one, new, or ignored
    by git; every one of them when git cannot say. Nothing would keep what they held after a run or a deletion."""
    head = git(project, "rev-parse", "--verify", "-q", "HEAD")
    changed = git(project, "diff", "--name-only", "--no-renames", "--relative", "-z", head or EMPTY_TREE, "--")
    others = git(project, "ls-files", "-z", "--others")
    loose = None if changed is None or others is None else set(changed.split("\0") + others.split("\0"))
    return [name for name in names if loose is None or any(within(other, name) for other in loose)]


def profile(project: Path):
    """The Run command of the verification profile (P4), the one line of the block under '## Run' that is no
    comment, or None when it says "not found", is still a request, or is more than one line, of which running
    one would run part of the pipeline (review of #229); and the paths in backticks of its outputs map."""
    try:
        body = read_frontmatter((project / ".cg-docs" / "verification.md").read_text(encoding="utf-8"))[1]
    except OSError:
        return None, []
    block = re.search(r"^```[^\n]*\n(.*?)^```", section(body, "## Run"), re.M | re.S)
    lines = [line.strip() for line in (block.group(1) if block else "").splitlines() if line.strip()[:1] not in "#"]
    command = lines[0] if len(lines) == 1 else ""
    paths = [data_path(project, path) for row in rows_of(body, "## Outputs map", 3, [])
             for path in re.findall(r"`([^`]+)`", row[1])]
    return (None if re.fullmatch(r"(<[^<>]*>|(not found|none|n/?a)\b.*)?", command, re.I) else command), [
        path for path in paths if path and within(path, "")]


def snapshot(project: Path, mapped) -> dict:
    """Each file the outputs map names, a folder by its files, as (when it was written, a digest), or None."""
    found = {}
    for place in mapped:
        here = project / place
        for path in sorted(project.glob(place)) if "*" in place else sorted(here.rglob("*")) if here.is_dir() else [here]:
            name = path.relative_to(project).as_posix()
            if not path.is_dir():
                found[name] = (path.stat().st_mtime_ns, digests(project, [name])[name]) if path.is_file() else None
    return found


def output_key(name: str, mapped) -> str:
    """How a record keeps an output: by its path when the map names it, else by a digest of its name, since a file
    found under a folder or by a pattern of the map can be named after a person (P12, review of #229)."""
    return name if name in mapped else name_key(name)


def scan(project: Path, names):
    """What code finds of P3 in the files of a change (DETERMINISM), each as its rule, where it shows and the
    code that would replace it; lines in a row are one. No file that a data rule names is read. In a report a
    fence holds code, and the rest is prose, its headings left out."""
    rules, found = data_rules(project), []
    for name in sorted(names):
        suffix, path = posixpath.splitext(name)[1].lower(), project / name
        if suffix not in CODE_FILES or covers(rules, name) or not path.is_file() or path.stat().st_size > 1_000_000:
            continue
        text, literate, fenced, parts = path.read_text(encoding="utf-8", errors="replace"), suffix in R_CODE[1:], False, []
        if literate:  # its YAML header is neither code nor prose, and keeps its lines
            text = re.sub(r"\A---\n.*?\n---\n", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
        for line in text.splitlines():
            fence = literate and line.lstrip().startswith(("```", "~~~"))
            fenced = fenced != fence
            parts.append(("prose", "" if line.lstrip().startswith(("#", "<!--")) else re.sub(r"`[^`]*`", "", line))
                         if literate and not fenced and not fence else ("code", "" if fence else re.sub(COMMENT, "", line)))
        if suffix in STATA and not any(re.match(r"\s*version\s+\d", line) for _, line in parts):
            found.append({"rule": "unpinned", "where": f"{name}:1", "fix": STATA_PIN})
        for rule, kinds, part, pattern, clears, fix in (rule for rule in DETERMINISM if suffix in rule[1]):
            spans, cleared = [], False
            for number, (kind, line) in enumerate(parts, 1):
                cleared = cleared or bool(clears and kind == part and re.search(clears, line))
                if kind == part and not cleared and re.search(pattern, line):
                    spans = spans[:-1] + [[spans[-1][0], number]] if spans and spans[-1][1] == number - 1 else \
                        spans + [[number, number]]
            found += [{"rule": rule, "where": f"{name}:{a}" + f"-{b}" * (b > a), "fix": fix} for a, b in spans]
    return found


def cmd_repro(args) -> int:
    """Run the Run command of the verification profile twice in the project, as the human runs it, and compare
    the digests of the outputs; search the change for what code can find of P3 (#229). The record holds the
    exit codes, the digests and each finding with the code that would replace it, never what the command
    printed (P12); the files the runs made, by a digest of each name, for guard."""
    project = project_from(args.project)
    report = report_at(project, args.report) if project else None
    if report is None:
        return 2
    stop = open_stop(project, report)
    if stop:
        return say([stop])
    command, mapped = profile(project)
    found = scan(project, work_files(project, report) or [])
    held = {posixpath.splitext(name)[1].lower() for name in changed_files(project, EMPTY_TREE) or []}
    found += [{"rule": "unpinned", "where": locks[0], "fix": fix} for kinds, locks, fix in LOCKFILES
              if held & set(kinds) and not any(pins(project / lock) for lock in locks)]
    exits, outputs, wrote, unmapped, writes = [], {}, [], [], {}
    kinds = [r.get("kind") for _, r in records(project, report, "any")]
    now = {name: held[1] for name, held in snapshot(project, mapped).items() if held}
    recorded = {}  # what a recorded run of this work wrote: the second run of the newest repro, and each evidence (#230)
    for key, digest in [(k, o["runs"][1]) for _, r in records(project, report, "repro")[-1:] for k, o in
                        r["outputs"].items()] + [i for _, r in records(project, report, "check") for i in
                                                 (r.get("outputs") or {}).items()]:
        recorded.setdefault(key, set()).add(digest)
    loose = [name for name in unheld(project, list(now) * bool(command))
             if now[name] not in recorded.get(output_key(name, mapped), ())]
    tier = tier_of(project, report)
    asked = " ".join(a.get("text", "") for a in approvals(project, report) if a.get("hash") == tier[2]
                     and a.get("tier") == tier[0].relative_to(project).as_posix())  # what the yes was given to
    unnamed = [name for name in loose if not re.search(rf"(?<![\w./-]){re.escape(name)}(?![\w/-]|\.\w)", asked)]
    if unnamed or loose and not (tier[1].get("facts", {}).get("irreversible") == "yes"  # stop rule 1, its yes for
                                 and "repro" not in kinds[len(kinds) - kinds[::-1].index("tier"):]):  # one run (#230)
        return say([f"the runs would write over outputs that no commit holds as they now are and that no recorded run "
                    f"of this work wrote: {', '.join(unnamed or loose)}. That is "
                    f"{next(a for a in CANNOT_BE_UNDONE if 'overwriting' in a)}, an action that cannot be undone, and "
                    f"section 5, rule 1 of the work playbook: commit those the data rules let git hold (in quick work, if "
                    f"the human asks for it), or declare the "
                    f"overwrite with tier and "
                    f"irreversible=yes, name each of them by its path under '## Risk', ask, and run repro again after "
                    f"their recorded yes"])
    if command is None:
        found.append({"rule": "no-run", "where": ".cg-docs/verification.md", "fix": RUN_FIXES["no-run"]})
    else:
        approved = original_run(project, report, command)
        before, states = new_files(project) or set(), [snapshot(project, mapped)]
        for _ in range(2):
            prior = run_files(project, report)
            exits.append(shell(command, project).returncode)
            writes.update(run_writes(project, report, prior, approved and not exits[-1]))
            states.append(snapshot(project, mapped))
        wrote = sorted((new_files(project) or set()) - before)
        for name in sorted(name for name in set().union(*states) if not (project / name).is_dir()):  # a folder they made
            was, one, two = (state.get(name) for state in states)
            first, second = bool(one and one[0] != (was or [None])[0]), bool(two and two[0] != (one or [None])[0])
            verdict = ("missing" if two is None else "not-written" if not (first or second) else "once"
                       if first != second else "differs" if one[1] != two[1] else "changed" if was and was[1] != one[1]
                       else "same")
            outputs[name] = {"before": was and was[1], "runs": [one and one[1], two and two[1]], "verdict": verdict}
            if verdict != "same":
                found.append({"rule": verdict, "where": name, "fix": RUN_FIXES[verdict]})
        unmapped = [name for name in wrote if name not in outputs]
        found += [{"rule": rule, "where": ".cg-docs/verification.md", "fix": RUN_FIXES[rule]}
                  for rule, on in (("run-failed", any(exits)), ("unmapped", unmapped)) if on]
    compared = [o["verdict"] for o in outputs.values() if o["verdict"] in ("same", "differs", "changed")]
    verdict = "inconclusive" if command is None else "not verified" if any(exits) or "differs" in compared else \
        "verified" if compared else "inconclusive"
    kept = {name: output_key(name, mapped) for name in outputs}  # the screen shows the names
    record = {"kind": "repro", "check": "repro", "command": (command or "")[:300], "command-digest": sha_of(command or ""),
              "exits": exits, "verdict": verdict, "outputs": {kept[name]: o for name, o in outputs.items()},
              "findings": [{**f, "where": kept.get(f["where"], f["where"])} for f in found],
              "wrote": [name_key(name) for name in wrote], "commit": git(project, "rev-parse", "--short", "HEAD") or "none",
              "writes": writes, "state": seen(project, report, writes)}
    print(f"run: {command or 'none: .cg-docs/verification.md declares no Run command on one line'}"
          + "".join(f"\nrun {number}: exit {code}" for number, code in enumerate(exits, 1))
          + "".join(f"\noutput: {name}: {o['verdict']}" for name, o in outputs.items())
          + "".join(f"\nFLAG {f['rule']}: {f['where']}; fix: {f['fix']}" for f in found)
          + f"\nwritten by the runs, and named by no row of the outputs map: {', '.join(unmapped)}" * bool(unmapped)
          + f"\nverdict: {verdict}\nrecord: {add_record(project, report, 'repro', record)}")
    return 0 if verdict == "verified" and not found else 1


def defined(text: str) -> dict:
    """Each function a text of Python or R defines on one line, by its name: its line, its arguments, and its body,
    which is what follows the arguments, the lines indented below it, and a closing brace at its indent (#231)."""
    lines, found = text.splitlines(), {}
    for n, m in ((n, re.match(DEFINES, line)) for n, line in enumerate(lines, 1)):
        if not m:
            continue
        body, indent = [lines[n - 1][m.end():]], len(m.group(1))
        for later in lines[n:]:
            if later.strip() and len(later) - len(later.lstrip()) <= indent:
                body += [later] * later.lstrip().startswith(("}", ")"))
                break
            body.append(later)
        found[m.group(2) or m.group(4)] = (n, m.group(3) or m.group(5) or "", "\n".join(body))
    return found


def code_of(project: Path, rules) -> dict:
    """The R and Python code of the project by its name, each comment line left blank; no file a data rule names."""
    return {name: re.sub(COMMENT, "", (project / name).read_text(encoding="utf-8", errors="replace"), flags=re.M)
            for name in changed_files(project, EMPTY_TREE) or [] if posixpath.splitext(name)[1].lower() in R_CODE + PY_CODE
            and not covers(rules, name) and (project / name).is_file() and (project / name).stat().st_size < 1_000_000}


def cmd_scope(args) -> int:
    """Measure the change against the plan, and search it for what code can find of P6 (#231): the size of the change
    beside the files the slices list; a file whose change is of layout alone; and each function the change adds that
    no line outside the tests calls, or one line calls, or with an argument its body never reads. It reads no data
    file, and the record holds counts, rules and where each shows, never what a line holds. It runs nothing."""
    project = project_from(args.project)
    report = report_at(project, args.report) if project else None
    if report is None:
        return 2
    base, plan, rules = base_of(project, report, True), plan_of(project, report), data_rules(project)
    files = [name for name in changes(project, report, base)[0] or [] if not covers(profile(project)[1] + rules, name)]
    declared = set(slice_files(project, plan)) if plan else declared_files(project, report)

    def numstat(*more):  # (added, removed) of each file git holds that the change touched
        return {name: (a, r) for a, r, name in (line.split("\t", 2) for line in (git(
            project, "diff", *more, "--numstat", "--no-renames", base, "--") or "").splitlines()) if name in files}
    plain, layout, texts = numstat(), numstat("-w"), code_of(project, rules)
    calls = "\n".join(text for name, text in texts.items() if not re.search(TEST_FILE, name, re.I))
    found = [("reformat", name, "") for name in plain if name not in layout]
    for name in [n for n in files if n in texts and n.lower().endswith((".py", ".r")) and not re.search(TEST_FILE, n, re.I)]:
        old = defined(re.sub(COMMENT, "", git(project, "show", f"{base}:./{name}") or "", flags=re.M))
        for function, (n, params, body) in [(f, d) for f, d in defined(texts[name]).items() if f not in old]:
            uses = len(re.findall(rf"(?<!\w){re.escape(function)}(?!\w)", calls)) - 1  # its definition is no call
            unused = [arg for arg in re.findall(r"(?:^|,)\s*\**([A-Za-z_.][\w.]*)", params) if arg not in (
                "self", "cls", "...") and not re.search(rf"(?<!\w){re.escape(arg)}(?!\w)", body)]
            found += [("no-caller" if uses < 1 else "one-caller", f"{name}:{n}", "")] * (uses < 2) + [
                ("unused-argument", f"{name}:{n}", f": {arg}") for arg in unused]
    found = [{"rule": rule, "where": where, "fix": SCOPE[rule] + more} for rule, where, more in found]
    added = sum(int(a) for a, _ in plain.values() if a.isdigit()) + sum((project / n).read_bytes().count(b"\n") for n in
                                                                          files if n not in plain and (project / n).is_file()
                                                                          and (project / n).stat().st_size < 1_000_000)
    removed = sum(int(r) for _, r in plain.values() if r.isdigit())
    record = {"kind": "scope", "check": "scope", "files": len(files), "added": added, "removed": removed,
              "listed": len(declared), "findings": found, "commit": git(project, "rev-parse", "--short", "HEAD") or "none",
              "state": seen(project, report)}
    print(f"change: {len(files)} files, +{added} -{removed} lines; "
          + (f"the slices list {len(declared)} files" if plan else f"tier was given {len(declared)} files")
          + "".join(f"\nFLAG {f['rule']}: {f['where']}; fix: {f['fix']}" for f in found)
          + f"\nrecord: {add_record(project, report, 'scope', record)}")
    return 1 if found else 0


# What check-push names in a push (R107): data files, and email addresses or tokens in added lines, file names and
# commit messages. An address starts where a run of its characters starts, so a 5 MB line is searched in seconds.
DATA_SUFFIXES = (".csv", ".tsv", ".dta", ".parquet", ".rds", ".rda", ".feather", ".xlsx", ".sav")
MADE_UP_BYTES = 10_000  # a made-up file with a data suffix of this size or more is named as data (#276, D160)
LFS_POINTER = ("version https://git-lfs.github.com/spec/v1", "version https://hawser.github.com/spec/v1",
               "version http://git-media.io/v/2")  # the first lines git-lfs reads: no made-up file (#278, D182)
GLUED = (r"gh[pousr]_(?:[0-9]+_)?[A-Za-z0-9]{30,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-[\w-]{10,}|AIza[\w-]{35}|"
         r"pk_\d+_[A-Z0-9]{20,}")  # after a digit or an underscore, the same forms as after a space (#281)
# After a letter, use the fixed lengths or the digit groups of the token forms, so ordinary words do not match.
STRICT_GLUED = (r"gh[pousr]_(?=[A-Za-z0-9]{0,35}[0-9])[A-Za-z0-9]{36}(?![A-Za-z0-9])|"
                r"github_pat_[A-Za-z0-9]{22}_[A-Za-z0-9]{59}(?![A-Za-z0-9_])|AKIA[0-9A-Z]{16}(?![A-Za-z0-9])|"
                r"xox[abprs]-(?:[0-9]{4,14}-){1,3}[A-Za-z0-9]{6,34}(?![A-Za-z0-9-])|"
                r"AIza[A-Za-z0-9_-]{35}(?![A-Za-z0-9_-])|pk_[0-9]+_[A-Z0-9]{32}(?![A-Za-z0-9_])")
# A source escape alone before @ is no local part. Image sizes and numbered versions are no domains (#282).
PUSHED_LINES = {
    "email address": (r"(?<![\w.+-])(?!(?<=\\)(?:[abfnrtv]|(?<![\w.+-]\\)(?:x[\da-fA-F]{2}|u[\da-fA-F]{4}|U[\da-fA-F]{8}))@)"
                      r"[\w.+-]+@(?![0-9]+(?:\.[0-9]+)?x\.(?i:avif|bmp|gif|heic|heif|ico|jpe?g|png|svg|tiff?|webp)(?![\w-]|\.[\w-]))"
                      r"(?![0-9]+(?:\.[0-9]+){2,}(?![\w-]|\.(?!tar\.|(?:[a-z]+\.)?min\.)[\w-]+\.[\w-]))[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}"),
    "token": (rf"(?:(?<![^\W\d_])|(?<=\\[nrt]))(?:{GLUED})|(?<=[^\W\d_])(?:{STRICT_GLUED})|"
              r"(?:\b|(?<=\\[nrt]))sk-[\w-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}


def masked(text: str) -> str:
    """Mask an address or token that check-push finds. Mask the whole run up to a slash, colon or angle bracket,
    so that one joined to another goes with it. Keep a suffix of up to eight letters and digits, as in
    <email address>.csv. A longer ending can be text joined to the address."""
    for kind, rx in PUSHED_LINES.items():
        text = re.sub(r"[^/:<>]+", lambda m: f"<{kind}>" + re.search(r"(\.[^\W_]{1,8})?$", m[0])[0] if re.search(
            rx, m[0]) else m[0], text)
    return text


def pushed_message(commit: str, message: str, trailers: str):
    """What a commit message holds. Git finds its trailers, the block of fields it reads at the end.
    A trailer like Signed-off-by holds an address by design. A token is named wherever it is."""
    addresses = message
    if trailers := trailers.rstrip("\n"):
        before, block, after = message.rpartition(trailers)
        if block:
            body_trailers = re.sub(r"^(?:[\w-]+-by|Cc|On-behalf-of)[ \t]*:[^\n]*(?:\n[ \t]+[^\n]*)*", "", block, flags=re.I | re.M)
            addresses = before + body_trailers + after
    return [f"commit {commit[:7]}: {kind} in the message" for kind, rx in PUSHED_LINES.items()
            if re.search(rx, addresses if kind == "email address" else message)]


class PushReadError(Exception):
    """Git could not read a part of the push that the check needs."""


def push_git(project: Path, *args, encoding="") -> str:
    """An empty result is a successful read. A failed read cannot clear a push."""
    result = git(project, *args, encoding=encoding)
    if result is None:
        raise PushReadError
    return result


def push_blob(project: Path, commit: str, name: str):
    """Keep the unread-file finding for a name git cannot take back, or an entry that is no blob."""
    blob = git(project, "cat-file", "blob", f"{commit}:{name}", encoding="latin-1")
    if blob is None:
        entry = push_git(project, "--literal-pathspecs", "ls-tree", "-z", "--full-tree", commit, "--", name)
        if entry.partition("\t")[0].split()[1:2] == ["blob"]:
            raise PushReadError
    return blob


def rules_at(project: Path, commit: str):
    """The data rules and the made-up paths of the config a commit holds, read from the project folder, as data_path
    writes them: none when it holds no JSON object there, and no made-up path when "made-up" is no list of text."""
    name = ".cg-docs/config.json"
    entry = push_git(project, "ls-tree", "-z", commit, "--", name, encoding="utf-8")
    config = json_object(push_git(project, "show", f"{commit}:./{name}")) if entry else {}
    places = config.get("made-up")
    return data_rules(project, config), [data_path(project, p) for p in places] if isinstance(places, list) and all(
        isinstance(p, str) for p in places) else []


def pushed_by(project: Path, parent: str, commit: str, rules, places, prefix: str):
    """The files a commit adds or changes against one of its parents, and what check-push names in them (#278). git
    names each file from the root of the repository, where prefix is the project folder, as git gives it (#280).
    The same patterns find tokens and addresses in names and in added lines."""
    diff = ("-c", "diff.relative=false", "diff")  # names from the root of the repository, whatever the git config says
    # Each answer of git as it prints it, so that a carriage return or a leading space stays in a name or a line (#281).
    names = [n for n in push_git(project, *diff, "-z", "--name-only", "--no-renames", "--diff-filter=d", parent, commit,
                                 encoding="utf-8").split("\0") if n]
    # The data rules match each name from the project folder, the prefix taken off in any case, as macOS and Windows
    # find a folder (#277), and a file outside the project too, as ../data/x (review finding 3). The made-up paths and
    # the approval records match only a file inside the project, the prefix in its own case, the strict side (D170).
    rel = {n: n[len(prefix):] if fold(n[:len(prefix)]) == fold(prefix) else posixpath.relpath(n, prefix) for n in names}
    own = {n: rel[n] for n in names if n.startswith(prefix)}
    ruled = {n for n in names if covers(rules, rel[n])}
    records = {n for n, o in own.items() if re.fullmatch(r"\.cg-docs/approvals/[^/]+\.json", o) and json_object(
        push_git(project, "cat-file", "blob", f"{commit}:{n}"))}  # read from the commit, never the working tree
    # Made-up when the nearest path over a file is a made-up path, not a data rule (a tie is one path: made-up, D160);
    # never under the root (""), nor a file whose own blob in the commit is binary, a NUL in its first 8,000 bytes as
    # git tests it, read as latin-1, one character a byte (#281), whose bytes are never searched (#276; #278, review
    # finding 1), nor a git-lfs pointer, whose real file the push uploads (D182). A data rule matches in any case,
    # through covers, and a made-up path in its own case only, the strict side (#277, D170). A blob is read when the
    # file may be made-up, or when git reads it as binary on either side of the pair and nothing names it anyway.
    made = {n for n, o in own.items() if max((len(p) for p in places if p and within(o, p)), default=-1) >= max(
        (len(r) for r in rules if covers([r], o)), default=0)}
    sizes = push_git(project, *diff, "-z", "--numstat", "--no-renames", "--no-textconv", "--diff-filter=d",
                     parent, commit, encoding="utf-8")
    pair = {r[4:] for r in sizes.split("\0") if r[:4] == "-\t-\t"}  # none deleted
    blobs = {n: push_blob(project, commit, n) for n in made | {
        n for n in pair if not n.lower().endswith(DATA_SUFFIXES) and n not in ruled}}
    binary = {n for n, blob in blobs.items() if blob is None or "\0" in blob[:8000]}  # None: not read, below
    made = {n for n in made - binary if not blobs[n].startswith(LFS_POINTER)}
    found = [f"{n}: data suffix" for n in names if n.lower().endswith(DATA_SUFFIXES) and not (
        n in made and int(push_git(project, "cat-file", "-s", f"{commit}:{n}")) < MADE_UP_BYTES)]
    found += [f"{n}: data rule" for n in names if n not in made and n in ruled]
    scanned = {n for n in names if n not in binary and not any(f.startswith(n + ": ") for f in found)}
    found += [f"{n}: {kind} in the name" for n in names for kind, rx in PUSHED_LINES.items() if re.search(rx, n)]
    # A name git cannot be given back (no UTF-8, or NFD that git turns into NFC on macOS): its content is unread (#281).
    found += [f"{n}: not read" for n, blob in blobs.items() if blob is None]
    # The added lines whatever the git config or the attributes say (review finding 2); a file that is text in the
    # commit but binary to git on the pair gets them through --text, alone, so that no binary file is diffed as text.
    flags = ("-U0", "--no-color", "--no-renames", "--no-ext-diff", "--no-textconv", "--src-prefix=a/",
             "--dst-prefix=b/", parent, commit)
    text = [f":(top,literal){n}" for n in sorted(scanned & pair)]
    lines = push_git(project, *diff, *flags, encoding="utf-8")
    if text:
        lines += "\n" + push_git(project, *diff, "--text", *flags, "--", *text, encoding="utf-8")
    name, at, left = None, 0, 0
    for line in lines.split("\n"):
        hunk = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
        # An unchanged line counts too, which GIT_DIFF_OPTS or diff.interHunkContext may put in a hunk, empty with
        # diff.suppressBlankEmpty (#281). A record names its approver by design: its address is no finding, a token is.
        if left and line[:1] in "+ ":
            found += [f"{name}:{at}: {kind}" for kind, rx in PUSHED_LINES.items() if line[:1] == "+" and name in scanned
                      and re.search(rx, line[1:]) and not (kind == "email address" and name in records)]
            at, left = at + 1, left - 1
        elif hunk:
            at, left = int(hunk[1]), int(hunk[2] or 1)
        elif line.startswith("+++ "):  # a tab ends a name with a space; git quotes one with ", \\ or a control, C style
            name = line[4:].rstrip("\t")
            name = name[3:-1].encode().decode("unicode_escape").encode("latin-1").decode("utf-8", "replace") if name[:3] == '"b/' \
                else name[2:] if name[:2] == "b/" else None
    return names, found


def push_findings(project: Path, against: str, head: str):
    """Read the two ends of the push and find what each pushed commit adds."""
    # The stricter of two configs (D185): the data rules of the remote branch and of HEAD too, and only the made-up
    # paths both list. A made-up path that the push adds is named, and a remote rule that no rule of HEAD equals or
    # holds as a folder above it, once folded (D183). The config is named as git names a file: from the root of the
    # repository, where the project folder is prefix, "" at the root and "proj/" in a subfolder (#280).
    (theirs, places), (kept, mine) = rules_at(project, against), rules_at(project, head)
    prefix = push_git(project, "rev-parse", "--show-prefix", encoding="utf-8").rstrip("\r\n")
    found = [f"{prefix}.cg-docs/config.json: made-up path added"] * any(p not in places for p in mine)
    found += [f"{prefix}.cg-docs/config.json: data rule dropped"] * any(
        not any(within(fold(r), fold(k)) for k in kept) for r in theirs)
    rules, places = data_rules(project) + theirs + kept, [p for p in mine if p in places]
    # Each commit against each of its parents, or the empty tree: a finding counts when it shows against every parent,
    # so a merge names only what it adds itself, and one of a commit before HEAD names that commit (D184). Commits go
    # to git by their full hash, which no tag can hide (review finding 7).
    files = set()
    log = push_git(project, "log", "--no-show-signature", "--no-notes", "--encoding=UTF-8", "-z",
                   "--format=%H%x00%P%x00%B%x00%(trailers)", f"{against}..{head}", "--", encoding="utf-8")
    fields = log.split("\0")
    for i in range(0, len(fields) - 1, 4):
        commit, parents, message, trailers = fields[i:i + 4]
        found += pushed_message(commit, message, trailers)
        reads = [pushed_by(project, parent, commit, rules, places, prefix)
                 for parent in parents.split() or [push_git(project, "hash-object", "-t", "tree", "/dev/null")]]
        files |= set.intersection(*(set(names) for names, _ in reads))
        found += [f + f" (commit {commit[:7]})" * (commit != head) for f in reads[0][1] if all(
            f in other for _, other in reads[1:])]
    return files, found


def cmd_check_push(args) -> int:
    """Search what each commit of a push adds (R107, #278): a file with a data suffix or that the data rules name,
    whose lines it never reads, and an email address or a token in an added line, file name or commit message.
    Commit message trailers like Signed-off-by are meant to carry an address, so only their tokens are named.
    A file under a path the config lists as "made-up", that the commit holds as text and that no nearer data rule
    covers, is no data rule, nor a data suffix while the commit holds it under MADE_UP_BYTES, and its lines are
    searched. A git-lfs pointer is never made-up. A push that adds a made-up path or drops a data rule is named. The
    data rules match a name from the project folder, which may be a subfolder of the repository, a file outside it too
    (../data/x); the made-up paths and the approval records match only a file inside it (#280). A record is a file under
    .cg-docs/approvals/ that the commit holds as a JSON object: it names the approver by design, so an address in it is
    no finding, and a token is. A file whose content git cannot give back under its name is named as not read (#281).
    It prints the kind and place of each finding, one per line, with file names shown from the repository root and
    addresses and tokens masked."""
    project = project_from(args.project)
    if project is None:
        return 2
    against = args.against or "@{upstream}"
    base = git(project, "rev-parse", "--verify", "--quiet", against + "^{commit}")
    if base is None:
        print(f"no branch to compare with ({masked(against)}); give the remote branch with --against, such as origin/v2")
        return 2
    try:
        head = push_git(project, "rev-parse", "--verify", "HEAD")
        files, found = push_findings(project, base, head)
    except PushReadError:
        print("git could not read the commits or the change")
        return 2
    # One finding a line: a carriage return or a line feed in a file name prints as \r or \n, the rest as it is (#280).
    print("\n".join(masked(f).replace("\r", "\\r").replace("\n", "\\n") for f in dict.fromkeys(found))
          or f"ok: {len(files)} files the push adds, none of data, no address, no token")
    return 1 if found else 0


def held(project: Path, rules, typed: str, name: str) -> bool:
    """A number as the output holds it, to half a unit of its last place; one that code may not read, or in a file that
    is no text, is no finding (claims; #274)."""
    path = project / name
    if not path.is_file() or covers(rules, name) or path.stat().st_size >= 1_000_000:
        return True
    value, data = typed.rstrip("% ").replace("−", "-"), path.read_bytes()
    return b"\0" in data[:8192] or any(abs(x * scale - float(value)) <= 0.5 * 10 ** -len(value.partition(".")[2]) + 1e-9
                                       for x in map(float, re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", data.decode(
                                           "utf-8", "replace"))) for scale in (1, 100) if scale == 1 or "%" in typed)


def cmd_claims(args) -> int:
    """Hold what the plan and the work report name to the project and its records (#231). Of P7, in the work report: a
    file or a record it names that is not there, or a line past the end of its file; a file its Changed table names that
    the change left as it was; a claim labelled measured with no pointer; a function it names that no code of the
    project defines; a number on a line that names an output, which that output does not hold. Of P1, a file that the
    plan names in its contract, its data register or its slices, and that the project does not hold. It runs nothing
    and reads no data file, and the record holds each rule and where it shows, never a number or what a line holds."""
    project = project_from(args.project)
    report = report_at(project, args.report) if project else None
    if report is None:
        return 2
    base, plan, rules, mapped = base_of(project, report, True), plan_of(project, report), data_rules(project), \
        profile(project)[1]
    changed, found, read = changes(project, report, base)[0] or [], [], 0
    known = set(dir(builtins)).union(*(defined(text) for text in code_of(project, rules).values()))

    def there(name, first=None, last=None):  # a file of the project, its line too, or one the change deleted
        path = project / name
        if name.startswith(".cg-docs/evidence/"):  # a record of a run of this work
            return record_at(path).get("report") == report["path"]
        if path.is_file() and first and not covers(rules, name) and path.stat().st_size < 1_000_000:
            return int(last or first) <= len(path.read_bytes().splitlines())
        return path.exists() or any(within(c, name) for c in changed)
    for n, heading, line in said((project / report["path"]).read_text(encoding="utf-8", errors="replace")):
        spans, prose, read = re.findall(r"`([^`]+)`", line), re.sub(r"`[^`]*`", "", line), read + 1
        names = [m.groups() for m in (re.fullmatch(FILE_NAME, s, re.I) for s in spans) if m] + [
            m.groups() for m in re.finditer(FILE_NAME, prose, re.I) if m.group(2)]  # a file in prose counts with a line
        cell = line.strip().strip("|").split("|")[0].strip(" `*'\"") if heading == "## Changed" else ""
        cell = cell if line.lstrip().startswith("|") and not re.search(r"[\s*]", cell) else ""  # no prose, no pattern
        typed = re.findall(TYPED, prose)
        found += [(rule, f"{report['path']}:{n}") for rule, on in (
            ("no-such-file", any(not there(*m) for m in names) or cell and not there(cell)),
            ("unchanged", cell and (project / cell).exists() and not any(within(c, cell) for c in changed)),
            ("unpointed", re.search(MEASURED, line, re.I) and not names and not re.search(r"\bC\d+\b", line)),
            ("undefined", any(name not in known for name in re.findall(r"^([A-Za-z_]\w*)\(", "\n".join(spans), re.M))),
            ("unmatched", any(not held(project, rules, number, s) for s in spans if s in mapped for number in typed))) if on]
    wanted, heading, count = ("### Goal", "### Requirements", "### Checks", "## Data register", "## Slices"), "", set()
    for n, line in enumerate((project / plan["path"]).read_text(encoding="utf-8").splitlines() if plan else [], 1):
        heading = " ".join(line.split()) if re.match(r"#{1,6} ", line) else heading  # a command is no file it builds,
        spans = (re.fullmatch(FILE_NAME, span, re.I) for span in re.findall(r"`([^`]+)`", line))  # but a span that is a name
        named = [m.group(1) for m in [*spans, *re.finditer(FILE_NAME, re.sub(r"`[^`]*`", "", line), re.I)] if m] if (
            heading in wanted) else []
        count |= set(named)
        if any(not there(name) for name in named if within(name, "")):
            found.append(("not-built", f"{plan['path']}:{n}"))
    found = [{"rule": rule, "where": where, "fix": CLAIMS[rule][1]} for rule, where in found]
    record = {"kind": "claims", "check": "claims", "findings": found,
              "commit": git(project, "rev-parse", "--short", "HEAD") or "none", "state": seen(project, report)}
    print(f"claims: {read} lines of the work report; " + (f"the plan names {len(count)} files" if plan else "no plan")
          + "".join(f"\nFLAG {f['rule']}: {f['where']}; fix: {f['fix']}" for f in found)
          + f"\nrecord: {add_record(project, report, 'claims', record)}")
    return 1 if found else 0


# ---------------------------------------------------------------- the rule table

def words(*parts) -> set:
    """The words of four letters or more of a title and its tags, caseless, but for a few that any lesson may use: what
    a near duplicate shares (P9, #234; review of #234, R11)."""
    return set(re.findall(r"\w{4,}", fold(" ".join(str(p) for part in parts for p in ([part] if isinstance(
        part, str) else part))))) - {"after", "before", "check", "checks", "from", "into", "must", "that", "this", "then",
                                    "when", "where", "which", "while", "with"}


def near(one: set, other: set) -> bool:
    """Two records are near when they share three words or more, and three in five of the shorter's words."""
    return len(one & other) >= max(3, 0.6 * min(len(one), len(other)))


def cmd_lessons(args) -> int:
    """The rule table (P9, D247), made by code and never kept by hand: each lesson beside what enforces it, the near
    duplicates by title and tags, version 1's records read as they are and searched too, and each lesson whose check's
    file changed or is gone since the commit that last wrote the lesson, or "cannot tell" in a shallow clone (#283).
    With --like, the records near a lesson still to write. Exit code 1 while a lesson is stale or cannot be told."""
    project = project_from(args.project)
    if project is None:
        return 2
    found = [(a, words(a["title"], a["fields"].get("tags") or [])) for a in artifacts(project) if a["type"] == "solution"]
    if args.like:
        print("\n".join(f"near: {a['path']} ({a['title']})" for a, held in found if near(words(args.like), held))
              or "near: none")
        return 0
    lessons, stale = [a for a, _ in found if a["schema"] == SCHEMA and a["status"] not in SETTLED], 0
    print(f"lessons: {len(lessons)}; version 1: {sum(a['schema'] != SCHEMA for a, _ in found)}, read as they are and "
          f"searched for near duplicates\n| Lesson | Status | Enforced by | Stale |\n|---|---|---|---|")
    shallow = project / (git(project, "rev-parse", "--git-path", "shallow") or "no-such-file")
    cut = shallow.read_text(encoding="utf-8").split() if shallow.is_file() else []  # each oldest commit fetched
    for a in lessons:
        files, commit = enforced_by(a), git(project, "log", "-1", "--format=%h", "--", a["path"])
        moved = [name for name in (git(project, "diff", "--name-only", "--no-renames", "--relative", commit, "--",
                                       *files) or "").split("\n") if name] if files and commit else []
        blind = bool(files and commit and not moved and any(c.startswith(commit) for c in cut) and "\nparent " in (
            git(project, "cat-file", "commit", commit) or ""))  # at the oldest commit fetched, unless it is the first
        stale += bool(moved) or blind
        shown = ", ".join(f"`{n}`" for n in files or [] if blind or n in moved or (project / n).is_file())  # N5
        state = "; ".join(f"{'changed' if (project / name).is_file() else 'gone'} since {commit}: {name}" for name in moved)
        state = f"cannot tell: the history before {commit} is not fetched (git fetch --unshallow)" if blind else state
        print(f"| {a['path']} | {a['status']} | {'by judgement' if files is None else shown or 'no file named'} | "
              f"{state or ('no' if commit or files is None else 'not committed')} |")
    linked = {(a["path"], one_way(s)) for a, _ in found for v in [a["fields"].get("supersedes")]  # a lesson and the
              for s in ([v] if isinstance(v, str) else v if isinstance(v, list) else [])}  # one it replaced: no pair (R11)
    pairs = [f"near: {a['path']} and {b['path']}" for n, (a, x) in enumerate(found) for b, y in found[n + 1:]
             if SCHEMA in (a["schema"], b["schema"]) and near(x, y) and not {(a["path"], b["path"]), (
                 b["path"], a["path"])} & linked]
    print("\n".join(pairs) or "near: none")
    return 1 if stale else 0


# ---------------------------------------------------------------- verifiers and conformance

def principles():
    """Each principle as the frontmatter of its file says it: its ID, its name, its verifier, the stages that
    verifier runs at, since #231 what proves a finding of it (`proof: run`) and how many rounds it has, and since #232
    whether its findings are on the contract or on the standards the work is held to (`axis: contract`).
    Dispatch is computed from these files (plan, section 4.2)."""
    found = []
    for path in sorted((CG_DIR / "principles").glob("P*.md")):
        fields = read_frontmatter(path.read_text(encoding="utf-8"))[0]
        found.append({**{key: str(fields.get(key, "")) for key in ("id", "name", "verifier", "proof", "rounds")},
                      "axis": "contract" if fields.get("axis") == "contract" else "standards", "path": path,
                      "stages": [stage.strip() for stage in str(fields.get("stages", "")).split(",") if stage.strip()]})
    return found


def work_files(project: Path, a: dict):
    """The files a lens of a pack is matched against: for a plan the files its slices list, for a work
    report the files changed since its first tier record. None when code cannot tell, and
    then no lens is ruled out: git cannot say, or a slice lists a folder or a pattern."""
    if a["type"] == "plan":  # a name is a folder when the project holds one, data.raw/ too (review of #228)
        names = slice_files(project, a)
        return None if any("*" in name or (project / name).is_dir() or "." not in posixpath.basename(name)
                           for name in names) else names
    return changes(project, a, base_of(project, a, True))[0] if a["type"] == "work-report" else []


def dispatch(project: Path, a: dict, stage: str):
    """The verifiers that check an artifact at a stage, computed and never remembered: one for each
    principle whose `stages` names the stage, and one for each lens of an installed pack that serves
    such a principle and whose `when` fits the files and the track of the work (ADR 0003, rule 2).
    Each reads its principle file, and its lens when there is one: lenses/<verifier>.md in core."""
    files, track, found = work_files(project, a), a["fields"].get("track"), []
    lenses = [(pack, lens) for pack in discover_packs()[0]
              for lens in (read_pack(Path(pack["path"]) / "pack.json")[0] or {}).get("lenses") or []
              if isinstance(lens, dict)]
    for p in (p for p in principles() if stage in p["stages"]):
        own, held = CG_DIR / "lenses" / f"{p['verifier']}.md", {k: p[k] for k in ("name", "proof", "rounds")}
        found.append({"verifier": p["verifier"], "principle": p["id"], **held,
                      "reads": [p["path"]] + [own] * own.is_file()})
        for pack, lens in lenses:
            when = lens.get("when") if isinstance(lens.get("when"), dict) else {"files": lens.get("when")}
            patterns = listed(project, when["files"]) if isinstance(when.get("files"), str) else []
            name = f"{pack['name']}.{lens.get('id')}"  # a pack installed twice gives its lens once (review of #228)
            # A trigger that code cannot read rules nothing out. A lens of a track checks the work of that track alone.
            if lens.get("principle") == p["id"] and when.get("track") in (None, track) and (
                    files is None or not patterns or any(covers(patterns, f) for f in files)) and all(
                    v["verifier"] != name for v in found):
                found.append({"verifier": name, "principle": p["id"], **held,
                              "reads": [p["path"], Path(pack["path"]) / str(lens.get("file"))]})
    return found


def cg_line(project: Path, *words) -> str:
    """A line of cg.py as the agent runs it, with the interpreter, this file and the project filled in."""
    return " ".join([f'"{sys.executable}"', f'"{Path(__file__).resolve()}"', *words, f'--project "{project.as_posix()}"'])


def kickoff(project: Path, a: dict, stage: str, v: dict) -> str:
    """The text that starts one verifier: templates/kickoff.md, with nothing filled in but paths and
    IDs that code computes. No line of an artifact and no word of the agent that did the work goes
    into it, and the command takes none, so no kickoff holds the author's explanation (P5)."""
    def names(files):
        more = f" There are {len(files) - 30} more. See `git status --short`." if len(files) > 30 else ""
        return json.dumps(files[:30]) + "." + more

    def approval_link(artifact):  # a link of the frontmatter, which the author can edit, is passed on only when code
        value = str(artifact["fields"].get("approval") or "")  # holds it as what it names (review of #228)
        held = record_at(project / value) if posixpath.normpath(value).startswith(".cg-docs/approvals/") else {}
        return value if (held.get("artifact"), held.get("hash")) == (artifact["path"], text_hash(artifact["body"])) else None
    values = {"cg": CG_DIR.as_posix(), "verifier": v["verifier"], "principle": f"{v['principle']} {v['name']}",
              "stage": stage, "project": project.as_posix(), "artifact": a["path"], "contract": "none",
              "evidence": "none", "run": "none at this stage, so point at a file and a line", "rerun": "none at this stage",
              "cleared": "", "earlier": "",
              "reads": "\n".join(f"{number}. {Path(path).as_posix()}"
                                 for number, path in enumerate([CG_DIR / "verifier.md", *v["reads"]], 1))}
    if a["type"] == "plan":
        intents = [path for path in plan_intents(a)
                   if (decided_intent(project, path) or {}).get("path") == path]
        if not intents:
            contract = "it names no intent that the human decided"
        elif len(intents) == 1:
            contract = f"the human decided the intent it is built on, {intents[0]}"
        else:
            contract = f"the human decided the intents it is built on, {', '.join(intents)}"
        values["contract"] = "in the plan itself; " + contract
    elif a["type"] == "work-report":
        base, plan = base_of(project, a, True), plan_of(project, a)
        _, earlier, both, missing = changes(project, a, base)
        exception = ", except the files named below as outside the change" if earlier else ""
        if earlier or both or missing:
            values["earlier"] = "\nThese files already differed before the first tier record."
            if earlier:
                values["earlier"] += f" Outside the change, still as they were then: {names(earlier)}"
            if missing:
                values["earlier"] += f" Git cannot find {missing} earlier files by their recorded keys."
            if earlier or missing:
                values["earlier"] += (' Read the "Changed" table of the work report to check these exclusions. '
                                      'If it lists one of these files, review it and flag it.')
            if both:
                values["earlier"] += (f" Review these files declared or changed again: {names(both)} In any finding "
                                      "on one, say that git cannot separate the earlier edits from this work.")
        values.update(
            artifact=f"every file that differs from commit {base} (`git diff --relative --name-status {base}`), each file "
                     f"that no commit holds (`git status --short`){exception}, and the work report {a['path']}",
            contract='no plan: this is quick work, and what the human asked is under "Asked" in the work report',
            evidence=f".cg-docs/evidence/{Path(a['name']).stem}/ and .cg-docs/approvals/",
            run=cg_line(project, "evidence", "--run", '"<the command>"', "--report", f'"{a["path"]}"'),
            rerun=cg_line(project, "evidence", "--rerun", "--report", f'"{a["path"]}"') if plan else
            "none: no plan declares a check for this work")
        if plan and is_approved(project, plan) and rows_of(plan["body"], "## Data register", 6, []):
            values["cleared"] = (  # gate rerun 25: worker.md keeps closed the data a kickoff names no decision for
                " The checks that line runs read the data files that the plan's data register lists. The human approved "
                "the plan with that register: that is their recorded decision that its checks read them, through that "
                "line alone, which shows you no line a check prints. Open no data file yourself.")
        if plan:
            record = approval_link(plan)
            values["contract"] = f"the plan {plan['path']}, " + (
                "which the human has not approved as it now reads" if not is_approved(project, plan) else
                f"which the human approved as the record {record} holds it" if record else
                "which the human approved as it now reads; the record it names under approval is not that yes")
    elif a["type"] == "solution":  # what a lesson cites is in the records of the work that fixed the mistake (#234)
        values["evidence"] = "the records under .cg-docs/evidence/ of the work report the lesson names, two of which it cites"
    template = (CG_DIR / "templates" / "kickoff.md").read_text(encoding="utf-8")
    return re.sub(r"\{([a-z]+)\}", lambda m: values.get(m.group(1), m.group(0)), template).strip()


def staged(project: Path, arg: str, stage):
    """The artifact that the verifiers of a stage look at, or of any stage when none is given, as
    read_artifact reads it. When the file is none, a line says so. Its name is in every kickoff, so it is
    one that cg.py new makes, in the folder of its type, and carries no other words (review of #228)."""
    at = artifact_at(project, arg)
    if at and (at[1] == STAGES[stage] if stage else at[1] in STAGES.values()):
        folder = (project / ".cg-docs" / ARTIFACT_FOLDERS[at[1]]).resolve()
        if at[0].parent == folder and re.fullmatch(r"\d{4}-\d\d-\d\d-[a-z0-9-]{1,60}\.md", at[0].name):
            return read_artifact(*at, project)
        print(f"the verifiers check {article(at[1])} as cg.py new names it, YYYY-MM-DD-<its title in 60 characters at "
              f"most>.md in .cg-docs/{ARTIFACT_FOLDERS[at[1]]}/, because the kickoff names the file; this is not one: {arg}")
        return None
    print(f"at the {stage} stage the verifiers check {article(STAGES[stage])} of this project, and this is none: {arg}"
          if stage else f"not a plan, a work report or a solution of this project: {arg}")


def cmd_verifiers(args) -> int:
    """Print the verifiers that check an artifact at a stage: each with the kickoff that starts it,
    and the line that records its verdict. Then the line that lists the verdicts."""
    project = project_from(args.project)
    a = staged(project, args.artifact, args.stage) if project else None
    if a is None:
        return 2
    target = ["conformance", f'"{a["path"]}"', "--stage", args.stage]
    found = [{**v, "reads": [Path(path).as_posix() for path in v["reads"]],
              "kickoff": kickoff(project, a, args.stage, v),
              "record": cg_line(project, *target, "--verifier", v["verifier"], "--verdict",
                                f"<{', '.join(VERDICTS[:-1])} or {VERDICTS[-1]}>", "--review",
                                "<independent or self-review>")} for v in dispatch(project, a, args.stage)]
    if args.json:
        print(json.dumps(found, indent=2, sort_keys=True))
        return 0
    print(f"stage: {args.stage}\nartifact: {a['path']}\n"
          f"verifiers: {'; '.join(v['verifier'] + ' (' + v['principle'] + ')' for v in found) or 'none'}")
    named, tracks = a["fields"].get("track"), [track for pack in discover_packs()[0] for track in pack["tracks"]]
    left = [] if named in tracks else [track for track in tracks if len(dispatch(  # agents forget or misspell it (#298)
        project, dict(a, fields=dict(a["fields"], track=track)), args.stage)) > len(found)]
    if left:
        print(f"track: {named or 'none'}, so no checker of a track ({', '.join(left)}) is listed. If the human started this "
              "work with a track's command, such as /cr, write `track: <name>` in its frontmatter and run this line again")
    for v in found:
        print(f"\n== {v['verifier']} ({v['principle']} {v['name']})\nkickoff:\n{v['kickoff']}\nrecord: {v['record']}")
    print(f"\nthen: {cg_line(project, *target)}")
    return 0


def verdicts(project: Path, a: dict):
    """(path, verdicts): the conformance record of an artifact, one file under .cg-docs/conformance/
    in a folder named as the artifact's, and every verdict in it, oldest first. One line holds one
    verdict, and a line is only ever added: verdicts recorded at the same moment are all kept, and
    none is written over. A line that cannot be read, or that is no verdict code writes for this
    artifact, with its kind of review, stays where it is and counts for nothing (review of #228)."""
    path, found = project / ".cg-docs" / "conformance" / ARTIFACT_FOLDERS[a["type"]] / f"{Path(a['name']).stem}.jsonl", []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []:
        try:
            found.append(json.loads(line))
        except ValueError:
            pass
    given = {"UNVERIFIED", *(verdict.replace("-", " ") for verdict in VERDICTS)}
    return path, [v for v in found if isinstance(v, dict) and v.get("artifact") == a["path"]
                  and v.get("review") in REVIEWS and v.get("verdict") in given]


def seen(project: Path, a: dict, pending=None) -> str:
    """What a verdict is given on: the text of a plan or a solution; for a work report, which changes as it
    is filled in, the state of each file the work changed since it began (review of #228)."""
    if a["type"] == "work-report":
        return work_state(project, a, [""], base_of(project, a, True), pending)
    return text_hash(a["body"])


def standing(project: Path, a: dict, stage: str):
    """Where an artifact stands at a stage: (stage, verifier, verdict) for each verifier that dispatch()
    names, with its newest verdict on record, or None. A verdict says under `earlier` whether what it
    was given on has changed since. What applies is computed again each time, as the work now is."""
    now_seen = seen(project, a)
    newest = {v.get("verifier"): {**v, "earlier": v.get("on") not in (None, now_seen)}
              for v in verdicts(project, a)[1] if v.get("stage") == stage}
    return [(stage, v, newest.get(v["verifier"])) for v in dispatch(project, a, stage)]


def record_rows(project: Path, a: dict, stage=None):
    """standing() at one stage, or at each stage of the artifact's type, with its plan's first for work on a plan."""
    plan = plan_of(project, a) if a["type"] == "work-report" and not stage else None
    rows = standing(project, plan, "plan") if plan else []
    for each in [stage] if stage else [s for s, kind in STAGES.items() if kind == a["type"]]:
        rows += standing(project, a, each)
    return rows


def proven(project: Path, finding: str, a: dict, run: bool = False):
    """(pointer, sentence) when a finding opens with proof that code can open: a line of a file of the
    project that no data rule names, as path:line or path:first-last, or a record of a run of this work
    under .cg-docs/evidence/. Marks of Markdown around the pointer, and a column after the line, are
    read past (review of #228). Else None. Whether the pointer shows what the sentence says is for the
    reader to judge. With run, as P5 asks: only the record of a run of this work that failed, and that
    holds its command whole, so that anyone can run it again (#231), on the files as they now are (review of #231)."""
    found = re.match(r"[`*\"']*(.{1,400}?)(?::(\d+)(?:-(\d+)|:\d+)?)?[`*\"']*:\s+(\S.*)$", finding)
    name = data_path(project, found.group(1).strip("`*\"' ")) if found else ".."
    rules = data_rules(project)  # the kickoff clears no data file
    runs = [p.relative_to(project).as_posix() for p, r in records(project, a, "any") if r.get("kind") in (
        "check", "repro", "rerun", "scope", "claims") and r.get("report") == a["path"] and (not run or (r.get("exit") or any(
            r.get("exits") or [])) and r.get("command-digest") == sha_of(str(r.get("command")))
            and current(project, a, p, r))] \
        if a["type"] == "work-report" else []  # #229, #230, #231
    try:
        if project not in (project / name).resolve().parents or covers(rules, name):  # a link that leaves is no file
            return None
        with open(project / name, "rb") as handle:  # its lines are counted, and nothing of it is kept
            lines = sum(1 for _ in handle)
    except (OSError, ValueError):
        return None
    first, last = (int(found.group(2)), int(found.group(3) or found.group(2))) if found.group(2) else (0, 0)
    held = name in runs if not first else not run and 1 <= first <= last <= lines and (
        name in runs or not name.startswith(".cg-docs/evidence/"))
    return (name + (f":{first}" + f"-{last}" * bool(found.group(3)) if first else ""), found.group(4)) if held else None


def said_of(line) -> str:
    """The sentence of a line under `unverified` or `dropped`: since #232 a finding there keeps its priority beside it."""
    return str(line.get("what", "")) if isinstance(line, dict) else str(line)


def cmd_conformance(args) -> int:
    """Record the verdict of one verifier on an artifact, or list its conformance record.

    A verdict is recorded only for a verifier that dispatch() names, and only with the kind of
    review that gave it. Code opens the proof of each finding: a finding with none goes under
    `unverified`, or for a principle whose proof is a run under `dropped`, beside the findings the verifier
    dropped; a FLAG whose findings all lack it is recorded as UNVERIFIED. A principle may bound its rounds,
    one for each state of the change (#231). A record holds
    pointers and short sentences, and names no person. With no --verifier, the newest verdict of
    each verifier is listed, for work on a plan the plan's too. Exit code 1 while a verifier has
    given none: that is what keeps sign-off from being offered.
    """
    project = project_from(args.project)
    a = staged(project, args.artifact, args.stage) if project else None
    if a is None:
        return 2
    path = verdicts(project, a)[0]
    if args.verifier:
        if not (args.stage and args.verdict and args.review):
            print("to record a verdict give --stage, --verifier, --verdict and --review: independent when another agent "
                  "in a fresh context gave the verdict on the kickoff alone, self-review when the agent that did the "
                  "work gave it")
            return 2
        named, on = {v["verifier"]: v for v in dispatch(project, a, args.stage)}, seen(project, a)
        findings, refused = [" ".join(text.split()) for text in args.finding or [] if text.strip()], []
        note, rule = " ".join((args.note or "").split()), named.get(args.verifier) or {}
        # A round is the verdict on one state of the change; a bound of rounds is P5's (#231): three, and two that
        # reproduced nothing are doubt theater. Each round's newest verdict counts.
        given = [v for v in verdicts(project, a)[1] if (v.get("stage"), v.get("verifier")) == (args.stage, args.verifier)]
        ends = [v for n, v in enumerate(given) if n + 1 == len(given) or given[n + 1].get("on") != v.get("on")]
        bound, fresh = int(rule["rounds"]) if str(rule.get("rounds")).isdigit() else 0, not given or given[-1]["on"] != on
        if bound and fresh and len(ends) >= bound:
            refused.append(f"{args.verifier} has had its {bound} rounds on this work, one for each state of the change; "
                           f"a round more is not run, and its findings go to the human")
        elif bound and fresh and [v.get("verdict") for v in ends[-2:]] == ["UNVERIFIED"] * 2:
            refused.append(f"the last two rounds of {args.verifier} gave findings and reproduced none, which is doubt "
                           f"theater (P5): it stops, and the human decides on what the record holds")
        if args.verifier not in named:
            refused.append(f"{args.verifier} is no verifier of the {args.stage} stage for {a['path']}; code says which "
                           f"ones run: {', '.join(named) or 'none'}")
        if (args.verdict == "FLAG") != bool(findings):
            refused.append("a FLAG comes with each finding, given once each with --finding, and any other verdict "
                           "comes with none: one finding makes the verdict a FLAG")
        if args.verdict in VERDICTS[2:] and not note:
            refused.append(f"{args.verdict} needs --note: what kept the verifier from checking, or why the principle "
                           f"does not apply to this work")
        level = {text: (re.findall(PRIORITY + r"\s*;", text) or re.findall(PRIORITY, text) or [""])[-1]
                 for text in findings}  # findings keep P0 to P3 (#232)
        if not all(level.values()):
            refused.append("each finding ends with its priority, P0 to P3, and its fix in brackets, as the verdict block of "
                           "verifier.md writes it, such as (P1; fix: the change); give each finding whole, as the verifier "
                           "wrote it, and start a verifier that gave none once more on the same kickoff")
        if refused:
            return say(refused)
        run = rule.get("proof") == "run"  # P5: a finding stands only on a run that reproduced it (#231)
        opened = [(text, proven(project, text, a, run)) for text in findings]
        lost = [text[:300] for text, p in opened if not p]
        entry = {"artifact": a["path"], "stage": args.stage, "verifier": args.verifier,
                 "principle": named[args.verifier]["principle"],
                 "verdict": args.verdict.replace("-", " ") if any(p for _, p in opened) or not findings else "UNVERIFIED",
                 "review": args.review, "findings": [{"where": p[0], "what": p[1][:300], "priority": level[text]}
                                                     for text, p in opened if p],
                 "unverified": [] if run else [{"what": text[:300], "priority": level[text]} for text, p in opened if not p],
                 "note": note[:300], "on": on, "time": now(),  # on what it was given
                 "dropped": [" ".join(t.split())[:300] for t in args.dropped or [] if t.strip()] + [
                     f"not reproduced: {text}" for text in lost] * run, **({"round": len(ends) + fresh} if bound else {})}
        problem = "a line added after one that was cut short could not be read"
        for _ in range(3):  # so look after each write, and add it again
            try:
                append_line(path, json.dumps(entry, ensure_ascii=False) + "\n", project)
            except OSError as error:  # a file held by another program, as a sync client may hold one
                problem = str(error)
                continue
            if entry in verdicts(project, a)[1]:
                break
        else:  # never said to be recorded when it is not (review of #228)
            return say([f"the verdict of {args.verifier} is not recorded, because three writes left no line that code "
                        f"can read ({problem}); run the line again"])
        print(f"recorded: {args.verifier} ({entry['principle']}) at the {args.stage} stage: {entry['verdict']}, "
              f"{REVIEWS[args.review]}" + f", round {entry.get('round')} of {bound}" * bool(bound) + "".join(
                  f"\n{key}: {said_of(text)}" for key in ("unverified", "dropped") for text in entry[key]))
        if lost:
            print("  code found no proof it can open at the start of a finding " + (
                "not reproduced: the record of a run of this work that failed on the files as they now are and holds its "
                "command whole" if run else
                "unverified: a line of a file of the project that is no data file, written path:line, or the record of "
                "a run of this work under .cg-docs/evidence/"))
        print(f"record: {path.relative_to(project).as_posix()}")
        return 0
    rows = record_rows(project, a, args.stage)
    missing = [f"{stage} {v['verifier']}" for stage, v, given in rows if not given]
    shown = [given for *_, given in rows if given]
    if args.table:  # D6 of #233: the record as the final report shows it, written by code
        count = [len(g.get("findings") or []) + len(g.get("unverified") or []) if g else 0 for *_, g in rows]
        print("\n".join(["| Stage | Principle | Verifier | Verdict | Review | Findings |", "|---|---|---|---|---|---|"] + [
            f"| {s} | {v['principle']} | {v['verifier']} | " + (f"{g['verdict']} | {g['review']}" + (
                ", on an earlier state" if g["earlier"] else "") if g else "no verdict | none") + f" | {n} |"
            for (s, v, g), n in zip(rows, count)]))
        return 1 if missing else 0
    if args.json:
        print(json.dumps({"artifact": a["path"], "verdicts": shown, "missing": missing}, indent=2, sort_keys=True))
        return 1 if missing else 0
    for stage, v, g in rows:
        print(f"{stage} {v['principle']} {v['verifier']}: " + ("no verdict" if not g else (
            f"{g.get('verdict')}, {REVIEWS.get(g.get('review'))}" + f", round {g.get('round')} of {v.get('rounds')}"
            * bool(g.get("round")) + ", on an earlier text" * g["earlier"]
            + "".join(f"\n  finding: {f.get('where')}: {f.get('what')}" for f in g.get("findings") or [])
            + "".join(f"\n  {key}: {said_of(text)}" for key in ("unverified", "dropped") for text in g.get(key) or [])
            + f"\n  note: {g.get('note')}" * bool(g.get("note")))))
    kinds = [g.get("review") for g in shown]
    print(f"missing: {'; '.join(missing) or 'none'}\nindependent review: {kinds.count('independent')}; "
          f"self-review: {kinds.count('self-review')}")
    if a["type"] == "work-report" and not args.stage:
        print("sign-off: " + ("blocked until each verifier under missing has given a verdict" if missing
                              else "every verifier has given a verdict"))
    return 1 if missing else 0


# ---------------------------------------------------------------- the review and the human's decisions

def review_of(project: Path, a: dict, stage: str = "review"):
    """(missing, findings): where the review of a work report stands (#232). The verifiers of the review stage with no
    verdict, and each finding of the newest verdict of each, the unverified ones too: the contract's part first, then the
    standards', each by priority, numbered F1, F2 and so on in that order, with the human's newest decision on it. The
    conformance record holds the findings, and nothing else does. A decision names a finding by a digest of its
    verifier, pointer and sentence, so it holds for that finding alone; a fix holds until a verifier finds it again on
    another state of the change, and an amend until the human approves the plan again (#271). At sign-off (D2 of #233),
    in the order of the record, O1, O2 for the findings of P2 and K1, K2 for the others, P8's."""
    axis, rows, decided, found = {p["id"]: p["axis"] for p in principles()}, standing(project, a, stage), {}, []
    plan = plan_of(project, a)
    then = (approvals(project, plan)[-1:] or [{}])[0].get("hash") if plan else None  # the plan's newest approval
    for record in approvals(project, a):
        decided.update({d.get("finding"): d for d in record.get("decisions") or [] if isinstance(d, dict)})
    for _, v, g in rows:
        for f in [*((g or {}).get("findings") or []), *((u if isinstance(u, dict) else {"what": u})
                                                        for u in (g or {}).get("unverified") or [])]:
            key = sha_of(json.dumps([v["verifier"], f.get("where"), f.get("what")]))[7:23]
            d = decided.get(key) or {}
            held = d and (d.get("decision") != "fix" or d.get("on") == g.get("on")) and (
                d.get("decision") != "amend" or d.get("plan") == then)
            found.append({"part": axis.get(v["principle"], "standards"), "priority": f.get("priority") or "P?",
                          "principle": v["principle"], "verifier": v["verifier"], "where": f.get("where"),
                          "what": f.get("what"), "proven": bool(f.get("where")), "earlier": g["earlier"], "finding": key,
                          "on": g.get("on"), "plan": then, "decision": d.get("decision") if held else None,
                          "reason": d.get("reason", "") if held else "", "by": d.get("by", "human") if held else None})
    found.sort(key=lambda f: (stage != "review" or f["part"] != "contract", f["priority"] * (stage == "review")))
    for f in found:  # each part apart, and never ranked across
        letter = "F" if stage == "review" else "O" if f["principle"] == "P2" else "K"
        f["id"] = f"{letter}{1 + sum(g.get('id', '')[:1] == letter for g in found)}"
    return [f"{stage} {v['verifier']}" for _, v, g in rows if not g], found


def to_human(f):
    """A flag of sign-off that goes to the human (D2 of #233): each of ownership, and one of record that the coordinator
    may not accept or drop, of P0 or P1 or with no priority, as R79 has it at the review (R3 of #233's review)."""
    return f["id"][0] == "O" or f["id"][0] == "K" and f["priority"] not in ("P2", "P3")


def the_answer(project: Path, reply: str, ids, waiting, agent=False, stage="review"):
    """(decisions, refused, name, email): what the human decided on findings of a review, from their reply alone (P2,
    #232). Each part of the reply names findings by ID, or all of those that wait, and one decision: fix, accept with
    the reason in their words, or drop. A part ends at ; or a new line, or where the next part begins. Anything more in
    a part, a question, an opening no, or two decisions for one finding refuses the whole reply, as the_yes refuses a
    yes that says more, and the human is asked again. The coordinator's decisions (agent, #267) are read the same way,
    and a drop needs its written reason too. Only the coordinator amends, with the change, which names a slice or a
    check, or disputes, with why and a pointer, each finding by its ID (#271). At sign-off it accepts or drops a flag,
    K1, with its reason, which decides no other finding, and decides nothing else (D2 of #233)."""
    said, decided, every, refused, signing = reply.strip(), {}, [], [], stage == "sign-off"
    reasoned = ("accept", "drop", *OWN) if agent else ("accept",)
    ruled = r"\b(?:" + "|".join(w for w in DECIDE if (agent or DECIDE[w] not in OWN) and (
        not signing or DECIDE[w] in ("accept", "drop"))) + r")\b"
    shape = {"amend": "the change to the plan, naming its slice or check (S<n> or C<n>)",
             "dispute": "why it is wrong, with a pointer such as R/a.R:12, a commit or another finding"}
    form = "K1 accept: <the reason>; K2 drop: <the reason>" if signing else "F1 fix; F2 accept: <the reason>; F3 drop" + (
        f"; F4 amend: <{shape['amend']}>; F5 dispute: <{shape['dispute']}>" * agent)
    tag = r"\b[OK]\d+\b" if signing else r"\bF\d+\b"
    other, deciding = (r"\b[FOK]\d+\b", r"\b(?:" + "|".join(DECIDE) + r")\b") if signing else (tag, ruled)  # R13 of #233's review
    subject = rf"(?:{tag}|\b(?:" + "|".join(EVERY) + r")\b)"
    begins = rf"\s*(?:{subject}(?:\s*(?:,|&|\band\b|\by\b)\s*{subject})*\s*[:\-–]?\s*{ruled}|{ruled}\s+{subject})"
    filler = {w for phrase in FILLER + YES + ("and", "y", "finding", "findings", "of", "them") for w in plain(phrase).split()}

    def extra(text):  # the words of a part that name no finding and are no filler
        return [w for w in plain(re.sub(tag, " ", text, flags=re.I)).split() if w not in filler and w not in EVERY]
    if not said:
        refused.append("give the human's reply, word for word, with --reply")
    elif re.match(SAYS_NO, said.lower()) or re.search(r"[?¿]", said):
        refused.append(f'"{said}" says no, not yet, or asks something; nothing is recorded: answer what it asks, then '
                       f'ask again for a decision on each finding')
    parts = []
    for chunk in re.split(r"[;\n]+", said) if not refused else []:
        start = 0
        for cut in re.finditer(rf"(?:[,.]|\band\b|\by\b)(?={begins})", chunk, re.I):
            if re.search(ruled, chunk[start:cut.start()], re.I):  # a new part begins only after a decision
                parts.append(chunk[start:cut.start()])
                start = cut.end()
        parts.append(chunk[start:])
    for part in (part.strip() for part in parts if part.strip()):
        word = re.search(ruled, part, re.I)
        if not word:
            refused.append(f'"{part}" gives no decision; give each finding one in this form: {form}')
            continue
        kind, head, tail = DECIDE[word.group(0).lower()], part[:word.start()], part[word.end():]
        lead = None if re.search(subject, head, re.I) else re.match(rf"(?:\s*(?:{subject}|,|&|\band\b|\by\b))+", tail, re.I)
        head, tail = (head + lead.group(0), tail[lead.end():]) if lead else (head, tail)
        reason = re.sub(r"^[\s:,.–—-]*(?:(?:because|since|as|porque)\b)?[\s:,]*", "", tail).strip()
        named = [n.upper() for n in re.findall(tag, head, re.I)]
        if extra(head) or kind not in reasoned and (extra(tail) or re.search(tag, tail, re.I)):
            refused.append(f'"{part}" says more than which findings and one decision; ask for each decision in this form: '
                           f'{form}')
        elif kind in reasoned and (not extra(reason) or re.match(SAYS_NO + r"\W*(?:now|yet)?\W*$", reason.lower())
                                   or re.fullmatch(NOT_FILLED, reason.lower().strip(" .!"))):
            refused.append(f'"{part}" {kind}s with no reason; give it in words, such as F2 {kind}: '
                           f'<{shape.get(kind, "why")}>')
        elif kind in ("accept", "drop") and re.match(CONDITION, plain(reason)):
            refused.append(f'"{part}" {kind}s on a condition, so it decides nothing yet; ask whether it is decided as it '
                           f'is, and why, or what has to happen first')
        elif kind in reasoned and kind != "dispute" and re.search(rf"{other}\s*[:\-–]?\s*{deciding}|{deciding}\s+{other}",
                                                                  reason, re.I):
            refused.append(f'"{part}" gives another finding a decision inside its reason; ask for each decision in this '
                           f'form: {form}')
        elif kind in OWN and re.search(rf"\b(?:{'|'.join(EVERY)})\b", head, re.I):
            refused.append(f'"{part}" {kind}s all at once; give each finding its own {kind}, by its ID')
        elif kind == "amend" and not re.search(r"\b[SC]\d+\b", reason):
            refused.append(f'"{part}" names no slice or check of the plan; name the one it changes or adds, such as '
                           f'F2 amend: add GLOSSARY.md to the files of S2')
        elif kind == "dispute" and not (re.search(POINTER, reason, re.I) or set(re.findall(
                r"\bF\d+\b", reason.upper())) & set(ids) - set(named) or any(git(  # or a commit that git knows
                    project, "cat-file", "-e", f"{sha}^{{commit}}") is not None for sha in re.findall(
                        r"\b[0-9a-f]{7,40}\b", reason, re.I))):
            refused.append(f'"{part}" disputes with no pointer; give a file and line, a commit or another finding of '
                           f'this review that it contradicts, such as F2 dispute: <why>, see R/a.R:12')
        elif re.search(rf"\b(?:{'|'.join(EVERY)})\b", head, re.I):
            every.append((kind, reason * (kind in reasoned)))
        elif not named and len(waiting) != 1:
            refused.append(f'"{part}" names no finding; name each by its ID, or say all')
        for name in named or (waiting if not every and len(waiting) == 1 and not refused else []):
            if name not in ids:
                refused.append(f"{name} is no finding of this review; route lists them")
            elif decided.setdefault(name, (kind, reason * (kind in reasoned))) != (kind, reason * (kind in reasoned)):
                refused.append(f"{name} is given two decisions; ask which one stands")
    if len(set(every)) > 1:
        refused.append("all is given two decisions; ask which one stands")
    for name in waiting if every else []:
        decided.setdefault(name, every[0])
    more, name, email = ([], "", "") if agent else who(project)
    return decided, refused + more, name, email


def cmd_route(args) -> int:
    """List the findings of the review of a work report, the contract's apart from the standards', each by priority,
    with the decision on each and where it goes; or record the coordinator's decisions (--decide, #267; amend and
    dispute, #271), marked as the agent's for the human's confirmation, or the human's from their reply (#232). Exit
    code 1 while a verifier of the review stage gave no verdict or a finding waits for a decision. At sign-off (D2 of
    #233) a flag of ownership, and one of record of P0 or P1, goes to the human; the coordinator decides the others."""
    project, stage = project_from(args.project), args.stage
    a = staged(project, args.report, stage) if project else None
    if a is None:
        return 2
    (missing, found), plan = review_of(project, a, stage), plan_of(project, a)
    waiting = [f["id"] for f in found if not f["decision"] and not (stage == "sign-off" and to_human(f))]
    goes = {"fix": "back to the work: " + ("/cg work fixes it in this work report, within the plan's slices and checks, "
                                           "with no amendment" if plan else "quick work does it in this work report"),
            "accept": "kept for the final report, with its reason", "drop": "closed, with no change",
            "amend": "a proposed amendment under ## Decisions, marked ★★ in the final report; the plan changes only "
                     "through /cg plan and the human's plain yes", "dispute": "kept for the final report, marked ★★, "
                     "with why it is wrong and its pointer, for the human's last word"}
    said, agent = (args.reply, False) if args.reply is not None else (args.decide, True)
    if said is not None and (why := held_back(project, a)):
        return say([why])
    if said is not None:
        if not agent and stage == "sign-off":
            return say(["at sign-off the human answers in the one reply to the final report, as approve reads it"])
        if missing or not found:
            print(f"refused: the {stage} is not done: {'; '.join(missing)} gave no verdict" if missing else
                  "nothing to decide: no verifier found anything in this work")
            return 1 if missing else 0
        decided, refused, name, email = the_answer(project, said, [f["id"] for f in found], waiting, agent, stage)
        refused += [f"{f['id']} is a {f['priority']}: " + ("the coordinator fixes, amends or disputes each P0 and P1, and "
                    "only the human accepts or drops one, in the final reply" if stage == "review" else "only the human "
                    "accepts or drops a P0 or P1: fix what it names by writing the record and run the verifiers once more, "
                    "or cite it in its row of the decisions list and in the final report") for f in found
                    if agent and decided.get(f["id"], ("fix",))[0] not in ("fix", *OWN) and f["priority"] not in ("P2", "P3")
                    and f["id"][0] != "O"]  # R79, at sign-off too (R3 of #233's review)
        refused += [f"{f['id']} is a flag of {f['verifier']}: it goes to the human, cited in its row of the decisions list, "
                    f"and the coordinator never accepts or drops one" for f in found if f["id"] in decided and f["id"][0] == "O"]
        refused += [f"{f['id']} holds the human's {f['decision']}: the coordinator decides only findings that wait"
                    for f in found if agent and f["id"] in decided and f["by"] == "human"]
        if refused:
            return say(refused)
        record = {"artifact": a["path"], **({"decide": said, "by": "agent"} if agent else {
            "reply": said, "name": name, "email": email}), "time": now(), "decisions": [
            {**{k: f[k] for k in ("id", "finding", "on", "plan", "verifier", "principle", "priority", "where")},
             "decision": decided[f["id"]][0], "reason": decided[f["id"]][1], "by": "agent" if agent else "human"}
            for f in found if f["id"] in decided]}
        folder = project / ".cg-docs" / "approvals"
        target = folder / f"{Path(a['name']).stem}.route.{len(list(folder.glob(Path(a['name']).stem + '.route.*.json'))) + 1}.json"
        back = a["status"] == "completed" and any(d["decision"] == "fix" for d in record["decisions"])
        print("".join(f"recorded: {d['id']} {d['decision']}{': ' + d['reason'] if d['reason'] else ''}\n"
                      for d in record["decisions"]) + f"record: {write_record(project, target, record)}\nby: " + (
                          "the coordinator, for the human's confirmation" if agent else f"{name} <{email}>"))
        if back:  # a finding the human sends back to the work reopens it, and its plan (R2 of #233's review)
            for path in [a["path"]] + [plan["path"]] * bool(plan and plan["status"] == "completed"):
                set_front(project / path, {"status": "in-progress"}, project)
                print(f"{path} is in-progress again, since a finding goes back to the work")
        return 0
    shown = [{**{k: f[k] for k in ("id", "part", "priority", "principle", "verifier", "where", "what", "proven", "earlier",
                                   "decision", "reason", "by")}, "next": goes.get(f["decision"], "waits for a decision") if
              not (stage == "sign-off" and to_human(f)) else "to the human: cite it in its row of the decisions list and "
              "in the final report"} for f in found]
    if args.json:
        print(json.dumps({"report": a["path"], "missing": missing, "findings": shown, "waiting": waiting}, indent=2))
        return 1 if missing or waiting else 0
    lines = [f"{stage}: {a['path']}", f"missing: {'; '.join(missing) or 'none'}"] + ["findings: none"] * (not found)
    for part in (("contract", "standards") if stage == "review" else ("contract standards",)) if found else ():
        lines.append(f"{part} findings: {sum(f['part'] == part for f in shown)}" if stage == "review" else
                     f"findings: {len(shown)}")
        lines += [f"{f['id']} {f['priority']} {f['verifier']} ({f['principle']}): {f['where'] or 'no proof'}: {f['what']}"
                  + ", given on an earlier state of the change" * f["earlier"] + "\n  decision: " + (
                      f"{f['decision']}{': ' + f['reason'] if f['reason'] else ''}" + " (the coordinator's, for the "
                      "human's confirmation)" * (f["by"] == "agent") if f["decision"] else "none yet")
                  + f"; next: {f['next']}" for f in shown if f["part"] in part.split()]
    guide = "the review playbook" if stage == "review" else "section 7 of the work playbook"
    print("\n".join(lines + [f"waiting: {', '.join(waiting) or 'none'}", "next: " + (
        f"start each verifier under missing, as {guide} says" if missing else
        f"the coordinator decides on each finding under waiting, as {guide} says, and route records it with "
        "--decide" if waiting else "the work goes back for each finding to fix" if any(f["decision"] == "fix" for f in
                                                                                         found) else
        "nothing waits; the final report puts the coordinator's decisions to the human, each amend and dispute first, "
        "marked ★★")]))
    return 1 if missing or waiting else 0


# ---------------------------------------------------------------- setup

START, END = "<!-- cg:start", "<!-- cg:end -->"
BLOCK_RE = re.compile(r"^<!-- cg:start.*?^<!-- cg:end -->[ \t]*$", re.M | re.S)
BUILD_IGNORE = ["^\\.cg-docs$", "^AGENTS\\.md$", "^CLAUDE\\.md$"]


def pairs(items, what):
    """'key=value' strings to a dict; None when one is malformed."""
    found = {}
    for item in items or []:
        key, sep, value = item.partition("=")
        if not sep or not key.strip() or not value.strip():
            print(f"{what} must be written key=value: {item!r}")
            return None
        found[key.strip()] = value.strip()
    return found


def planned_setup(project: Path, args):
    """Return (changes, problems): changes are (path, new text) for files that differ."""
    names = [n.strip() for n in (args.packs or "").split(",") if n.strip()]
    if args.packs is not None and (not names or not all(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", n) for n in names)):
        return None, ["--packs must be pack names joined by commas, such as core,lang-r"]
    settings, tools, data = (pairs(args.setting, "--setting"), pairs(args.approved_tool, "--approved-tool"),
                             pairs(args.data, "--data"))
    if settings is None or tools is None or data is None:
        return None, []
    if any("." not in key for key in settings):
        return None, ["--setting must be written pack.key=value, such as lang-r.r-syntax=tidyverse"]
    problems, changes = [], []
    config_path = project / ".cg-docs" / "config.json"
    config = {}
    if config_path.is_file():
        try:
            config = json.loads(config_path.read_text(encoding="utf-8"))
            if not isinstance(config, dict):
                raise ValueError("not a JSON object")
        except (OSError, ValueError) as error:
            return [], [f".cg-docs/config.json is unreadable ({error}); fix it, then run setup again"]
    shape = rule_problems(config, project)
    if shape:
        return [], [f"{line}; fix it, then run setup again" for line in shape]
    if not names and not config.get("packs"):
        return None, ["the first setup needs --packs, such as --packs core,lang-r"]
    packs, _ = discover_packs()
    core = next((p["version"] for p in packs if p["name"] == "core"), None)
    config = dict(config)
    if names:
        config["packs"] = names
    if core:
        config["requires-core"] = core
    merged = {k: dict(v) for k, v in (config.get("settings") or {}).items() if isinstance(v, dict)}
    for key, value in sorted(settings.items()):
        pack, _, name = key.partition(".")
        merged.setdefault(pack, {})[name] = value
    if merged:
        config["settings"] = merged
    if args.classification_levels:
        config["classification-levels"] = [x.strip() for x in args.classification_levels.split(";") if x.strip()]
    for key, values in (("approved-tools", tools), ("data", data)):
        if values:
            config[key] = {**(config.get(key) or {}), **values}
    touched = (".cg-docs/config.json", ".cg-docs/verification.md", "AGENTS.md", "CLAUDE.md", ".Rbuildignore")
    held = re.findall(r"^120000 \S+ \d\t(.+)$", git(project, "ls-files", "-s", "--", *touched) or "", re.M)
    refused = [link_problem(project / n, project, data_rules(project, config)) for n in touched] + [
        f"{n} is a symbolic link in git but not in this checkout, as git makes it where links are off (on Windows, by "
        f"default), so setup would break the link in every clone: turn links on (git config core.symlinks true), check "
        f"it out again (git checkout -- {n}), then run setup again" for n in held if not (project / n).is_symlink()]
    if any(refused):  # a link setup would write through, or one this checkout made a text file: nothing is written
        return [], [p for p in refused if p]
    changes.append((config_path, json.dumps(config, indent=2, ensure_ascii=False) + "\n"))
    verification = project / ".cg-docs" / "verification.md"
    if not verification.is_file():
        changes.append((verification, (CG_DIR / "templates" / "verification.md").read_text(encoding="utf-8")))
    block = (CG_DIR / "templates" / "pointer-block.md").read_text(encoding="utf-8").strip()
    agents = project / "AGENTS.md"
    text = agents.read_text(encoding="utf-8") if agents.is_file() else ""
    found = BLOCK_RE.findall(text)
    if len(found) > 1:
        problems.append(f"AGENTS.md holds {len(found)} pointer blocks; keep one, then run setup again")
    elif found:
        changes.append((agents, BLOCK_RE.sub(lambda m: block, text, count=1)))
    else:
        changes.append((agents, (text.rstrip("\n") + "\n\n" if text.strip() else "") + block + "\n"))
    others = ("CLAUDE.md", ".github/copilot-instructions.md")  # one that is AGENTS.md through a link is skipped (#283)
    linked = [n for n in others if os.path.realpath(project / n) == os.path.realpath(agents)]  # no hard link
    problems += [f"{n} holds the pointer block; it belongs in AGENTS.md only (ADR 0001), so remove it there, then run "
                 "setup again" for n in others if n not in linked and (project / n).is_file() and START in (
                     project / n).read_text(encoding="utf-8")]
    claude = project / "CLAUDE.md"
    text = claude.read_text(encoding="utf-8") if claude.is_file() else ""
    if "CLAUDE.md" not in linked and "@AGENTS.md" not in [line.strip() for line in text.splitlines()]:
        changes.append((claude, (text.rstrip("\n") + "\n" if text.strip() else "") + "@AGENTS.md\n"))
    if (project / "DESCRIPTION").is_file():
        ignore = project / ".Rbuildignore"
        lines = ignore.read_text(encoding="utf-8").splitlines() if ignore.is_file() else []
        lines += [line for line in BUILD_IGNORE if line not in lines]
        changes.append((ignore, "\n".join(lines) + "\n"))
    changes = [(path, new) for path, new in changes
               if not path.is_file() or path.read_text(encoding="utf-8") != new]
    return changes, problems


def cmd_setup(args) -> int:
    """Write what the human confirmed in the setup playbook. Run again, it changes only what differs."""
    project = project_from(args.project)
    if project is None:
        return 2
    changes, problems = planned_setup(project, args)
    if changes is None:
        for line in problems:
            print(line)
        return 2
    if problems:
        return say(problems)
    for path, text in changes:
        verb = "change" if path.is_file() else "create"
        to = Path(os.path.realpath(path)).relative_to(os.path.realpath(project)).as_posix() if path.is_symlink() else ""
        rel = path.relative_to(project).as_posix() + (f", a link to {to}" if to else "")
        if not args.dry_run:
            write_atomic(path, text, project)
        print(f"would {verb} {rel}" if args.dry_run else f"{verb}d {rel}")
    if not changes:
        print("nothing to change: the project already holds what setup writes")
    return 0


# ---------------------------------------------------------------- doctor

def skill_roots(project: Path):
    """(label, folder) for every place a supported host reads skills from."""
    h = home()
    return [
        ("user ~/.agents/skills", h / ".agents" / "skills"),
        ("user ~/.claude/skills", h / ".claude" / "skills"),
        ("user ~/.kilo/skills", h / ".kilo" / "skills"),
        ("user ~/.copilot/skills", h / ".copilot" / "skills"),
        ("project .agents/skills", project / ".agents" / "skills"),
        ("project .claude/skills", project / ".claude" / "skills"),
        ("project .github/skills", project / ".github" / "skills"),
        ("project .kilo/skills", project / ".kilo" / "skills"),
    ]


def is_v1_name(name: str) -> bool:
    """Version 1 skill and command folders all start with 'cg-' or 'cr-'."""
    return name.startswith(("cg-", "cr-"))


def check_copies(project: Path, packs):
    """Lines about where each pack skill is found, and about v1 leftovers."""
    lines = []
    roots = [(label, folder) for label, folder in skill_roots(project) if folder.is_dir()]
    agents_root = home() / ".agents" / "skills"
    claude_root = home() / ".claude" / "skills"
    installed = record_at(home() / ".cg" / "installed.json").get("skills")
    owned = set()
    for pack in packs:
        for skill in pack["skills"]:
            places = [(label, folder / skill) for label, folder in roots if (folder / skill).exists()]
            real = {}
            for label, path in places:
                real.setdefault(str(path.resolve()), []).append(label)
            pair = {str((agents_root / skill).resolve()), str((claude_root / skill).resolve())}
            extra = [labels for target, labels in real.items() if target not in pair]
            both = (agents_root / skill).is_dir() and (claude_root / skill).is_dir()
            if both and not (claude_root / skill).is_symlink() and \
                    tree_digest(agents_root / skill) != tree_digest(claude_root / skill):
                lines.append(("FAIL", f"{skill}: the copy in ~/.claude/skills differs from "
                                      f"~/.agents/skills; one of them is stale"))
            for labels in extra:
                lines.append(("FAIL", f"{skill}: also found in {', '.join(labels)}; "
                                      f"a host may list it twice, remove that copy"))
            if not extra and places:
                lines.append(("ok", f"{skill}: {', '.join(label for label, _ in places)}"))
            entry = installed.get(skill) if isinstance(installed, dict) else None
            if is_v1_name(skill) and isinstance(entry, dict) and entry.get("pack") == pack["name"]:
                canonical, mirror = agents_root / skill, claude_root / skill
                if canonical.is_dir() and not canonical.is_symlink() and tree_digest(canonical) == entry.get("digest"):
                    owned.add(canonical)
                    if (mirror.is_symlink() and mirror.resolve() == canonical.resolve()) or (
                            entry.get("claude") == "copy" and both and not mirror.is_symlink()
                            and tree_digest(mirror) == entry["digest"]):
                        owned.add(mirror)
    for label, folder in roots:
        leftovers = sorted(p.name for p in folder.iterdir() if is_v1_name(p.name) and p not in owned)
        if leftovers:
            # A name alone does not prove version 1 made a folder, so this is a warning, and
            # install.py --remove-v1 removes only what version 1 provably owns (#218).
            lines.append(("warn", f"{label}: {len(leftovers)} folders named like version 1 skills "
                                  f"({', '.join(leftovers[:5])}{', ...' if len(leftovers) > 5 else ''}); "
                                  f"install.py --remove-v1 removes the ones version 1 provably left, "
                                  f"and any others are yours to keep or remove"))
    return lines


def base_interpreter():
    """This Python, or the one a virtual environment was made from (#218).

    A project's environment can be deleted, and every guide on the machine
    starts cg.py through the launcher, so the launcher never records one.
    """
    if sys.prefix == sys.base_prefix:
        return sys.executable
    # Judge a path as written, not resolved: an environment's python is a link to the
    # base one, and a resolved Homebrew path changes with every upgrade.
    venv = {Path(os.path.abspath(sys.prefix)), Path(sys.prefix).resolve()}
    version = f"{sys.version_info[0]}.{sys.version_info[1]}"
    base = Path(sys.base_prefix)
    candidates = [getattr(sys, "_base_executable", ""), base / "python.exe",
                  base / "bin" / f"python{version}", base / "bin" / f"python{sys.version_info[0]}"]
    for candidate in candidates:
        if not candidate:
            continue
        path = Path(os.path.abspath(candidate))
        if path.is_file() and not any(v == path or v in path.parents for v in venv):
            return str(path)
    return None


def write_launcher(core_version) -> tuple:
    """Record how this machine runs cg.py, for playbooks and pack scripts.

    Only an installed copy writes it: a launcher pointing at a hub checkout
    would make every guide run the hub's cg.py and playbooks (#219 review).
    """
    path = home() / ".cg" / "launcher.json"
    place = install_place()
    if place not in ("~/.agents/skills", "~/.claude/skills"):
        return "warn", (f"launcher not written: cg.py runs from {place}; "
                        f"run doctor from the installed cg skill")
    python = base_interpreter()
    if python is None:
        return "FAIL", ("launcher not written: this Python is in a virtual environment and the "
                        "Python it was made from was not found; run doctor with the machine's Python")
    record = {"python": python, "cg": str(Path(__file__).resolve()), "core": core_version}
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    try:
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            return "ok", f"launcher up to date: {path}"
        write_atomic(path, text)
        return "ok", f"launcher written: {path}"
    except OSError as error:
        return "FAIL", f"could not write the launcher {path}: {error}"


def install_place() -> str:
    h = home()
    for label, folder in (("~/.agents/skills", h / ".agents" / "skills"),
                          ("~/.claude/skills", h / ".claude" / "skills")):
        if CG_DIR.parent == folder.resolve():
            return label
    if CG_DIR.parent.name == "core" and CG_DIR.parent.parent.name == "packs":
        return "the hub checkout (not installed)"
    return "a folder no supported host reads"


def cmd_doctor(args) -> int:
    project = project_from(args.project)
    if project is None:
        return 2
    lines = []
    py = sys.version_info[:3]
    lines.append(("ok" if py >= MIN_PYTHON else "FAIL",
                  f"python {'.'.join(map(str, py))} at {sys.executable}"
                  + ("" if py >= MIN_PYTHON else f"; needs {'.'.join(map(str, MIN_PYTHON))} or later")))
    for tool, needed in (("git", True), ("gh", False)):
        found = shutil.which(tool)
        if found:
            done = subprocess.run([found, "--version"], capture_output=True, text=True)
            first = (done.stdout.splitlines() or ["version unknown"])[0]
            lines.append(("ok", f"{tool}: {first}"))
        else:
            lines.append(("FAIL" if needed else "warn",
                          f"{tool} not found" + ("" if needed else "; only the issues pack needs it")))
    lines.append(("ok", f"core runs from {install_place()}: {CG_DIR}"))
    packs, problems = discover_packs()
    lines += [("FAIL", p) for p in problems]
    lines += check_copies(project, packs)
    core = next((p for p in packs if p["name"] == "core"), None)
    lines.append(write_launcher(core["version"] if core else None))
    for level, text in lines:
        print(f"{level:<5}{text}")
    return 1 if any(level == "FAIL" for level, _ in lines) else 0


# ---------------------------------------------------------------- main

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="cg.py", description="Compound GPID core tooling.")
    sub = parser.add_subparsers(dest="command", required=True)
    doctor = sub.add_parser("doctor", help="check this machine and write the launcher file")
    doctor.add_argument("--project", default=".")
    status = sub.add_parser("status", help="print the state of the work in a project")
    status.add_argument("--project", default=".")
    status.add_argument("--json", action="store_true")
    status.add_argument("--guide", action="store_true", help="also name the playbook the guide opens next")
    status.add_argument("--playbook", help="with --guide: the playbook the human asked for by name")
    new = sub.add_parser("new", help="create an artifact under .cg-docs/")
    new.add_argument("type", choices=sorted(ARTIFACT_FOLDERS))
    new.add_argument("title", nargs="+")
    new.add_argument("--project", default=".")
    new.add_argument("--date")
    new.add_argument("--intent", help="for a plan: the decided intent it is built on")
    new.add_argument("--other-work", action="store_true",
                     help="for a plan: the human said it stands beside the unfinished plan")
    new.add_argument("--plan", help="for a work report: the approved plan the work is held to")
    decide = sub.add_parser("decide", help="write the record of a decision of the human that is hard to reverse, "
                                           "surprising and a real trade-off, or of an idea they turned down")
    decide.add_argument("title", nargs="+")
    for flag, text in (("--decision", "the choice, the alternatives and the reason"), ("--hard-to-reverse", "why"),
                       ("--surprising", "why"), ("--trade-off", "why"), ("--supersedes", "the record it replaces"),
                       ("--out-of-scope", "alone: why the human turned the idea down"), ("--date", "YYYY-MM-DD")):
        decide.add_argument(flag, help=text)
    decide.add_argument("--project", default=".")
    packs = sub.add_parser("packs", help="list the installed packs")
    packs.add_argument("--json", action="store_true")
    setup = sub.add_parser("setup", help="write what the human confirmed in the setup playbook")
    setup.add_argument("--packs")
    setup.add_argument("--setting", action="append")
    setup.add_argument("--classification-levels")
    setup.add_argument("--approved-tool", action="append")
    setup.add_argument("--data", action="append", help="path=level: the classification the human gave a data file")
    setup.add_argument("--project", default=".")
    setup.add_argument("--dry-run", action="store_true")
    validate = sub.add_parser("validate", help="check the artifacts under .cg-docs/ against the schema")
    validate.add_argument("paths", nargs="*", help="artifacts to check; all of them when none is given")
    validate.add_argument("--strict", action="store_true", help="for a project's CI: a warning fails too")
    validate.add_argument("--json", action="store_true")
    validate.add_argument("--project", default=".")
    approve = sub.add_parser("approve", help="record the human's yes to a plan, an intent or a lesson, or their "
                                             "decision on data")
    approve.add_argument("artifact", nargs="?", help="the plan, the intent or the solution the human said yes to, or "
                                                     "the work report whose stop or final report they answered")
    approve.add_argument("--reads", action="append", help="a data file or folder the human lets --agent read "
                                                          "though it is not cleared")
    approve.add_argument("--agent", help="with --reads: this coding agent, as tier takes it")
    approve.add_argument("--stop", action="store_true", help="record the reply to the newest tier record of a work report")
    approve.add_argument("--reply", required=True, help="the human's reply, word for word")
    approve.add_argument("--project", default=".")
    close = sub.add_parser("close", help="close the plan of completed work whose decisions the human confirmed")
    close.add_argument("report", help="the work report")
    close.add_argument("--project", default=".")
    tier = sub.add_parser("tier", help="compute the risk level of a piece of work from declared facts")
    tier.add_argument("--fact", action="append", help=f"name=yes or name=no, once for each of: {', '.join(FACTS)}")
    tier.add_argument("--touches", action="append", help="a file the change will create, change or delete")
    tier.add_argument("--reads", action="append", help="a data file the work reads, or none")
    tier.add_argument("--agent", help="this coding agent, as setup recorded it under approved-tools")
    tier.add_argument("--slice", help="on a plan: the slice that starts; its files are the plan's to say")
    tier.add_argument("--report", help="the work report: code writes what it prints as a record of it")
    tier.add_argument("--json", action="store_true")
    tier.add_argument("--project", default=".")
    evidence = sub.add_parser("evidence", help="run a check and record that it ran, or list the records")
    evidence.add_argument("check", nargs="?", help="the ID of a check the approved plan declares")
    evidence.add_argument("--run", help="any other command: it is recorded as ad hoc")
    evidence.add_argument("--rerun", action="store_true", help="for a verifier: run every check of the plan, or the "
                                                               "one named, record the run as its own, and show no output")
    evidence.add_argument("--verdict", choices=("not-verified", "inconclusive"),
                          help="what the exit code cannot see: the check exits with 0 and its outcome means failure")
    evidence.add_argument("--report", required=True, help="the work report the check belongs to")
    evidence.add_argument("--project", default=".")
    guard = sub.add_parser("guard", help="fail when a change removes or skips tests, silences a checker, or leaves "
                                         "what was declared")
    guard.add_argument("--report", help="the work report: also hold the change to its slice and its evidence")
    guard.add_argument("--base", default="HEAD", help="the commit the change is compared with")
    guard.add_argument("--project", default=".")
    repro = sub.add_parser("repro", help="run the Run command of the verification profile twice, compare the digests "
                                         "of the outputs, and search the change for what code can find of P3")
    repro.add_argument("--report", required=True, help="the work report the runs belong to")
    repro.add_argument("--project", default=".")
    for name, text in (("scope", "measure the change against the plan, and search it for what code can find of P6"),
                       ("claims", "hold what the plan and the work report name to the project and its records, for "
                                  "what code can find of P1 and P7")):
        command = sub.add_parser(name, help=text)
        command.add_argument("--report", required=True, help="the work report the change belongs to")
        command.add_argument("--project", default=".")
    push = sub.add_parser("check-push", help="name what the commits of a push add that may not leave: a data file, an "
                                             "email address, a token, a made-up path added or a data rule dropped",
                          description="Search added lines, file names and commit messages for addresses and tokens.")
    push.add_argument("--against", help="the remote branch, such as origin/v2; by default the branch's upstream")
    push.add_argument("--project", default=".")
    lessons = sub.add_parser("lessons", help="the rule table: each lesson beside what enforces it, with the near "
                                             "duplicates and the stale lessons")
    lessons.add_argument("--like", help="the title and the tags of a lesson still to write: the records near it")
    lessons.add_argument("--project", default=".")
    verifiers = sub.add_parser("verifiers", help="print the verifiers that check an artifact at a stage, each with "
                                                 "its kickoff")
    conformance = sub.add_parser("conformance", help="record the verdict of a verifier, or list the verdicts on an "
                                                     "artifact")
    for command in (verifiers, conformance):
        command.add_argument("artifact", help="the plan, the work report or the solution that is checked")
        command.add_argument("--stage", choices=sorted(STAGES), required=command is verifiers)
        command.add_argument("--json", action="store_true")
        command.add_argument("--project", default=".")
    conformance.add_argument("--verifier", help="the verifier whose verdict is recorded, as verifiers names it")
    conformance.add_argument("--verdict", choices=VERDICTS, type=lambda text: text.upper().replace(" ", "-"))
    conformance.add_argument("--review", choices=sorted(REVIEWS), help="who gave the verdict: another agent in a "
                                                                       "fresh context, or the agent that did the work")
    conformance.add_argument("--finding", action="append", help="once for each finding: its pointer, a colon, and "
                                                                "what is wrong in one sentence")
    conformance.add_argument("--note", help="what the verifier could not check, or why the principle does not apply")
    conformance.add_argument("--dropped", action="append", help="once for each finding the verifier dropped: what it "
                                                                "suspected, and why no run showed it")
    conformance.add_argument("--table", action="store_true", help="the record as a table, for the final report (#233)")
    route = sub.add_parser("route", help="list the findings of the review of a work report, the contract's apart from the "
                                         "standards', each by priority, or record the coordinator's or the human's "
                                         "decision on them")
    route.add_argument("report", help="the work report under review")
    said = route.add_mutually_exclusive_group()
    said.add_argument("--decide", help="the coordinator's decisions: F1 fix; "
                      "F2 amend: <the change to the plan, naming its slice or check (S<n> or C<n>)>; "
                      "F3 dispute: <why it is wrong, with a pointer>; F4 accept: <reason>; F5 drop: <reason>")
    said.add_argument("--reply", help="the human's reply, word for word: findings by ID, or all, each with fix, accept "
                                      "and the reason, or drop")
    route.add_argument("--stage", choices=("review", "sign-off"), default="review", help="sign-off for the flags of "
                       "ownership and record (#233)")
    route.add_argument("--json", action="store_true")
    route.add_argument("--project", default=".")
    args = parser.parse_args(argv)
    commands = {"doctor": cmd_doctor, "status": cmd_status, "new": cmd_new, "decide": cmd_decide, "packs": cmd_packs,
                "setup": cmd_setup,
                "validate": cmd_validate, "approve": cmd_approve, "close": cmd_close, "tier": cmd_tier, "evidence": cmd_evidence,
                "guard": cmd_guard, "repro": cmd_repro, "scope": cmd_scope, "claims": cmd_claims,
                "verifiers": cmd_verifiers, "conformance": cmd_conformance, "route": cmd_route,
                "check-push": cmd_check_push, "lessons": cmd_lessons}
    try:
        return commands[args.command](args)
    except PermissionError as error:  # a link that link_problem refuses past setup's own check (D363), or the system's
        return say([f"{error}; this command stopped there, and keeps what it wrote before"])


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # #273: on Windows a pipe takes the code page, which has no ★
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors=stream.errors)
    sys.exit(main())
