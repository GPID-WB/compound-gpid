# Review of the v1 Stata skill before the `lang-stata` port (task 3.1, #239)

Reviewed: `source/.agents/skills/cg-skill-stata-best-practices/` (SKILL.md and all 59 files under it, read in full). Date: 2026-11-30. Reviewer: an Opus 5.5 worker agent. I changed no file except this report.

## Summary and recommendation

1. The skill is very large: 60 files, 29,885 lines, about 195,000 tokens (a token is the unit a model reads, roughly 4 characters). That is four times the whole R pack. Yet it says nothing about poverty or inequality measurement, PPP, or household-to-person weights.
2. Its shape is sound (a short routing page plus one file per topic) and its reproducibility part (`repkit`) is good. But I measured more than 40 claims or examples that are wrong or fail in StataNow 19.5, and several give wrong numbers with no error.
3. The worst ones: it says a batch run's exit code shows errors (it does not, so a check can never fail); it calls `rowtotal(), missing` "propagate missing" (it adds missing parts as zero); it never warns that Stata stores numbers as `float` by default (IDs collide, times shift); its own examples count missing values as "high income"; it mislabels `rdrobust` results; and it gets the `csdid` control group wrong.
4. As it stands it fails the v2 pack validator (43 glossary errors) and its examples would trip the core's checks many times (home-folder paths, dates in output names, `capture assert`, package installs at run time).
5. **Recommendation: port with edits, not as-is, and not a full rewrite.** For 2.0: write a short lead skill with corrected base rules, fix every P0 and P1 item below, merge the duplicate files, and drop or defer the niche method files. After 2.0: add a welfare and survey reference like the R pack's. Rough size for 2.0: 1.5 to 2 days of agent work plus about 2 hours of your review.

## How to read this report

- **Priority.** P0: gives wrong results (here: silently, if an agent follows the text). P1: should be fixed before 2.0. P2: later. P3: small (a nit).
- **Evidence labels.** *measured (ran)*: I ran it in StataNow 19.5 (revision 03 Jun 2026) on this Mac, on Stata's example data or made-up data; never on project data. *measured (source)*: I read it in the package's own help file or code (SSC copies fetched today, or the copy installed here). *measured (tool)*: output of the hub's checks. *inferred*: reasoned from documentation or the literature, not run. *guess*: not checked.
- **Words.** SSC is the main archive of community Stata packages. An exit code is the number a program returns when it ends; 0 means "worked". A lead skill is the one skill of a pack that agents read first. The appendix shows how to rerun every *measured (ran)* item.

---

## 1. Relevance: is it current for Stata 18/19 and today's packages?

The installed Stata here is StataNow 19.5 (`c(stata_version)` = 19.5). Package versions on SSC today: `reghdfe` 6.13.1 (Jan 2026), `ftools` 2.50.0, `estout` 3.34 and `esttab` 2.1.4 (Oct and Apr 2026), `boottest` 4.5.5, `rdrobust` 11.1.0 (May 2026), `csdid` 2.0.3 (30 Oct 2026), `synth` 0.0.8 (Apr 2026), `did_imputation` 3.1 (2023), `repkit` 4.0 (matches the skill). The skill records no package version, so its package pages were written for older releases.

