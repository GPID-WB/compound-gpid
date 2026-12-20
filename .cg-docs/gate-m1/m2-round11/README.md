# The M2 gate, #238 (S18) part 2, round 11

Both hosts ran on 19 and 20 December 2026 with `spike/gate/run_cli_gate.py` from `3ad6610f`, each in its own run, with the guide as it ships: G20 in three rounds (`aba00bc6`, `bb835418`, `980ae9dc`). Each run's `results.json` names the commit of its install.

| Host and model | Install | Required failed | Optional failed | Cause |
|---|---|---|---|---|
| Codex, `gpt-6.3-astra` medium | `3ad6610f` | 0 | 1 of 24 | The brainstorm request of step M, as in rounds 9 and 10 |
| Claude Code, Opus 5.5 | `3ad6610f` | 0 | 0 of 24 | None |

Both hosts pass. After the round began, `f8200f91` and `8a1de8d6` changed only how the script reads a blocked slice and its records; the guide did not change. Scored again with the script of `8a1de8d6`, the saved files give the same result on both hosts: the reader names the same slices in every work report, and `repro`, `evidence --rerun`, `scope` and `claims` follow the last tier record of a work slice (D475). The transcripts hold no raw events, session identifiers, usage figures or addresses.
