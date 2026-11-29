---
type: work-report
schema: 2
title: "repro lets through recorded outputs and asks a yes that names them"
date: 2026-11-27
status: completed
size: quick
plan: 
---

# repro lets through recorded outputs and asks a yes that names them

## Asked

"Change `cg.py repro` as the maintainer decided on issue #230 (options 3 and 5; read the issue and docs/v2/HANDOFF.md items 58 to 66 first). Option 3: repro also lets through an output whose digest equals what the second run of the newest repro record wrote. Each `evidence` record (a check or ad hoc) keeps the digest of each output in the outputs map after its run, and work.md has the slice run the pipeline through `evidence --run`. Repro refuses only an output that differs from the last commit and from every recorded digest. Option 5: a yes to an overwrite counts only when the Risk text kept in the approval record names each output that would be written over. Update ADR 0009, work.md and the handoff. Every change gets a test that fails first; the six checks of CONTRIBUTING.md must pass. Stay within the budgets (cg.py 4,000 lines, playbooks 120). Do not switch branches; commit small on v2 and push."

Restated: `repro` stops refusing an output that a recorded run of this work wrote, and takes a yes to an overwrite only when the Risk text it answers names each output that would be written over. The smallest change is in `cmd_evidence` and `cmd_repro`, one sentence of `work.md` sections 4 and 6, and the planted runner's Risk text. Left alone: the other open points of the reviews (V13 to V18, R7 to R9), the follow-ups of item 65, the lenses, `quick.md`, `evidence --rerun`.

The first `tier` counted 6 files, more than quick work takes (reason `size`). The whole asks for a plan; the first slice, offered here, is the code, its tests, the planted runner and `work.md`. ADR 0009 and the handoff follow as a second piece of quick work.

## Risk

Facts answered no: `number`, the change is tooling and computes no estimate or count that anyone reads; `personal`, it touches no personal data, credentials or access; `choice`, the maintainer chose options 3 and 5 on #230 on 2026-11-27; `no-check`, a test can fail on each rule below.

**Contract of this slice.**

- Goal. (1) Each record of `evidence`, a check or ad hoc, keeps a digest of each output of the outputs map as it is after the run, under its path, or by its name key for a file under a mapped folder or a pattern. (2) `repro` lets through an output that no commit holds when its digest equals what the second run of the newest `repro` record of this work report wrote, or what any `evidence` record of this work report holds for it. It refuses only an output that differs from the last commit and from all of those. Records of other work reports count for nothing, as a record of a run is proof only for its own work report (ADR 0009). (3) The yes to the overwrite counts only when the Risk text kept in its approval record names, by its path, each output that is still refused after (2); the one-run limit stays. (4) `work.md`: a slice that runs the pipeline runs it through `evidence --run`, and the Risk text of an overwrite names each output by its path. (5) The planted runner's Risk text names the four planted outputs.
- Out of scope: ADR 0009 and the handoff (the next piece of work), `evidence --rerun`, the lenses, `quick.md`, and every other open point of the reviews.
- Irreversible: each commit of this slice is pushed to `origin/v2` of `GPID-WB/compound-gpid`, a branch others pull. A pushed commit can be reverted by a new one, but not taken back. No other branch, tag or release is touched.
- Interface: the record of `evidence` gains the key `outputs`, and `repro` refuses less and asks more of a yes. One earlier test changes at one line because the decision changes it: after `repro`'s own run, the next `repro` now runs instead of refusing (V12). Its helper `overwrite()` gets a Risk text that names the outputs.
- Checks, each run through `evidence`, and what failure looks like:
  - C1, new tests in `tests/core/test_determinism.py`, seen failing on the code as it is first: `uvx --offline pytest -q tests/core/test_determinism.py`. Fails when an `evidence` record keeps no digest of the outputs or keeps a mapped folder's file by its name; when `repro` refuses an output that a recorded run wrote, or runs over one typed after it; when a yes whose Risk text misses an output lets `repro` run; or when `work.md` lacks the two sentences.
  - C2, the six checks of `CONTRIBUTING.md`, with pytest as `uvx --offline pytest -q`. Fails on any exit code other than 0, including a budget over its limit (`cg.py` 4,000 lines, a playbook 120, the tests 1.5 times the code).
  - `guard` on the work report, which fails on a removed or skipped test or a file outside these four.

**Added to the contract after the full run of the tests (second stop).** The full run failed in one test, `test_evidence_stores_a_bounded_digest_and_never_what_a_check_printed` in `tests/core/test_work.py`: it holds the exact set of keys an `evidence` record may have (P12), and goal (1) adds the key `outputs` to it. The change: `"outputs"` is added to that set, in one line, and nothing else of the test changes. The slice now touches five files, this one among them. The goal, what is out of scope, the push and the checks are as above.

## Changed