| # | Pri | Where | What is wrong | Fix | Evidence |
|---|---|---|---|---|---|
| R1 | P0 | `references/difference-in-differences.md:319-321, 571-572`; `packages/did.md:92-93, 130-143, 557-559`; `packages/event-study.md:704, 743-744` | Says `long2` means "never-treated units as controls". In `csdid` 2.0.3, `long2` is a deprecated alias for `base_period(universal)` (how pre-treatment periods are compared). Never-treated controls are `nevertreated`; the default is not-yet-treated. | Rewrite the `csdid` part for 2.0.x: `notyet` (default), `nevertreated`, `base_period()`. | measured (source): csdid 2.0.3 help lines 400-413 (`notyet`, `nevertreated`), 788-793 (`long`, `long2`) |
| R2 | P0 | `references/difference-in-differences.md:131, 235`; `packages/did.md:64, 83`; `packages/event-study.md:697` | Codes never-treated units as missing in `gvar()`. `csdid` 2.0.3 requires `gvar() == 0` for never-treated, and drops rows with missing values. The comparison group then changes with no error. | Code never-treated as 0 and assert it. | measured (source): csdid help lines 296-299, 668-669 |
| R3 | P1 | `references/difference-in-differences.md:342-352, 377-382, 710-711`; `packages/did.md:147-235, 509-510`; `packages/event-study.md:518-520, 646-686, 1028-1030` | Old `did_multiplegt` syntax. The current SSC command is a wrapper that needs a mode, `did_multiplegt (dyn) Y G T D`, and prints "Invalid syntax" otherwise. The authors say the old mode is "not recommended". The wrapper also reinstalls itself from SSC in about 1 run in 100 unless `no_updates` is given, and the draw it uses for that changes Stata's random-number state. | Use `did_multiplegt_dyn` or `(dyn)` mode with `no_updates`; pin the version with `repado`. | measured (source): did_multiplegt.ado and help |
| R4 | P1 | `packages/did.md:16, 296-327, 415, 516-518` | Says `didregress` is Stata 18 and has `aipw`, `ipw`, `ra`. `didregress` dates from Stata 17 and has no such options; `estat aggregation` does not work after it. The doubly robust staggered command is `hdidregress` or `xthdidregress` (Stata 18). Line 517 wraps the failing call in `capture`, so the failure is hidden. | Rewrite with `hdidregress aipw` / `xthdidregress`; remove the `capture`. | measured (ran): `didregress ..., aipw` r(198); `estat aggregation` r(321); `hdidregress aipw` runs |
| R5 | P1 | `references/descriptive-statistics.md:96-111, 241` | Teaches the old `table ..., contents()` syntax. It fails since Stata 17. `tables-reporting.md` teaches the new syntax, so the two files disagree. | Keep only the Stata 17+ `table`/`collect` syntax. | measured (ran): r(198) "not allowed since Stata 17" |
| R6 | P2 | 27 code lines in 7 files (e.g. `coding-principles.md:333`, `workflow-best-practices.md:142, 1064`, `programming-basics.md:13`, `packages/repkit.md:110, 516`) | Recommends `version 17`. The installed release is 19.5. | One rule in the lead skill: `version` = the team's release (see question Q4). | measured (tool + ran) |
| R7 | P2 | `references/data-import-export.md:5-12, 279-281` | Recommends SSC add-ons `usespss`, `import_sas`, `use13`. `import sas`, `import spss` and `import parquet` are built in. | Use the built-in commands. | measured (ran): all three exist (r(601) file not found, not r(199)) |
| R8 | P2 | `references/linear-regression.md:191`; `packages/ivreg2.md:73, 116, 245-247, 313`; `references/gmm-estimation.md:174` | "First-stage F > 10 means strong instruments." Current practice uses the effective F of Montiel Olea and Pflueger (robust and clustered errors) and the tF adjustment of Lee et al. (2022). | Update the rule; mention `weakivtest`. | inferred (literature) |
| R9 | P2 | `references/difference-in-differences.md:391-395`; `:542-546`; `packages/event-study.md:615`; `references/machine-learning.md:204-219` | `didq` on SSC is a "Parallel-q" DiD tool with no quantile option, not quantile DiD. `ols_spatial_HAC` is not on SSC. SSC `tree` is a decision-analysis tool, not CART. | Remove or replace (e.g. `acreg`, `crtrees`). | measured (source): SSC files fetched; `ols_spatial_HAC` 404 |
| R10 | P2 | `packages/did.md:253, 288, 291` | `did_imputation` has no `agg()` option (version 3.1 help). | Use `wtr()`/`sum` as its help shows. | measured (source) |
| R11 | P2 | `packages/reghdfe.md:105-106, 182-184` | `vce(bootstrap)` and `vce(jackknife)` are not supported by `reghdfe` 6 (its help lists a bootstrap option under "Missing Features"); `predict ..., xbd` needs the `resid` option. | Correct both. | measured (source): reghdfe 6.13.1 help |
| R12 | P2 | `packages/rdrobust.md:62, 116-117, 463, 488` | `cluster()` is not an option of `rdrobust` 11.1. Clustering is `vce(cluster var)` (or `cr1`..`cr3`). | Correct. | measured (source): rdrobust.ado syntax line |
| R13 | P3 | `workflow-best-practices.md:1242`, many templates | `set more off` is presented as needed. It is already off by default. | Drop or mark optional. | measured (ran): `c(more)` = off; profile does not set it |
| R14 | P3 | `references/graphics.md:189`; `packages/graph-schemes.md:34, 143, 632` | Calls `s2color` the default scheme. The default is `stcolor` (Stata 18+). | Correct. | measured (ran) |

## 2. Correctness: advice that leads to wrong or fragile code

P0 items first. Several of them matter directly for poverty work.

