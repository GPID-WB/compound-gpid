---
type: work-report
schema: 2
title: "ADR 0009 and the handoff record options 3 and 5 of repro"
date: 2026-11-28
status: completed
size: quick
plan: 
---

# ADR 0009 and the handoff record options 3 and 5 of repro

## Asked

"Update ADR 0009 and docs/v2/HANDOFF.md for options 3 and 5 of #230 (commits 61aac1a8 and d57463c7)"

Restated: write into ADR 0009 and the handoff what `61aac1a8` and `d57463c7` built, with a test of the ADR's wording. Left alone: the code, ADR 0006 (it describes the record of `evidence`), and every other open point.

## Risk

Every fact is no. `number`: text only, no number anyone reads changes. `personal`: none touched. `irreversible`: an edit and a local commit can be undone; the push is declared apart, as its own stop. `interface`: an ADR and the handoff are read, and no code or command relies on their wording, except the test this work adds. `choice`: the maintainer decided options 3 and 5 on #230. `no-check`: the test of the ADR's wording and the glossary check can fail.

**The push (stop rule 1).** Push commit `573f9059` to `origin/v2` of `GPID-WB/compound-gpid`, and after it the commit of this stop's records. Others pull that branch, so a pushed commit can be reverted by a new one but not taken back. No other branch, tag or release is touched.

## Changed

| File | What changed and why |
|---|---|
| `docs/adr/0009-determinism.md` | A sentence of the decision on running in the project, a dated line under "Changes" for options 3 and 5, and the open point on running in the project, which said that every close stops. |
| `docs/v2/HANDOFF.md` | The header line, the rows "Determinism verifier" and "Tests" of "What exists", item 67 (the build) and item 68 (next), and the decision of task 2.7 on the refusal marked as decided. |
| `tests/core/test_determinism.py` | `test_230_adr_0009_records_options_3_and_5_and_no_longer_stops_every_close`. |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| C1 `uvx --offline pytest -q tests/core/test_determinism.py` | An ADR 0009 with no line for options 3 and 5, or one that still says every close stops. It does not read the handoff. |
| C2 the six checks of `CONTRIBUTING.md`, pytest as `uvx --offline pytest -q` | A word the glossary forbids, a budget over its limit, any test of the suite. It does not judge whether the text is true. |
| `guard` | A removed or skipped test, a silenced checker, a file outside the three. |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

- C1 failed before the change to the ADR (`.cg-docs/evidence/2026-11-28-adr-0009-and-the-handoff-record-options-3-and-5-of-repro/0002-20261129T024819Z-ad-hoc.json`) and passed after it (`.cg-docs/evidence/2026-11-28-adr-0009-and-the-handoff-record-options-3-and-5-of-repro/0012-20261129T025612Z-ad-hoc.json`).
- C2: the first run failed on one word, "by hand", in the handoff (`.cg-docs/evidence/2026-11-28-adr-0009-and-the-handoff-record-options-3-and-5-of-repro/0004-20261129T024958Z-ad-hoc.json`, and the test that runs the check, `.cg-docs/evidence/2026-11-28-adr-0009-and-the-handoff-record-options-3-and-5-of-repro/0009-20261129T025523Z-ad-hoc.json`). The text was fixed, not the check. Then the glossary check passed (`.cg-docs/evidence/2026-11-28-adr-0009-and-the-handoff-record-options-3-and-5-of-repro/0010-20261129T025542Z-ad-hoc.json`), and so did the full suite, 327 passed and 1 skipped (`.cg-docs/evidence/2026-11-28-adr-0009-and-the-handoff-record-options-3-and-5-of-repro/0013-20261129T030139Z-ad-hoc.json`); the other four checks in `.cg-docs/evidence/2026-11-28-adr-0009-and-the-handoff-record-options-3-and-5-of-repro/0005-20261129T024958Z-ad-hoc.json` to `.cg-docs/evidence/2026-11-28-adr-0009-and-the-handoff-record-options-3-and-5-of-repro/0008-20261129T025000Z-ad-hoc.json`.
- The count of 327 tests written in the handoff is measured by that run.
- `guard: clean`.
- Digest of each output file the change produced or moved: no output moved.
- Validation, for a number: the line counts in item 67 are those `tools/check_budgets.py` and `wc -l` gave in the first piece of work.

## Self-review

| Principle | Verdict | Finding, with file and line |
|---|---|---|
| P3 Deterministic by default | NOT APPLICABLE | none: text, and no output |
| P4 Prove it works | PASS | none: the test failed first, and the one failure of the glossary was fixed in the text |
| P6 Smallest change | PASS | none: three files; no sentence outside what options 3 and 5 changed |

review-mode: self-review

## Not checked

- No test reads the handoff's new items; whether they are true rests on the first work report and the commits they name.
- The push to `origin/v2` is a stop of its own, asked after this record.

## Noticed but not touching

- ADR 0006 describes the record of `evidence` and does not name its new key `outputs`.
