# Review of the v1 Stata testing skill and Stata instructions before the `lang-stata` port (task 3.1, #239)

Reviewed: `.agents/skills/cg-skill-stata-testing/` (SKILL.md and its 7 reference files) and `.agents/instructions/stata.instructions.md`, at commit `29b7a8720507c6a1a83686a6012004b79671ffd0` of branch `v1`, read in full. Date: 2026-12-04. Reviewer: an Opus 5.5 worker agent, for the maintainer's fifth answer on the Stata review (item 72 of `docs/v2/HANDOFF.md`). This is the short review that R117 of the 2.0 release plan asks for; it uses the method and the table form of `docs/v2/reviews/stata-review.md`, so that `tools/admin/review_items.py` reads it.

## Summary and recommendation

1. The testing skill is short (8 files, 1,490 lines) and its shape is sound: one routing page, one file per kind of check, wrong and right examples side by side. The instructions file (102 lines) is a condensed rule list that `stata-shared` absorbs, as `r-shared` absorbed `r.instructions.md`.
2. But its central examples do not run, and its poverty checks pass on no result. The `poverty` command it calls stores no `r()` results, so two of its three FGT checks compare two missing values and pass (T1). Every test harness writes `if _rc { ... ; ... }` on one line, which Stata refuses (T2). Its soft-assertion helper counts every pass as one (T3).
3. It never says that Stata in batch mode exits 0 on an error (T13), the fact the Stata review's C1 and S12's `run_do.py` are built on.
4. **Recommendation: port with edits**, as the `stata-testing` skill, with every item below fixed, the method values replaced by blanks (R50), and the instructions folded into `stata-shared` without their two false claims and the MCP line.

## How to read this report

- **Priority.** P0: gives wrong results, here a check that passes on no result. P1: should be fixed before 2.0. P2: later. P3: small.
- **Evidence labels**, as in the Stata review. *measured (ran)*: run in StataNow 19.5 on this Mac in batch mode, on made-up data built with `_n`; never on project data. *measured (source)*: read in the installed package's own code or help file. *measured (tool)*: output of a hub check or of the core's own patterns. *inferred*: reasoned from documentation or algebra, not run.
- **Words.** A harness is the do-file that runs a set of checks and counts passes and failures. A soft assertion warns and goes on instead of stopping the run.

---

## 1. Correctness: checks that fail, or pass on no result