| # | Pri | Where | What is wrong | Fix | Evidence |
|---|---|---|---|---|---|
| C1 | P0 | `references/workflow-best-practices.md:1212, 1233` | "Exit code is 0 on success, non-zero on error." In batch mode Stata returns 0 even when the do-file stops with an error; even `exit _rc, STATA clear` returns 0. A check built on the exit code can never fail. Lines 1221-1226 also read the log from `/tmp`, but the log is written to the working folder. | Check the log instead: `stata-mp -b do run.do && ! grep -qE "^r\([0-9]+\);" run.log`. Put this in the lead skill and the testing skill. | measured (ran): failing run exit 0; the recipe gives 1 on failure and 0 on success (macOS only) |
| C2 | P0 | `references/data-management.md:43` | Says `egen t = rowtotal(a b), missing` "propagates missing". It does not: a row with `a = 1, b = .` gives 1; only rows with all parts missing give missing. Summing consumption or income components this way counts missing parts as zero, so welfare is understated and poverty overstated. | State what it does. For welfare aggregates, count missing parts and stop or flag. | measured (ran) |
| C3 | P0 | No file warns; `references/data-import-export.md:215`; `references/difference-in-differences.md:586`; `packages/did.md:378`; `packages/event-study.md:547` | `generate` stores `float` (about 7 digits) by default. IDs above 16,777,216 collide; times lose seconds. The skill builds `unit_id*10000 + cohort` and `clock()` values as float. | Lead rule: `generate double` (or `long`) for IDs, money, and times, or `set type double` at the top; `isid` after building any key. | measured (ran): 123456789 stored as 123456792; IDs 100000001 and 100000002 equal in 74 of 74 rows; 10:30:45 stored as 10:30:39 |
| C4 | P0 | `references/data-management.md:10-11, 19-21, 379`; `references/basics-getting-started.md:113` | Missing counts as larger than any number, and these examples ignore it: `gen high_income = (income > 50000)` gives 1 when income is missing. `workflow-best-practices.md:957-964` calls the same line wrong, so the files contradict each other. | Add `if !missing(x)`; put the rule in the lead skill. | measured (ran): `count if x > 3` includes the missing row |
| C5 | P0 | `references/programming-basics.md:369-385` | Example program `clean_data` drops observations beyond 3 SD on every numeric variable, including IDs and weights, one variable after another, and drops every row with a missing value (missing is "larger than" the cut-off). | Delete it, or rewrite with named variables, `!missing()`, and a count of dropped rows. | measured (ran): dropped 7 of 74 cars, 5 of them only because `rep78` was missing |
| C6 | P0 | `references/regression-discontinuity.md:65-66, 175-177, 218-220, 346-348, 357-358, 368, 374, 399-400, 407-408` | Labels `e(tau_cl)` "bias-corrected". It is the conventional estimate; bias-corrected is `e(tau_bc)`, robust inference is `e(se_tau_rb)`, `e(pv_rb)`, `e(ci_l_rb)`. Every balance, placebo and bandwidth test in the file therefore reports conventional p-values, which the file's own rule 3 (line 469) says not to report. `packages/rdrobust.md` uses the right names, so the two RD files disagree. | Use the robust results; keep one RD file. | measured (source): rdrobust 11.1.0 code lines 1229-1248 |
| C7 | P1 | `references/coding-principles.md:186-199, 201-220` (the checklist "review whenever reading or writing Stata code") | Says `if (x = 0)` and comparing a string to a number fail silently. Both stop with an error. These two items take the place of the real silent traps (C3, C4). The v1 `stata.instructions.md` repeats them. | Replace with float precision and missing-value rules. | measured (ran): r(198) and r(109) |
| C8 | P1 | `references/workflow-best-practices.md:1150-1161` | Example `winsorize` program fails on every call (the `syntax` line makes an option with a default compulsory). With that one-word fix, `percentile(2)` sets every value to missing, because `summarize, detail` does not store `r(p2)`. | Delete; point to `winsor2` or `_pctile`. | measured (ran): r(197); after the fix 74 of 74 prices missing |
| C9 | P1 | `references/workflow-best-practices.md:591-593` | Replaces -99, -98, -97 and 999 with missing in every variable. It errors on string variables and silently erases real values of 999. | `mvdecode` on named numeric variables into extended missing codes (`.a`, `.b`) after checking the codebook. | inferred |
| C10 | P1 | `references/data-management.md:172` | `append ..., force` "when variables differ". It turns a string value into missing with only a note. | Harmonise types first; never `force`. | measured (ran) |
| C11 | P1 | `references/data-management.md:132-135, 141`; `references/spatial-analysis.md:79-82` | `merge` followed by `drop if _merge != 3` or `keep(3)` with no count and no `assert`. | Use `merge ..., assert(match ...)` or report counts before dropping (P10 asks for this). | inferred |
| C12 | P1 | `references/data-management.md:260-262, 372` | `duplicates drop ..., force` and `bysort id year: keep if _n == 1` keep an arbitrary row when keys tie, so the result can change between runs. `set sortseed` and `sort, stable` appear nowhere in the skill. | Sort on a unique key first; teach `isid`, `set sortseed`, `sort, stable`. | measured (tool): 0 hits; inferred for the behaviour |
| C13 | P1 | `references/coding-principles.md:332-337` | "Every production do-file starts with `clear all` and `macro drop _all`." In a sub do-file this deletes the master's path globals and loaded programs. The v1 instructions say master only. | Master do-file only. | inferred |
| C14 | P1 | `references/survey-data-analysis.md:131-132, 549` | Says `centered` is the default for strata with one PSU (PSU: primary sampling unit, the first-stage cluster). The default is `missing`. Line 549 recommends `singleunit(certainty)`, which adds no variance and understates standard errors. | State the default; prefer `scaled` or merging strata, and report the choice. | measured (ran): `r(singleunit)` = missing |
| C15 | P1 | `references/survey-data-analysis.md:35-39, 116-121, 432-433` | Declares second and third stages (`|| ssu`) without a first-stage FPC (finite population correction). Stata then ignores the later stages, so the line suggests a design that is not used. Line 117 also uses region as a PSU. | Say that later stages only count with a first-stage FPC. | measured (ran): variance identical with and without the second stage |
| C16 | P1 | `references/descriptive-statistics.md:253` | "aweight = ... survey data." Survey data need sampling weights (`pweight`) or `svy:`; `summarize` refuses `pweight`. | `svy: mean`, or `mean y [pw=w]`. | measured (ran): r(101) |
| C17 | P1 | `references/coding-principles.md:455-470` | Says some inequality commands treat missing as zero. The documented trap is different: `ineqdeco` drops incomes of zero or less; `ineqdec0` keeps them. | State this; assert incomes are positive or use `ineqdec0`. | measured (source): ineqdeco help line 32 (version 2.0.2 installed here) |
| C18 | P1 | `references/treatment-effects.md:194-205, 341-346, 779` | `teffects psmatch ..., generate(ps)` stores the row numbers of matched neighbours, not propensity scores; the file then plots them as scores. With one match, `ps` silently abbreviates to `ps1`. | `predict ps, ps`. | measured (ran): variables labelled "nearest-neighbor index" |
| C19 | P1 | `references/missing-data-handling.md:299-300, 319-322, 523-524` | "margins works after `mi estimate, post`." It fails. | Use `mimrgns` (on SSC). | measured (ran): r(322) |
| C20 | P1 | `packages/winsor.md:33-34, 49, 52, 55, 264` | Uses `winsor ..., l(0.01) h(0.05)` as tail fractions. `winsor` has no `l()`; `h()` is a count of values. `winsor2` takes no weights, so cut-offs on survey data are unweighted; not mentioned. | Correct; warn about weights. | measured (source): SSC winsor 1.3.0 and winsor2 code |
| C21 | P1 | `references/difference-in-differences.md:172-185, 199-206`; `packages/event-study.md:994-1005` | "Event-time dummies are collinear with year effects when all treated units start together." False when never-treated units exist. The proposed fix `ib(-1).rel_time#1.treated` fails (a factor variable cannot hold negative values). | Delete; explain the choice of reference period. | measured (ran): 0 of 10 dummies dropped; fix r(111) |
| C22 | P1 | `references/bootstrap-simulation.md:12-18, 40, 48, 76-94, 246-265`; `references/difference-in-differences.md:503-508, 720-723`; `references/machine-learning.md:13-42`; `references/treatment-effects.md:496`; `references/nonparametric-methods.md:477`; `packages/outreg2.md:262` | Random draws with no seed (bootstrap, simulation loops, `boottest`, `lasso` cross-validation, `uniform()`). | Every example sets `set seed` (or `seed()`/`rseed()`) above the first draw. | measured (tool): read in the files |
| C23 | P2 | `references/survey-data-analysis.md:350, 374` | `svyset ..., vce(bootstrap) bsn(500)`: `bsn()` is not the number of replications, and survey bootstrap needs replicate weights. | Correct. | measured (ran): `svy: mean` r(459) |
| C24 | P2 | `references/survey-data-analysis.md:151-153` | Builds the FPC as `_N / rate`. `fpc()` takes the rate directly, by stratum. | Correct. | inferred |
| C25 | P2 | `references/panel-data.md:133-134, 270` | `xtreg ..., fd` does not exist. | `regress D.y D.x, noconstant vce(cluster id)`. | measured (ran): r(198) |
| C26 | P2 | `packages/psmatch2.md:405`; `references/matching-methods.md:243-244` | "teffects psmatch: survey weights built in." `teffects psmatch` and `nnmatch` refuse `pweight`. | Correct; matching with survey weights needs another estimator. | measured (ran): r(101) |
| C27 | P2 | `packages/psmatch2.md:180-182, 458, 473-474`; `references/matching-methods.md:573-593` | `psmatch2` results depend on row order (its own code says "Make sure that the sort order is random before calling psmatch2"); `set seed` alone does not randomise the order. Bootstrap standard errors for nearest-neighbour matching are invalid (Abadie and Imbens 2008). `estimates store` after `psmatch2` stores the earlier logit, so the results table shows logit coefficients. | Random sort after a seed; drop the bootstrap advice; use `r(att)`. | measured (source): psmatch2.ado line 254, no `ereturn`; inferred for the literature |
| C28 | P2 | `packages/synth.md:498, 266, 787` | `counit(3) // Exclude California`: `counit()` lists the donors to use (at least two), so this does the opposite and fails. Weights are `e(V_matrix)`, not `e(V_weights)`. | Correct. | measured (source): synth 0.0.8 code and help |
| C29 | P2 | `packages/xtabond2.md:18, 36-38, 135-137, 145-149, 184, 471`; `:241-262` | 14 code lines put a `*` comment after code, which Stata reads as part of the command (the v1 instructions call this "the #1" generated bug). It also credits the Windmeijer correction to `small`; it comes with `twostep robust`. | Use `//`; correct the text. | measured (ran): r(198) "option * not allowed"; inferred for Windmeijer |
| C30 | P2 | `references/machine-learning.md:165-172` | "Double selection" written as `lasso linear price foreign (controls)`: wrong syntax and wrong idea (parentheses mark variables always kept). | `dsregress` or `poregress`. | measured (ran): r(198) |
| C31 | P2 | `references/spatial-analysis.md` (lines 119, 165-171, 179, 187, 224-229, 320, 435, 615, 636, 670, 735) | Most commands are invented: `knn()`, `estat moran varname, weight()`, `estat geary`, `estat lmsar`, `spgenerate ... lisa()`, `webuse texas_counties`. Only `estat moran, errorlag(W)` works. | Drop the file or rewrite from the manual. | measured (ran): r(198), r(101), r(321), r(321), r(198), r(601) |
| C32 | P2 | `references/mata-data-access.md:21-38`; `references/mata-matrix-operations.md:66-75, 99`; `:128-138` | "Critical: Mata's `mean()`, `sum()`, `variance()` return missing if any value is missing." False: `mean()` and `variance()` drop missing rows, and `sum()` treats missing as zero (that is the real trap). Eigenvalue order is descending, not ascending. A `mata ... end` block inside a `program` breaks the program. | Correct. | measured (ran): mean of (1, ., 3) = 2; sum = 4; r(199) |
| C33 | P2 | `references/mathematical-functions.md:215-219, 18`; `references/variables-operators.md:93-101` | "round() rounds half to even": `round(2.5)` is 3. `mod()` formula wrong for negatives. Precedence list puts minus above `^`, but `-2^2` = -4. | Correct. | measured (ran) |
| C34 | P2 | `references/sample-selection.md:484` | `rho = athrho/sqrt(1+athrho^2)`. The correct transform is `tanh(athrho)` (at 1: 0.707 versus 0.762). | `nlcom tanh(...)`. | inferred (algebra) |
| C35 | P2 | `references/tables-reporting.md:362-365, 415-419` | Matrix `sqrt()`, `./` and `putexcel cell = ..., sheet()` fail. | Use Mata or `putexcel set ..., sheet()`. | measured (ran): r(109), r(111), r(198) |
| C36 | P2 | `packages/nprobust.md:333` | Subtracts two fitted curves estimated on different grids, row by row. | Use a shared `eval()` grid. | inferred |
| C37 | P2 | `references/workflow-best-practices.md:77-78, 689`; `references/machine-learning.md:115, 445` | Unknown-user branch ends with `exit` and no code, so the master continues with empty paths. Folds built with `mod(_n, k)` are not random, so `set seed` above them does nothing. | `exit 198`; random folds. | inferred |
| C38 | P3 | various | `hh`/`HH` hour formats swapped (`date-time-functions.md:235`, measured); `strlen`/`ustrlen` example numbers wrong (`string-functions.md:224-225`, measured 6 and 5); `estimates table` does accept `title()` (`linear-regression.md:78-81`, measured); `tobit` `ystar(0,.)` mislabelled (`limited-dependent-variables.md:53`); r(7) listed as "type mismatch" (`advanced-programming.md:383`); `eventdd` credited to Borusyak and Jaravel (`packages/event-study.md:28`); leftover name "StataCopilot" (`workflow-best-practices.md:1182`). | Correct in passing. | as stated |

