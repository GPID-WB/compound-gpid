# ADR 0015: Two budget raises for 2.0, `tests/core` by 10 lines and the hub tooling to 2,150, with the equal deletion from the core tooling

Date: 2026-12-08. Status: the two raises decided by the maintainer on 2026-12-08, in the one reply to the final report of the 2.0 release work (`.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md`, decisions D24 and D25): "rerun 29 counts; D24 yes; D25 yes; D45 keep; D14 a". The equal deletion below is replaced by ADR 0016 (2026-12-08): no equal deletion, and the core limit is 4,000 again.

## Context

`SCOPE.md` asks that a raised limit comes with a decision record and an equal deletion elsewhere. The 2.0 release plan leaves each raise to the maintainer by name, after the slice's own cuts (R116, Q25).

- Slice S34 (#267) adds a check of how a plan chooses to `tests/core/test_plan.py`, after folding it into the plan template's test. With S11 and S19, which join `v2` at the same time, `tests/core` stands at 5,220 lines, where 1.5 times the 3,475 lines of core tooling allows 5,212.
- Slice S16 (#263) adds `tools/admin/check_install_evidence.py`, 134 lines, which puts the hub tooling at about 2,136 of its 2,000. Slice S28 had already deleted the spent `tools/admin/create_v2_issues.py` (R116), and no cut of S16's own covers 126 lines.

## Decision

- **`tests/core` may hold 10 lines more than 1.5 times the core tooling** (D24). `tools/check_budgets.py` holds the raise by name, in `TEST_RAISE`; every other group of tests keeps the ratio alone.
- **The hub tooling limit is 2,150 lines** (D25), in `HUB_BUDGET`.
- **The equal deletion is 160 lines off the core tooling limit, from 4,000 to 3,840** (ADR 0007), in `PACK_BUDGET`. The core tooling is 3,475 lines with S11 and S19, so the cut takes room the core does not use, and no code.

## Considered and set aside

- Dropping tests to fit, the reply's other form for D24 ("D24: drop <tests>"): each test that S34, S11 and S19 add holds a check of the plan (C110, C14, C15, C142).
- Deleting files under `tools/` to fit, the other form for D25 ("D25: delete <files>"): the files left there are called by CI, by the tests or by a check of the plan.
- Waiving the equal deletion, as ADR 0007 did once: that record keeps the rule in force for the next time.
- Deleting 160 lines of text or code elsewhere: neither the plan nor the reply names such a deletion, and choosing one would widen the work.

## Consequences

- `SCOPE.md` names this record beside the raises.

## Changes

- 2026-12-08, ADR 0016: no equal deletion with a raise. The core tooling limit is 4,000 again (commit `32dfd036`), and the question this record left open, where the deletion comes from, is closed.
- 2026-12-10, #273 (D125 of the release work report, ADR 0016): the `tests/core` limit is raised by 12 lines, to 148 over the ratio. The code grew by 3 lines (cg.py writes UTF-8, which allow 4 lines of tests); the tests by 16: one test, 9 lines and its spacing, that holds cg.py to UTF-8 through a pipe that takes ASCII, which stands for the Windows code page on every system; the encoding named where the tests run cg.py, which wraps three lines; a test that read and wrote a work report in the system's encoding, which wraps one; and the skip on Windows of a file name it refuses, with its reason. Looked at to give lines back: the new test first set up its own environment and imports (21 lines over); the shared `cg` helper now takes more of the environment instead, which gave 10 back. No other line was found without dropping a check.
- 2026-12-15, #281 (ADR 0016): the `tests/core` limit is raised by 18 lines, to 166 over the ratio. In the fixes of the review of #281 the code grew by 12 lines, which allow 18 lines of tests, and 5 lines were free before; the tests grew by 41. The test of an address or a token in a file name now stands apart from the test of a line of 5 MB, as the review asked, and holds three addresses joined in a run, a file suffix kept, a long last part not kept, and two files of data that mask alike in one commit, which stay two lines (19 lines with the 5 MB test, 12 more than the one test they replace); a test of unchanged lines in a hunk under `GIT_DIFF_OPTS`, after an approval record, with a token on an unchanged line (11); a test of file names that git cannot be given back, built with git alone, and the import it needs (16); and their spacing. Each fails before its fix, or when its part of the fix is taken out. Looked at to give lines back: the docstrings of the 5 MB test and of the name test, which gave one each; the test of approval records, whose exact output and one file per commit do not hold a record and a note in one commit; putting the 5 MB line in the test of unchanged lines, which would join again two checks the review asked to keep apart; and the earlier tests of `check-push`, each of which holds a case. No other line was found without dropping a check.
- 2026-12-16, #237 (ADR 0016, D329 of the release work report): the `tests/core` limit is raised by 55 lines, to 221 over the ratio. The code grew by 12 lines (`unheard`, the rule `approve` and status now share; the line of status that lists a lesson that waits; `BEFORE_SETUP`), which allow 18 lines of tests, and 12 were free before; the tests grew by 85: one new file, `tests/core/test_status_help.py`, which check C13 of the release plan names, with three tests: every decision that waits, in one project built from the helpers of five other test files; the text of the status and understand playbooks and where the guide sends each; and help. Each fails when one of the behaviours it holds is taken out (14 changes tried). Looked at to give lines back: the first draft, 103 lines, cut to 85 by shorter docstrings and one test for the text of both playbooks; one test for both lines of "Done when" (C13 proves each, so they stay apart); the helper `waits`, used three times; and the older tests of each kind of decision that waits, each of which holds its own command. No other line was found without dropping a check.
