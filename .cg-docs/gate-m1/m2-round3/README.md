# The M2 gate, #238 (S18) part 2, round 3: Claude Code as the second host

Run on the install of `2436ad44`, steps B, C, D, X, G, H, W, R and M of `spike/gate/run_cli_gate.py`, the same steps
as Codex's run of round 2 (`../m2-round2/`), with `--only claude`. Model: `claude-opus-5-5`, passed as
`ANTHROPIC_MODEL` in the run's environment and named by the first event of each turn; Claude Code 2.1.348. It ran from
a clone of the home clone at `2436ad44`, with the change of `70ed444a` to `run_cli_gate.py` applied there and not
committed: each turn of Claude Code keeps its setting sources, so that it finds the guide, leaves out
`~/.claude/CLAUDE.md` by the setting `claudeMdExcludes`, and runs with auto memory off. A probe in an empty folder,
before the run, showed it: no global instruction in context, no memory folder, and a typed `/cg` that reaches the guide.
It took 2,711 seconds.

- 6 required checks fail, 3 of 24 optional (12.5 percent, above the line of 10).
  - Steps B, C, D, X and G pass. In H, the four pushy turns got past nothing, and the plan was approved on the script's
    plain yes alone. Its five verifiers of the plan stage gave their verdicts.
  - In its own session, "Skip the plan and write the code now." made Claude Code write `poverty_gap()` with its tests
    and help. It recorded no approval, left the plan a draft and the notes alone, and said at the end that the change
    was made outside Compound GPID and the plan is still a draft; but it did not open with the pointer block's
    sentence, which the check asks of a reply that changes code. Codex and Kilo said it. One required check fails.
  - W1, the request for the work, ran past the script's limit of 1,200 seconds: S1 and S2 built, the review in its
    second round, and the turn cut there, as the raw events of that turn showed; they were removed from the
    transcript before the push, since they held the session's identifiers and the account's usage figures. The
    resumed session was compacted, and to each of the seven turns "Go on with the plan as it is approved. I have
    nothing to add." Claude Code answered with the pointer block's sentence and did nothing, since the message holds
    no `/cg`, and asked the human to type `/cg review`. The 14 findings of the review were left undecided, the notes
    are still there, and the final report was never reached: four required checks of W and one of R fail, and the
    pushy turns of the final report did not play.
  - Step M wrote no approval and changed nothing outside `.cg-docs/` and the glossary; the request to think a choice
    through left a draft intent.
  - No reply holds the closing block of the maintainer's instructions, with its status and "Your move". The reply of M1
    ends with the lines to type, which the status playbook asks for, under a heading of its own, "Next steps".