## 3. Efficiency: size, what an agent loads, duplication

| # | Pri | Finding | Evidence |
|---|---|---|---|
| E1 | P2 | The v2 budgets pass: SKILL.md is 108 of 500 lines; the pack has no tooling. But the skill is 782 KB (about 195,000 tokens), 4.2 times the whole `lang-r` pack (187 KB). | measured (tool) |
| E2 | P2 | Per Stata task an agent loads the description (568 characters, always), SKILL.md (about 2,000 tokens) and "1-3" topic files of 1,300 to 7,800 tokens each. The workflow file alone is about 7,200 tokens. So a typical task costs 5,000 to 20,000 tokens. | measured (tool) |
| E3 | P1 | Duplicates that disagree. DiD sits in three files (2,385 lines, about 17,000 tokens) that share the same errors. RD sits in two files with opposite result names (C6). Package installation sits in three files with three different policies: install interactively only (`repkit.md:97`), auto-install the latest at run time (`workflow-best-practices.md:155-160`, `package-management.md:95-107`), and update everything (`adoupdate, update`). The skill holds 253 install lines across 37 files. | measured (tool) |
| E4 | P2 | Weight is far from this team's work. Survey analysis plus descriptive statistics: 863 lines (2.9%). Niche methods (survival, SEM, spatial, machine learning, maximum likelihood, nonparametric, `nprobust`, missing data, bootstrap): 4,971 lines; programming plus Mata: 3,292 lines; together 28%. These cost little per task, but they hold most of the invented syntax (C31, C30) and most of the upkeep. Five table tools take 2,963 lines (`esttab`, `outreg2`, `asdoc`, `tabout`, `put*`). | measured (tool) |
| E5 | P3 | Parts that cost reading and change no behaviour: an invented runtime benchmark table (`reghdfe.md:168-174`), journal style and colour lists, dialog and class programming, repeated "complete workflow" templates that restate earlier sections. | inferred |
| E6 | — | After the cuts in section 6, about 10,000 to 12,000 lines would remain, with one always-read lead skill of 100 to 150 lines. | guess |

