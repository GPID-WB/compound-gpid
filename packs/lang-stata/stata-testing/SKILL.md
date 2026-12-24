---
name: stata-testing
description: "Testing and reproducibility best practices for Stata. Covers inline assertions (assert, and capture only with a test of _rc), the Stata log check (batch Stata exits 0 on an error), data validation patterns (isid, duplicates, misstable), econometric result verification (reldif, _b[], test), reprun/repkit reproducibility workflows, test scaffolding (foreach loops, preserve/restore), and testing anti-patterns with fixes. Load when writing, reviewing, or debugging assertion blocks, data validation, result verification, test scaffolding, or reproducibility checks in .do/.ado files. Use alongside stata-shared for the base rules and the log check, and stata-best-practices for coding principles and package reference."
metadata:
  derived-from: "GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/skills/cg-skill-stata-testing/SKILL.md"
---

# Stata Testing & Reproducibility Skill

You have access to Stata testing reference files. **Do not load all files.**
Read only the 1–2 files relevant to the user's current task using the routing
table below.

> **Comment style**: Code examples use `*` for full-line comments. In project `.do` files, use `//`
> as the default comment style, as `stata-shared` says (`*` is reserved for section delimiters, and after code it is not a comment).

**Cross-references**:
- `stata-shared` —
  the base rules, and `scripts/run_do.py`, the check that runs a do-file and reads its log
- `stata-best-practices` —
  coding principles, repkit API docs, all 21 community packages
- `r-testing` (pack `lang-r`) —
  R testing patterns for Stata→R migration context

## A Check Fails Only When the Log Says So

Stata in batch mode exits 0 even when the do-file stops on a failed `assert` or on `error 459`, so a check whose command only runs the do-file (`stata-mp -b do tests.do`) passes whatever the do-file finds. Run each test do-file through `run_do.py` of `stata-shared`, which exits 1 when the log holds an error line, `r(<code>);`. An `assert`, a `confirm` or an `error` stops the do-file and writes that line; a failure that `capture` handles writes none, so a harness that counts failures ends with `error 459` when the count is not zero.

---

## Routing Table

| File | Topics & Key Commands |
|------|-----------------------|
| [`references/assertions-and-error-handling.md`](references/assertions-and-error-handling.md) | `assert`, `capture` with `_rc`, the error line in the log that makes a check fail, soft assertions, structured assertion blocks |
| [`references/data-validation.md`](references/data-validation.md) | `isid`, `duplicates`, `misstable`, `inrange`, panel structure, survey design, type safety |
| [`references/result-verification.md`](references/result-verification.md) | `_b[]`, `reldif`, `test`, coefficient bounds, sign checks, FGT index checks |
| [`references/reproducibility-reprun.md`](references/reproducibility-reprun.md) | `reprun`/`reproot`/`repscan` testing patterns (full repkit API → `stata-best-practices`), `set seed`, result caching |
| [`references/test-scaffolding.md`](references/test-scaffolding.md) | `foreach` loops, `preserve`/`restore`, `tempfile`, test harness, pass/fail reporting |
| [`references/anti-patterns.md`](references/anti-patterns.md) | 9 testing-specific anti-patterns with ❌ wrong / ✅ correct patterns and explanations |
| [`references/workflow-examples.md`](references/workflow-examples.md) | End-to-end examples: poverty FGT, PPP conversion, survey estimates, DiD testing |