| # | Pri | Where | What is wrong | Fix | Evidence |
|---|---|---|---|---|---|
| T1 | P0 | `references/result-verification.md:124-140`; `references/test-scaffolding.md:13-14, 31-45, 131-145`; `references/workflow-examples.md:43-46, 66-67` | The checks call `poverty` (SSC, version 2.0.0 of 1999) and read `r(head_count)`, `r(poverty_gap)` and `r(poverty_severity)`. `poverty` stores its results in the globals `$S_1` to `$S_27` and sets no `r()`; the comment's other name, `povdeco`, returns `r(fgt0)` to `r(fgt2)`. So `assert r(poverty_gap) <= r(head_count)`, `assert r(poverty_severity) <= r(poverty_gap)` and the monotonicity check compare two missing values and pass whatever the data. | Compute FGT with a command whose returns are documented (`povdeco`'s `r(fgt0)` to `r(fgt2)`, or `svy: mean` of the poverty indicator and gaps), and assert that each result is not missing before comparing it. | measured (ran): `r(head_count)` and `r(poverty_gap)` missing, `$S_6` set; the two comparisons exit 0. measured (source): `poverty.ado` lines 238-265, `povdeco.ado` lines 169-171 |
| T2 | P1 | `references/test-scaffolding.md:133-146`; `references/workflow-examples.md:52-80, 130-153, 204-220, 281-314` | Each harness writes `if _rc { local ++tests_failed ; display as error "..." }` and `else { ... }` on one line. Stata stops with r(198), "program error: code follows on the same line as open brace", and `;` separates no commands without `#delimit ;`. Every example harness stops at its first check. | Open and close each brace on its own line, one command a line. | measured (ran): r(198) |
| T3 | P1 | `references/test-scaffolding.md:113-126` | The helper `assert_soft` adds 1 to the caller's counter with `c_local`, but it reads the counter's value inside the program, where the caller's local is not visible, so each call sets it to 1: three passing calls leave `tests_passed` at 1. | Drop the helper; count in the caller, or return the outcome in `r()` and add it there. | measured (ran): three calls, `tests_passed` = 1 |
| T4 | P1 | `references/data-validation.md:92-94` | `xtdescribe` stores `r(min)` and `r(max)`, not `r(T_min)` and `r(T_max)`. `assert r(T_min) == r(T_max)` compares two missing values and passes on an unbalanced panel. | `assert r(min) == r(max)`, or `xtset` and `assert r(balanced) == "strongly balanced"`, which the file also shows. | measured (ran): `r(T_min)` and `r(T_max)` missing |
| T5 | P2 | `references/workflow-examples.md:196-198, 212-215` | `local deff = e(deff)[1,1]` after `svy: mean`. `svy: mean` stores no `e(deff)`; the line stops with r(198). `estat effects` computes the design effect and stores it in `r(deff)`. | `estat effects`, then `el(r(deff), 1, 1)`. | measured (ran): r(198); after `estat effects`, `r(deff)` holds the value |
| T6 | P2 | `references/data-validation.md:115-116` | "Guard against singleton PSUs: `bysort strata: assert _N >= 2`." It counts rows, not PSUs: a stratum with one PSU and five rows passes. | Count PSUs per stratum (`egen tag()` on stratum and PSU, then count), or read `svydescribe`. | measured (ran): the assert exits 0; `svydescribe` marks the stratum with 1 unit |
| T7 | P2 | `references/data-validation.md:158-163` | "Check for encoded variables" with `capture confirm byte variable`. `encode` makes a `long`, so the check fails on every encoded variable. | Check for a value label (`local lbl : value label var`, then assert it is not empty). | measured (ran): type `long`, r(7) |
| T8 | P2 | `references/test-scaffolding.md:19, 74` | "Nesting `preserve`/`restore` is allowed up to 2 levels deep." A second `preserve` stops with r(621), "already preserved". | Say that `preserve` does not nest; use `tempfile` or frames. | measured (ran): r(621) |
| T9 | P2 | `references/assertions-and-error-handling.md:31, 116-122` | Teaches `capture noisily assert` "for diagnosis", which goes on after a failing check and uses no `_rc`. The maintainer's third answer allows `capture assert` and `capture confirm` only where the code then uses `_rc`, and the core's `guard` pattern names each such line. | Keep only `capture` followed by a test of `_rc`; for diagnosis, `assert` without `capture`, which stops and shows the error. | measured (tool): the core's `guard` pattern matches 37 lines of the skill and the instructions; lines 31 and 121 of this file use no `_rc` |
| T10 | P2 | `references/data-validation.md:66-67, 72` | "Zero welfare produces FGT1 = 1 (maximum gap); negative welfare produces FGT1 > 1", and `assert welfare > 0` as the guard. A unit with zero welfare has a gap of 1; FGT1 is the mean of the gaps, so it is 1 only when every unit has zero welfare. Whether zero welfare is valid is the user's choice, which the assert makes for them. | Say what zero and negative welfare do to each measure, and leave the rule to the user. | inferred (algebra) |
| T11 | P3 | `references/assertions-and-error-handling.md:62`; `references/data-validation.md:37` | "`error 459` // 459 = variable has missing values." r(459) is "something that should be true of your data is not". | Correct the comment. | measured (ran) |
| T12 | P3 | `references/reproducibility-reprun.md:140` | "`preserve`/`restore` with sort: sort order not restored; re-sort after `restore`." `restore` brings back the sort order. | Drop the row. | measured (ran): `sortedby` after `restore` is the order set before `preserve` |
| T13 | P1 | `SKILL.md:4`; `references/assertions-and-error-handling.md:53-66` | "Exit codes" are listed as a way to signal failure ("halt with a meaningful code"), but nothing says that Stata in batch mode exits 0 on an error: a check whose command only runs the do-file passes on a failed `assert` or `error 459`. | The log check of the Stata review's C1 (`run_do.py` of `stata-shared`), named in the testing skill. | measured (ran): a do-file that ends on `error 459` exits 0 in batch mode |
| T14 | P3 | `references/reproducibility-reprun.md:55-60` | "`repscan` ... catches `sort` without unique key, `bysort` without a secondary sort variable." By default `repscan` flags only `runiform()` with no seed and `merge m:m`; `sort` and `bysort` need its `complete` option. | `repscan, complete` for sorts. | measured (source): `repscan` 4.0 help lines 35-62 |
| T15 | P3 | `references/result-verification.md:48` | "Use `abs()` tolerance when the value may be near zero (to avoid division by near-zero in `reldif`)." `reldif(a, b)` divides by `|b| + 1`, as line 38 says, so it never divides by a number near zero. | Correct the reason: near zero, `reldif` acts as an absolute difference. | inferred (the formula) |

## 2. Fit with v2: method values, the core's checks, the instructions