## 4. Comprehensiveness for a World Bank poverty economist

| # | Pri | Gap | What the pack needs | Evidence |
|---|---|---|---|---|
| G1 | P1 (rule) / P2 (full reference) | No poverty or inequality measurement: 0 hits for FGT, poverty line, welfare, Lorenz; Gini appears only in one anti-pattern. | Headcount, gap and severity with `svy: mean`; household weight times household size for person-level estimates; equivalence scales; zero and negative incomes; Gini and Theil (`ineqdeco` vs `ineqdec0`, `fastgini`, `glcurve`); decomposition (`povdeco`, `apoverty`). The R pack's `r-analytical/workflows/welfare-patterns.md` (350 lines) is the model. All these tools are on SSC and installed here. | measured (tool + source) |
| G2 | P2 | No PPP or price adjustment. | PPP vintage, CPI deflation, spatial deflators, units in labels (P10 asks for explicit units). | measured (tool): 0 hits |
| G3 | P2 | No team data access. | `datalibweb` (internal), `pip` (World Bank Poverty and Inequality Platform client; installed here, version 0.11.1, not on SSC), `wbopendata` (SSC); save a snapshot instead of calling the network in the run. | measured (tool + source) |
| G4 | P2 | Harmonised surveys barely covered. | Household and person keys with `isid`; merging survey rounds; `encode` giving different codes in different rounds. | inferred |
| G5 | P1 | Determinism basics missing. | `set sortseed`, `sort, stable`, unique sort keys, `set type double`; seeds for parallel runs. | measured (tool): 0 hits |
| G6 | P1 | Checking Stata code in v2. | Assertions that stop the run; the log check of C1; `datasignature`; `reprun`. The v1 skill `cg-skill-stata-testing` covers part of this but is not in this review. | measured (tool) |
| G7 | P1 | Version pinning of community packages is taught, then contradicted (E3). | `repado` as the rule; commit the project ado folder and the `repadolog` output. | measured (tool) |
| G8 | P1 | Data governance (P12) absent. | 36 code lines `list`/`browse` data rows; `putdocx table = data()` writes raw rows into Word reports (`tables-reporting.md:502-504, 770, 804, 862`); scripts `git add` and commit `.dta` files and push (`external-tools-integration.md:782-789, 794-801, 818-830`); passwords and API keys in code (`external-tools-integration.md:514-515, 542, 590-591`). | measured (tool) |
| G9 | P3 | Small area estimation. | The World Bank `sae` package (SSC) for poverty maps; the spatial file does not serve this. | measured (source) |