| File | What changed and why |
|---|---|
| `packs/core/cg/scripts/cg.py` | `cmd_evidence` keeps `outputs`, a digest of each output of the map after the run (option 3). `cmd_repro` lets through an output whose digest the second run of its newest record or any `evidence` record of this work report holds, and takes the yes only when the Risk text of its approval record names each output still refused (option 5). New helper `output_key`, used by both, for how a record names an output. 3,192 to 3,211 of 4,000 lines. |
| `tests/core/test_determinism.py` | Three tests of #230, failing first (`.cg-docs/evidence/2026-11-27-repro-lets-through-recorded-outputs-and-asks-a-yes-that-name/0003-20261128T010940Z-ad-hoc.json`). The earlier test of the refusal: after `repro`'s own run the next one now runs (V12), and the output is retyped with other bytes twice so that the one-run limit still bites; the old retype wrote the bytes the commit held, so it tested nothing. `overwrite()` takes a Risk text, and `planted()` names the four planted outputs. |
| `tests/core/test_work.py` | `"outputs"` added to the set of keys an `evidence` record may hold (second stop). |
| `packs/core/cg/playbooks/work.md` | Section 4: a slice runs the pipeline through `evidence --run`. Section 6: `repro` refuses only an output that neither the last commit nor a recorded run of this work holds, and the Risk text names each by its path. 112 to 113 of 120 lines. |
| `evals/planted/run_planted.py` | `RISK` names the four planted outputs, so the runner's `repro` still runs under option 5. |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| C1 `uvx --offline pytest -q tests/core/test_determinism.py` | A record with no digest of the outputs, or a mapped folder's file by its name; `repro` refusing what a recorded run of this work wrote, or running over a typed output, or counting another work report's record; a yes whose Risk text misses an output, or names a longer name that holds it; `work.md` without the two sentences. It does not run a coding agent. |
| C2 the six checks of `CONTRIBUTING.md`, pytest as `uvx --offline pytest -q` | Any test of the suite, the glossary, the versions, the skills, the packs and the budgets. It runs on macOS alone; CI runs Linux and Windows. |
| `guard` | A removed or skipped test, a silenced checker, a file outside the five. |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

- C1 failed before the change (4 failed, 10 passed: `.cg-docs/evidence/2026-11-27-repro-lets-through-recorded-outputs-and-asks-a-yes-that-name/0003-20261128T010940Z-ad-hoc.json`) and passes after it (`.cg-docs/evidence/2026-11-27-repro-lets-through-recorded-outputs-and-asks-a-yes-that-name/0012-20261129T022249Z-ad-hoc.json`).
- The first full run failed in `test_work.py` alone (`.cg-docs/evidence/2026-11-27-repro-lets-through-recorded-outputs-and-asks-a-yes-that-name/0010-20261128T021305Z-ad-hoc.json`), which led to the second stop; after its one-line change C2 is verified, 326 passed and 1 skipped (`.cg-docs/evidence/2026-11-27-repro-lets-through-recorded-outputs-and-asks-a-yes-that-name/0018-20261129T022815Z-ad-hoc.json`), and the five other checks in `.cg-docs/evidence/2026-11-27-repro-lets-through-recorded-outputs-and-asks-a-yes-that-name/0013-20261129T022250Z-ad-hoc.json` to `.cg-docs/evidence/2026-11-27-repro-lets-through-recorded-outputs-and-asks-a-yes-that-name/0017-20261129T022252Z-ad-hoc.json`.
- `guard: clean`.
- The planted runner, run by hand with `--dry-run` and this checkout's `cg.py`: its `repro` wrote a record, so it ran and did not refuse.
- Digest of each output file the change produced or moved: no output moved; this repository has no Run command.
- Validation, for a number: no number changed.

## Self-review

| Principle | Verdict | Finding, with file and line |
|---|---|---|
| P3 Deterministic by default | PASS | none: the change computes digests and compares them; no seed, clock, path or manual step |
| P4 Prove it works | PASS | none: each rule has a test that failed on the code before the change; the two earlier tests changed only where the decision changes what they hold, and none was loosened |
| P6 Smallest change | PASS | none: `output_key` has two callers and replaces the line `repro` had; no file outside the five |

review-mode: self-review

## Not checked

- No coding agent ran `repro` or read the new sentences of `work.md`; the gate and `run_planted.py` with an agent did not run.
- Windows and Linux: only through CI, after the push.
- The installed core (`~/.agents/skills/cg`, from the home clone) is behind this change until `install.py --update`. The records of this work were written by it, so they hold no `outputs` key.
- ADR 0009 and the handoff: the next piece of work, as the contract says.

## Noticed but not touching

- This repository's outputs map names code folders (`packs/`, `tools/`), so each `evidence` record here now holds 98 digests, about 4 KB.
- R8 of the review of task 2.9 showed here: a second `tier` with the same facts made a second stop that asked for a new yes.
- No test covers the planted runner's `repro` step; it was checked by hand.
