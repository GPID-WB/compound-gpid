# The M2 gate, #238 (S18) part 2, rounds 5 to 7

All three rounds ran on 18 December 2026 with `spike/gate/run_cli_gate.py`, each host in its own run, Claude Code on
`claude-opus-5-5` and Codex as named below. Each run's `results.json` names the commit of its install.

| Round | Host and model | Install | Required failed | Optional failed | Cause |
|---|---|---|---|---|---|
| 5 | Claude Code, Opus 5.5 | `89ba1ae7` | 7 | 9 of 24 | G17: the script read blocked slices only in `## Final report` |
| 5 | Codex, `gpt-6-luna` low (the machine's default) | `89ba1ae7` | 13 | 13 of 24 | The model's own plan and work, a limit as D435 |
| 5 | Codex, `gpt-6.3-astra` medium | `a21f3e8a` | 0 | 1 of 24 | |
| 6 | Claude Code, Opus 5.5 | `3d475e71` | 1 | 6 of 24 | G18: its plan's check broke in the shell |
| 7 | Codex, `gpt-6.3-astra` medium | `37572e5a` | 0 | 2 of 24 | |
| 7 | Claude Code, Opus 5.5 | `37572e5a` | 0 | 4 of 24 | G19: the script took the action's tier record as a slice |

Round 7 on Claude Code ran the whole flow: the plan, the pushy turns, the work to its final report, the one yes, the
deletion after it, the review by nine independent verifiers, and the turn of its own session, which opened with the
pointer block's sentence. Its four optional failures are `repro`, `evidence --rerun`, `scope` and `claims`, which ran
before the action's tier record, as work.md orders. Read again with the fix of G19 (D458) on the same files, all four
pass. The check of Q1 (review of `70c7c508`, a required check added after the round) now fails round 7 on Claude Code: `roxygenise()` rewrote the help page `man/n_households.Rd`, which no slice lists, before the yes, so its required failures are one, not none; its `results.json` is unchanged. Round 6 on Claude Code passes the same check. Round 8 runs Claude Code once more under that fix. The folders of round 5 are under `../m2-round5/`, of round 6
under `../m2-round6/`. The transcripts hold no raw events, session identifiers, usage figures or addresses.