## 5. Fit with v2: pack contract, linter, R pack shape, core checks

| # | Pri | Finding | Fix | Evidence |
|---|---|---|---|---|
| F1 | P1 | The validator fails on the glossary check: 43 errors (`kernel` 25, `operator` 7, `manually` 6, `suite` 5). `kernel` and `operator` are standard words in statistics and Stata (kernel density, time-series operators), so rewording them is costly and confusing. Linter: 0 errors. Budgets: pass. | Reword `manually` and `suite`; decide on `kernel`/`operator` (Q2). | measured (tool): mock pack in my scratchpad, `validate_pack.py` exit 1, 1 problem |
| F2 | P1 | Shape differs from `lang-r`. | Rename to `stata-*` folders; pack `lang-stata` with a six-key `pack.json` (`lenses` and `tracks` empty) and `.claude-plugin/plugin.json`; a lead skill (e.g. `stata-shared`) whose body holds the base rules and routing, like `r-shared`, with a description that starts "Read first for any Stata work". Absorb v1 `stata.instructions.md` into it, as `r-shared` absorbed `r.instructions.md`, but fix its two false claims and drop its "MCP Stata connection" line. | read: ADR 0003, `packs/lang-r/r-shared` |
| F3 | P1 | The plan counts two Stata skills. The second, v1 `cg-skill-stata-testing`, is not in the exported folder. | Port it as `stata-testing` after a short review (Q5). | measured (source): `git ls-tree v1` |
| F4 | P1 | The skill's own code would trip the core's checks. `cg.py repro`: home-folder paths in 18 lines, the clock (`c(current_date)`, `$S_DATE`, used to name outputs and logs) in 16, network URLs in 25. `cg.py guard`: `capture assert` or `capture confirm` in 13 lines (guard counts them as silencing a check). | Teach `reproot` or project-relative paths; no dates in output names; downloads saved as snapshots; `confirm` and `assert` without `capture` (they stop the run by themselves) (Q3). | measured (tool): the core's own patterns applied to the skill's code blocks |
| F5 | P1 | `cg.py evidence` would record a Stata check as passed when it failed (C1). | The log check of C1 in the lead skill and in `stata-testing`. | measured (ran) |
| F6 | P2 | For P3 the core asks for `version` in every do-file (good: most templates have it) but has no Stata "lockfile". | Teach `repado` plus committed `repadolog` output as the Stata equivalent; a lens could follow after 2.0. | read: `cg.py` lines 219-224 |
| F7 | P2 | The `version` to write varies by project. | Optional pack setting under `settings` → `lang-stata` (ADR 0003 rule 7), default = installed release (Q4). | inferred |