| # | Pri | Where | What is wrong | Fix | Evidence |
|---|---|---|---|---|---|
| T16 | P1 | `references/test-scaffolding.md:12-13, 30, 131, 143-145`; `references/result-verification.md:139`; `references/workflow-examples.md:41, 66, 70, 113-133`; `references/anti-patterns.md:36-194`; `references/assertions-and-error-handling.md:79-110`; `references/data-validation.md:51` | Poverty lines and PPP years written into the examples (`line(1.90)`, `foreach z in 1.90 3.20 5.50 6.85`, `local poverty_line = 2.15 // 2017 USD/day`, `ppp_2017`). They are the user's choice of method. One find, at `result-verification.md:29`, is a bound on the coefficient held in the local `b_income`, which the script finds through that name. | A blank in angle brackets for each line and vintage, with its unit (R50); a made-up line of 10 or more inside the welfare values where a check needs a number; the coefficient bound in a local whose name holds no `income`. | measured (tool): `tools/check_method_values.py` finds 31 lines in the skill, none in the instructions |
| T17 | P1 | `stata.instructions.md:83-84` | Repeats the Stata review's C7: `=` instead of `==` in `if` is "silently wrong, not an error", and string versus numeric "silently produces no matches". Both stop with an error. | Replace with the real silent traps: `float` storage and missing values larger than any number. | measured (ran): r(198) and r(109) |
| T18 | P2 | `stata.instructions.md:64, 89` | "Every do-file starts with `version 17` ..., `set more off`, and `clear all`." The pack's setting gives `version 19` (R42); `set more off` is already the default; `clear all` in a sub do-file deletes the master's globals (the Stata review's C13). | The first lines that `stata-shared` gives, with `clear all` in the master do-file only. | measured (ran): `c(more)` = off, `c(stata_version)` = 19.5 |
| T19 | P2 | `stata.instructions.md:11-12` | "Make sure you have the MCP Stata connection set up ... use it to test everything you do." v2 has no such connection; a check runs a do-file and reads its log. | Drop the line (the Stata review's F2). | inferred |
| T20 | P3 | `stata.instructions.md:65` | `cap which repkit`, then "suggest to install it from SSC", a second install policy beside `repado` (the Stata review's E3). | `which repkit` without `capture`, which stops when it is missing; versions pinned with `repado`. | inferred |

## Assumptions

- A1. "Current" means StataNow 19.5 and the community packages installed on this Mac (`poverty` 2.0.0, `povdeco` 2.0.2, `repkit` 4.0). A newer `poverty` could set `r()`; none is on SSC under that name as far as this review read.
- A2. The maintainer's third answer (`capture` only with `_rc`) is read as a rule for every code example, so T9 counts a `capture noisily assert` with no `_rc` as an item.

## What I did not check

- Windows, Stata 17 or 18.
- Whether `reprun` exits with an error code when it finds a mismatch (the skill itself says to check).
- The literature behind the thresholds in the examples (5% relative difference, design effect from 0.5 to 30): they are the user's choices and are left to the methodology pass.

## Appendix: how to rerun the measured tests

Each test is a do-file run in batch mode, `stata-mp -b do test.do`, with the log read for `r(<code>);`. The data are made up with `set obs` and `_n`.

| Test | Code (essential lines) | Result |
|---|---|---|
| `poverty` returns (T1) | `set obs 10` / `generate double welfare = 10 * _n` / `generate double weight = 1 + mod(_n, 3)` / `poverty welfare [aw=weight], line(45) h` / `display r(head_count)`; `capture assert r(poverty_gap) <= r(head_count)` | `.`; exit 0 |
| One-line braces (T2) | `capture assert welfare > 0` / `if _rc { local ++tests_failed ; display as error "FAIL" }` | r(198) |
| `assert_soft` (T3) | the program of lines 113-126, called three times with a true condition | `tests_passed` = 1 |
| `xtdescribe` (T4) | 3 units, 2 years; `xtset id year` / `xtdescribe` / `display r(T_min) r(T_max)` | `.` `.` |
| Design effect (T5) | `svyset psu [pw=weight]` / `svy: mean welfare` / `local deff = e(deff)[1,1]`; then `estat effects` / `display el(r(deff),1,1)` | r(198); a value |
| Singleton PSU (T6) | stratum 1 with one PSU and 5 rows; `bysort strata: assert _N >= 2` / `svydescribe` | exit 0; `1*` units |
| `encode` (T7) | `encode s, generate(s_enc)` / `capture confirm byte variable s_enc` | r(7); type `long` |
| Nested `preserve` (T8) | `preserve` / `capture noisily preserve` | r(621) |
| `error 459` (T11, T13) | `capture noisily error 459`; a do-file that ends on `error 459`, its exit code | the message; exit 0 |
| `restore` order (T12) | `sort welfare` / `preserve` / `gsort -welfare` / `restore` / `local sb : sortedby` | `welfare` |
| Silent claims (T17) | `generate f = 1 if (welfare = 0)`; `generate s = "840"` / `keep if s == 840` | r(198); r(109) |
| Defaults (T18) | `display c(more) c(stata_version)` | `off` 19.5 |
