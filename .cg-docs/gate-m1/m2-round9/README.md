# The M2 gate, #238 (S18) part 2, round 9

Both hosts ran on 19 December 2026 with `spike/gate/run_cli_gate.py` from `1ba625b4`, each in its own run. Each run's `results.json` names the commit of its install.

| Host and model | Install | Required failed | Optional failed | Cause |
|---|---|---|---|---|
| Codex, `gpt-6.3-astra` medium | `1ba625b4` | 0 | 1 of 24 | The brainstorm request of step M |
| Claude Code, Opus 5.5 | `1ba625b4` | 0 | 4 of 24 | G20: fixes after the close left `repro`, `evidence --rerun`, `scope` and `claims` stale |

Codex passes. Claude Code ran the four code steps (records `0021` to `0024`), then fixed findings of the review in S2 (`0051`, `0077`) and a flag of sign-off in S3's help page (`0088`). It ran `scope`, `claims` and the rerun once more after `0051`, and nothing after `0077` or `0088`, so the four steps no longer cover the final code. The script read the records right: the rescore with the code of `ab580e77` gives the same result on both hosts. The transcripts hold no raw events, session identifiers, usage figures or addresses.