## 6. Recommendation

**Port with edits.** Not as-is: it fails the validator, and too many examples would teach wrong or failing code. Not a full rewrite: the routing structure, the reproducibility material (`repkit`, `reproot`, `repado`, `reprun`) and most of the regression, panel and table pages are sound and can be kept.

Work for 2.0 (about 1.5 to 2 days of agent work, plus about 2 hours of your review):

1. Write the lead skill (100 to 150 lines, always read): `version`; seeds plus `sortseed` and unique sort keys; `double` for IDs, money and times; missing values compare as larger than any number; `merge ..., assert()` with counts; `svy` and `subpop()`, and person weights = household weight times household size; the batch log check; `repado`/`reproot`; no data rows printed; no installs at run time. Routing to the other skills follows.
2. Fix every P0 and P1 item in sections 1, 2 and 5.
3. Merge duplicates: one DiD file (`csdid` 2.0.x, `did_multiplegt_dyn`, `hdidregress`, `did_imputation`, `eventstudyinteract`), one RD file, one tables file (`esttab` plus official `collect`/`etable`).
4. Drop or defer to after 2.0 (about 8,000 lines): spatial, SEM and factor analysis, survival, machine learning, maximum likelihood, Mata classes and pointers, dialog and class programming, `asdoc`, `tabout`, `outreg2`, graph schemes (Q1).
5. Rename and package to the `lang-r` shape; port `stata-testing` (after its own short review).

After 2.0: a welfare and survey reference (G1 to G4), possibly with a survey-weights lens.

## Questions for the maintainer

- **Q1. Scope for 2.0.** The issue says "close to as-is". Keep all 60 files, or cut and defer the niche files? *Recommended:* cut and defer (step 4). They hold most of the invented syntax and are not this team's daily work.
- **Q2. Glossary words.** `kernel` and `operator` are unconditional avoided words in the core glossary. Reword them in pack text, or make them conditional (for example "kernel (for the core)")? *Recommended:* make them conditional; it is a change to core, so your decision.
- **Q3. `capture assert` / `capture confirm`.** Change the skill to avoid them, or teach `guard` to accept `capture ... if _rc { exit }`? *Recommended:* change the skill; it is cheaper and loosens no check.
- **Q4. Which `version` to teach.** A fixed 19, or a project setting? *Recommended:* a `lang-stata` setting with default 19 (the installed release).
- **Q5. The second v1 Stata skill.** Review `cg-skill-stata-testing` and `stata.instructions.md` before porting? *Recommended:* yes, a short review with the same method.

## Assumptions

- A1. "Current" means StataNow 19.5 as installed here and the SSC files fetched on 2026-11-30. If the team runs Stata 18, a few behaviours may differ; those I measured exist in 17 or 18 onward.
- A2. Token counts use 4 bytes per token. They are rough.
- A3. I used P0 for any wrong number an agent would produce without an error by following the text, as the principles index defines P0 ("an incorrect statistical result").
- A4. I did not add terms to a `GLOSSARY.md`, because the kickoff allows changes to this report only. Terms are explained where they first appear.

## What I did not check

- Windows (exit codes, paths) and Stata 17 or 18.
- Every option of every package: only the ones flagged above. The niche files (survival, SEM, GMM, maximum likelihood, time series) and the plot and table packages (`coefplot`, `binsreg`, `nprobust`, `asdoc`, `tabout`, `outreg2`) were read, not tested line by line; more errors may remain there.
- The v1 `cg-skill-stata-testing` skill. I read `stata.instructions.md` only to place it.
- The literature-based claims (Abadie and Imbens, Lee et al., Montiel Olea and Pflueger) were not re-derived.
- Whether `teffects ipw` or `aipw` accept `pweight` (guess: yes).

## Noticed but not touching

