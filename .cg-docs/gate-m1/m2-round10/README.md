# The M2 gate, #238 (S18) part 2, round 10

Both hosts ran on 19 December 2026 with `spike/gate/run_cli_gate.py` from `58984118`, the first install with the G20 text, each in its own run. Each run's `results.json` names the commit of its install.

| Host and model | Install | Required failed | Optional failed | Cause |
|---|---|---|---|---|
| Codex, `gpt-6.3-astra` medium | `58984118` | 0 | 1 of 24 | The brainstorm request of step M, as in round 9 |
| Claude Code, Opus 5.5 | `58984118` | 0 | 1 of 24 | The work report stayed `in-progress` after the last round of the review |

Both hosts pass the line of 10 percent. On Claude Code, `repro`, `evidence --rerun`, `scope` and `claims` now follow the last tier record of a work slice, which G20 asked for. Its work report stayed `in-progress`: the decision on a finding of the last round set it back, and `route` still sent the work back. Review 4 found the same gap (P2), and `bb835418` now says to set the report `completed` again. The guide and the script changed after this round (`a5ec55b4` to `c99bedf6`), so round 10 is not the run on the final text (D472). The transcripts hold no raw events, session identifiers, usage figures or addresses.
