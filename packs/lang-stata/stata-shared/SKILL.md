---
name: stata-shared
description: "Read first for any Stata work: before writing, reviewing or debugging Stata code in .do and .ado files. Gives the pack's version setting (default 19), the first lines every do-file starts with, the base rules every do-file follows (storage types, missing values, merges, sorts and seeds, survey weights, pinned packages, no data rows printed), which Stata skill to load next, and the check that runs a do-file and reads the Stata log, since Stata in batch mode exits 0 on an error."
metadata:
  derived-from: "GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/instructions/stata.instructions.md"
---

# Stata: Where to Start, and Base Rules

Read this skill before any Stata work. It holds the pack's settings, the first lines of a do-file, the base rules that every do-file follows, which other Stata skill to load, and how a check runs a do-file. Its rules come from version 1's `stata.instructions.md` and the review of version 1's Stata skills, with that file's wrong claims fixed.

## Which Stata Skills to Load

- `stata-best-practices`: the reference by topic (data work, regression, panels, survey data, causal methods, graphs, tables, programming, Mata) and by community package. Its routing table names the one to three files to read.
- `stata-testing`: when writing, reviewing or debugging assertions, data checks, checks of results, or reproducibility checks with `reprun`.

## Settings

A project records this pack's settings in `.cg-docs/config.json`, under `settings` → `lang-stata`, and `cg.py status` prints them (such as `lang-stata.version=18`). A setting that is absent takes its default here.

| Setting | Default | What it does |
|---|---|---|
| `version` | `19` | The Stata version each do-file declares on its first line, to request that version’s command behavior. |

## The First Lines of a Do-File

- The first line is `version <version>`, with the project's `version` setting, `version 19` when it is absent.
- A do-file that draws at random (`runiform()`, `rnormal()`, `sample`, `bsample`, `bootstrap`, `simulate`, `permute` and the like) sets `set seed <number>`, a fixed number, below the `version` line and above its first draw. A do-file that builds made-up data with `_n` only needs no seed.
- `clear all` and `macro drop _all` go in the master do-file only: in a do-file that the master calls, they can delete the master’s globals and loaded programs.
- `set more off` is not needed: it is off by default, in batch mode too.

```stata
version 19
clear
set obs 100
set seed 20261204
generate u = runiform()
```

Start the master do-file in the project folder. Pin its packages before calling other do-files.

```stata
version 19
clear all
macro drop _all
// Start in the project root with its populated package folder.
which repkit
repado using "code/ado"
do "code/01_clean.do"
do "code/02_analysis.do"
```

## Base Rules

These are the traps that give a wrong number with no error. Each holds in every do-file.

### Storage types

- `generate` stores a `float` by default, which holds about 7 digits: IDs above 16,777,216 collide, and times in milliseconds lose seconds. Use `generate double` (or `long` for whole numbers) for IDs, money and times, or `set type double` at the top of the do-file.
- After building any key, `isid` it: it stops the run when two rows share the key.

```stata
assert inrange(hh_number,0,999999) & hh_number==floor(hh_number)
assert inrange(region,0,9007199253) & region==floor(region)
generate double hh_key = region * 1000000 + hh_number
isid hh_key
```

### Missing values

- A missing value (`.`, `.a` to `.z`) compares as larger than any number, so `age > 64` is true for a missing age. Add `& !missing(age)` to every comparison with `>` or `>=`.
- `egen total = rowtotal(a b)` adds a missing part as zero; its `missing` option gives missing only when every part is missing. For a welfare aggregate, count the missing parts and stop or flag them.

### Merges

- Never `merge m:m`. After a `merge`, state what must match: `merge 1:1 hhid using "<file>", assert(match master)`, or report the counts of `_merge` before dropping any row.

### Sorts and seeds

- Stata breaks ties in a sort at random, so `bysort hhid: keep if _n == 1` keeps a different row from run to run when a household has two rows. Sort on a key that is unique (check it with `isid`), or give a second sort variable: `bysort hhid (year):`.
- `sort hhid, stable` keeps the current order within ties. Use the `sort, stable` option only when that current order is itself fixed.
- `set sortseed` fixes how ties are broken, but Stata's own help says to use it rarely, and the help of repkit 4.0's `reprun` and `repscan` warns against it: it hides a sort that depends on ties, and the order of ties can still differ between Stata editions and numbers of processors. Fix the sort key instead.
- `set seed` with a fixed number above the first draw; a command with its own `seed()` or `rseed()` option takes a fixed number there. In a parallel run, give each worker its own fixed seed and record them.
- `set type double` at the top, or `generate double` each time, so that a key or a total does not change with rounding.