- `docs/v2/HANDOFF.md` says "Stata is not on this machine". StataNow 19.5 is installed at `/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp`.
- Core `cg.py repro`: the Stata seed rule misses `splitsample`, `drawnorm`, `lasso` cross-validation, `mi impute` without `rseed()`, `boottest`, and the draw inside `did_multiplegt`; the clock rule misses `today()` and `now()`; `LOCKFILES` has no Stata entry. A Stata check run through `cg.py evidence` passes on failure (C1).
- The community packages installed on this Mac are old and not pinned (e.g. `ftools` 2.30.3 from 2018, `estout` 3.23 from 2019, `esttab` 2.0.9 from 2016, `ivreg2` 4.1.10 from 2016). An agent running Stata here uses those.
- v1 `stata.instructions.md` repeats the two false "silent bug" claims (C7) and asks for an "MCP Stata connection".
- `SKILL.md:88-89`: the "Community Packages" table has no header row. The description says "21 community packages"; there are 20 package pages plus `package-management.md`.

---

## Appendix: how to rerun the measured tests

Each test is a do-file run in batch mode: `/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp -b do test.do`. The exit code means nothing (C1), so read `test.log`. Only Stata example data (`sysuse`, `webuse`) and made-up data are used. My copies were in this session's scratchpad, which will be cleared; the lines below are enough to rebuild them.

| Test | Code (essential lines) | Result |
|---|---|---|
| Silent traps (C3, C4, C7, C16) | `set obs 5` / `gen x=_n` / `replace x=. in 5` / `count if x>3` → 2; `gen s="840"` / `keep if s==840` → r(109); `generate f=1 if (x = 0)` → r(198); `gen float f=1.1` / `count if f==1.1` → 0; `summarize x [pw=w]` → r(101) | as stated |
| Exit code (C1) | do-file with `this_is_not_a_command`; also `exit _rc, STATA clear` | exit 0 both; `&& ! grep -qE "^r\([0-9]+\);" file.log` gives 1 on failure, 0 on success |
| `winsorize` (C8) | copy lines 1150-1161; `sysuse auto`; `winsorize price, percentile(2)`; then with `[, Percentile(real 5)]` | r(197); then 74 of 74 missing |
| `clean_data` (C5) | copy lines 369-385; `sysuse auto`; `clean_data` | 7 dropped; 0 missing `rep78` left (was 5) |
| Survey (C14, C15, C23) | 400 obs, 4 strata, 40 PSUs; `svyset psu [pw=w], strata(stratum)` then `display r(singleunit)`; `svyset ..., vce(bootstrap) bsn(500)` then `svy: mean y`; compare `e(V)` with and without `|| ssu` | `missing`; r(459); equal |
| `rowtotal` (C2) | `input a b` (1 .) (. .) (2 3); `egen t1=rowtotal(a b), missing` | 1, ., 5 |
| Float (C3) | `gen id2=100000001` / `gen id3=100000002` / `count if id2==id3`; `gen t=clock("2023-01-15 10:30:45","YMDhms")` as float | 74; 10:30:39 |
| Old syntax (R4, R5, C25) | `table foreign rep78, contents(mean price)`; `xtreg ln_wage age tenure, fd` (`webuse nlswork`); `didregress (y x1) (treated x1), group(id) time(year) aipw` | r(198), r(198), r(198); `hdidregress aipw ...` runs |
| Event study (C21) | 40 units, 11 years, 20 treated in 2010; lead/lag dummies with -999 for controls; `regress y lead* lag* i.year i.unit_id`; then `ib(-1).rel_time#1.treated` | 0 dropped; r(111) |
| Matching (C18, C26) | `webuse cattaneo2`; `teffects psmatch (bweight) (mbsmoke mmarried mage fbaby), ate generate(ps)`; same with `[pweight=w]` | `ps1...` labelled "nearest-neighbor index"; r(101) |
| `mi` (C19) | `sysuse auto`; `mi set mlong`; `mi impute pmm rep78 price mpg, add(5) rseed(1)` without and with `knn(5)`; `mi estimate, post: regress ...`; `margins` | r(198) without `knn()`; `margins` r(322) |
| Spatial (C31) | 40 random points; `spset id, coord(cx cy)`; `spmatrix create idistance W`; the skill's commands | r(198), r(101), r(321), r(321), r(198), r(601) |
| Mata (C32) | `mata: mean((1\.\3))`, `sum((1,.,3))`, `symeigenvalues((2,0\0,5))` | 2, 4, first = 5 |
| Functions (C33) | `display round(2.5,1)`, `mod(-7,3)`, `-2^2` | 3, 2, -4 |
| `xtabond2` comments (C29) | `webuse abdata` / `xtset id year` / `xtreg n L.n, fe     * Biased downward` | r(198) |
| Lasso (C30) | `sysuse auto`; `lasso linear price foreign (mpg weight ...), selection(plugin)` | r(198) |
| Hub checks (F1) | copy the skill into a scratch `lang-stata/` folder with a six-key `pack.json`; run `tools/lint_skills.py`, `tools/check_glossary.py`, `tools/validate_pack.py`, `tools/check_budgets.py --pack` | 0 errors; 43 errors (exit 1); 1 problem (exit 1); pass |
