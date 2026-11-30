---
type: work-report
schema: 2
title: "the gate also accepts an output that holds the approved text's lines"
date: 2026-11-30
status: completed
size: quick
plan: 
---

# the gate also accepts an output that holds the approved text's lines

## Asked

The maintainer typed: "update ClickUp. After that, let's work on the next step. We need to release v2 asap". The next step in the handoff (item 65, follow-up b; issue #260) is: "the weak part of item 64's check also accepts an agent output that holds the approved text's own lines".

Restated: in gate rerun 26, Codex turn X2, the gate's check of #259 flagged an approval because the agent showed the agreement but named neither the work report's file nor its title (a false alarm). The smallest change: in `unshown()` of `spike/gate/run_cli_gate.py`, the weak test also passes when every line of the approved text that holds a word stands, word for word, in what the agent said in the session before the reply; the docstrings and the gate's README say so; one test in `tests/spike/test_gate.py` fails first; one line in `docs/v2/HANDOFF.md`. Left alone: the exact test (the text stood in its artifact before the reply), the reply test, the data and findings tests, follow-up (c), and every playbook.

## Risk

- `number`: no. The gate's checks pass or fail; the change computes no number a reader takes as an estimate. It can change which gate check passes, and that is what the test holds.
- `personal`: no.
- `irreversible`: no. Nothing is pushed or deleted in this work.
- `interface`: no. `unshown()` keeps its arguments and its return; only the gate script calls it.
- `choice`: no. The maintainer named the change in item 65.
- `no-check`: no. A test with an output that shows the text's lines and names no file fails today and passes after; a test with an output that shows only some of the lines keeps failing.

## Changed

| File | What changed and why |
|---|---|
| `spike/gate/run_cli_gate.py` | New `held_lines()`: each line of an approved text that holds a word, and each cell of a table row, stands word for word in what the agent said. `unshown()` takes it as a third way to pass its weak test, beside the file name and the title. Its docstring and the module docstring say so. Why: rerun 26, Codex turn X2, a false alarm. |
| `spike/gate/README.md` | The sentence on the check of #259 adds "or showed each line of the approved text". |
| `tests/spike/test_gate.py` | `test_rerun_26_x2_an_approval_passes_when_the_output_held_each_line_of_its_text`: an output with each line (a row as a sentence) passes; one with only some lines, or none, fails; naming the file still passes. |
| `docs/v2/HANDOFF.md` | Item 70. |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| `uvx --offline pytest tests/spike/test_gate.py -q -k rerun_26_x2` | Failed on the old code (record 0002), passes after (0003). Catches the false alarm coming back, and a check loose enough to pass an output with only some lines. Misses whether real agents' outputs hold the lines. |
| `uvx --offline pytest tests/spike/test_gate.py -q` | The 30 gate tests, the #259 test of rerun 24's W7 included: all pass. |
| `uvx --offline pytest -q` | The whole run: passes (330 collected, one runs only on Windows). |
| `python3 tools/check_glossary.py`, `python3 tools/check_budgets.py`, `python3 tools/lint_skills.py packs`, `python3 tools/validate_pack.py`, `python3 tools/sync_version.py --check` | All pass. |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

- Digest of each output file the change produced or moved: no output moved
- Validation, for a number: no number changed

## Self-review

| Principle | Verdict | Finding, with file and line |
|---|---|---|
| P3 Deterministic by default | PASS | none: the test is code, run through `evidence`; the edits were made by a script with single anchors. |
| P4 Prove it works | PASS | The test failed first and holds both sides: the false alarm passes, a partial output still fails. Rerun 26's X2 record was not kept, so X2 itself was not replayed: the test is shaped from its transcript. |
| P6 Smallest change | PASS | none: one helper of four lines with one caller (kept apart for its docstring, which says why rows go by cell), one changed condition, two docstrings, one README sentence; `guard` clean. |

review-mode: self-review

## Not checked

- Rerun 26 kept transcripts but no approval records, so turn X2 was not replayed; whether Codex's real output held each line of its Risk text is not known.
- A text made of a few short lines, such as "`number`: no.", can be held by chance by an output that never showed it. The exact test (the text stood in its artifact before the reply) is unchanged.
- No gate rerun: that comes after follow-up (c).

## Noticed but not touching

nothing