### Survey estimates

- Declare the design once with `svyset`, with sampling weights (`pweight`), the primary sampling unit and the strata, and estimate with `svy:`. Survey data need `pweight` or `svy:`, not `aweight`.
- For a group, use `svy, subpop(<group>):`, never `if`: `if` drops units from the design, so standard errors can change.
- The unit of the estimate sets the weight. In a file with one row per household, a person-level estimate, such as the share of people who are poor, weights each household by its household weight times its household size. In a file with one row per person, use the person weight supplied by the survey, or the household weight if every member has that same weight. A household-level estimate uses the household weight as it is.

```stata
* Stop when a welfare, weight, size, psu, stratum or subpop variable is missing: svy would drop that household from the headcount's denominator
assert !missing(welfare, hh_weight, hh_size, psu, stratum, urban)
assert hh_weight>0 & hh_size>0 & inlist(urban,0,1)
generate double person_weight = hh_weight * hh_size
* <poverty_line>: <ppp_year> PPP dollars per person per day, the unit of welfare
generate byte poor = welfare < <poverty_line>
svyset psu [pweight = person_weight], strata(stratum)
svy, subpop(urban): mean poor
```

- For poverty maps by small area estimation, the World Bank's `sae` package (on SSC) is the tool.

### Pinned packages

- Pin community packages with `repado` of repkit: `repado using "<project>/code/ado"` at the top of the master do-file makes Stata read packages from that folder and Stata’s BASE directory. Install each package once, by a person at the Stata prompt, into that folder; commit the folder and the output of `repadolog`.
- No `ssc install`, `net install` or `adoupdate` in a do-file: a run would then take whatever version is current that day. `which <package>` without `capture` stops the run when a package is missing.

### Paths, dates and downloads

- Paths come from the project root that `reproot` sets, or are relative to the project folder; never a home-folder path.
- No date from the clock in a file name or an output: git keeps the versions.
- A download is saved once in the project, with its date and source in the data register, and the do-file reads that copy.

### Data stays closed

- No `list`, `browse` or `edit` of data rows, and no `putdocx table = data()`: report counts (`count`, `tabulate`) and check with `assert` and `isid`.
- Never commit a `.dta` file or a credential.

### Code style

- `//` for a comment after code; `*` starts a comment only at the start of a line (after code, Stata reads it as part of the command). `///` continues a line; never `#delimit ;`.
- Prefer `local` to `global`; globals only in the master do-file, with a project prefix. `tempvar`, `tempname` and `tempfile` for temporary objects.
- Save `r()` and `e()` results to locals right after the command that made them: the next command of the same class wipes them.
- `quietly` inside loops and programs; `log using <file>, replace` so that a second run does not stop.

### Checks that stop the run

- `assert` and `confirm` stop the run when they fail. `capture assert` or `capture confirm` only when the next lines check `_rc`.
- `datasignature confirm` stops when a data file changed; `reprun` of repkit runs a do-file twice and compares the random-number state, the sort state and the data line by line. `stata-testing` has the patterns.

## Checking a Do-File: Read the Log

Stata in batch mode exits 0 even when the do-file stops on an error (measured in StataNow 19.5), so a check whose command is only `stata-mp -b do file.do` passes on a broken do-file. A check of a do-file runs it through `scripts/run_do.py` beside this file, which reads the log:

```bash
python3 <this skill's folder>/scripts/run_do.py path/to/analysis.do
```

- It runs Stata in batch mode from the current folder, so the do-file's relative paths and its log, `analysis.log`, are in that folder.
- It exits 1 when the log holds an error line, `r(<code>);`, and prints the lines just above it; an error that `capture` handles writes no such line. It exits 0 when the log holds none, and 2 when the do-file, Stata or the log is missing.
- It finds Stata from `--stata PATH`, then the `CG_STATA` environment variable, then `stata-mp`, `stata-se` or `stata` on the PATH, then the usual install folders on macOS, Windows and Linux.

Run it as the check's command, so that its exit code is the check's verdict.
