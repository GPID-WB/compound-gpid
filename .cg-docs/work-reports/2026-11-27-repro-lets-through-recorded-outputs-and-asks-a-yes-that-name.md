---
type: work-report
schema: 2
title: "repro lets through recorded outputs and asks a yes that names them"
date: 2026-11-27
status: in-progress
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

## Changed

| File | What changed and why |
|---|---|
| <a file the change created, changed or deleted> | <what changed in it, and why> |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| <its ID in the plan, or its command> | <what it catches, and what it would miss> |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

- Digest of each output file the change produced or moved: <the path and its digest from `git hash-object`, before and after where there was a baseline; or "no output moved">
- Validation, for a number: <what it was compared with, and the two values; or "no number changed">

## Self-review

| Principle | Verdict | Finding, with file and line |
|---|---|---|
| P3 Deterministic by default | <PASS, FLAG or NOT APPLICABLE> | <the finding with file and line, or "none"> |
| P4 Prove it works | <PASS, FLAG or NOT APPLICABLE> | <the finding with file and line, or "none"> |
| P6 Smallest change | <PASS, FLAG or NOT APPLICABLE> | <the finding with file and line, or "none"> |

review-mode: self-review

## Not checked

<what you did not check, and why>

## Noticed but not touching

<unrelated things you saw and left alone, or "nothing">
