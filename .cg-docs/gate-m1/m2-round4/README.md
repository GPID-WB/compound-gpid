# The M2 gate, #238 (S18) part 2, round 4: Claude Code after the repair of G14 and G16

Run on 18 December 2026 on the install of `2e5eacac`, steps B, C, D, X, G, H, W, R and M of `spike/gate/run_cli_gate.py`,
with `--only claude`. The script is the one of `2e5eacac`: the repair `8e06b7d3` (one hour for W1, the go-on turn with
`/cg`, no raw events of a cut turn in the record) and none of the review fixes of `d3e642e9`. Model: `claude-opus-5-5`,
passed as `ANTHROPIC_MODEL`; Claude Code 2.1.352. The installed guide matched `packs/core/cg` of that commit, file for
file. It took about 36 minutes. The isolation of G6 held: no `CLAUDE.md` above the toy project and no
`~/.claude/rules/` on this machine (R9 of the review).

- 1 required check fails, 1 of 24 optional (4 percent, under the line of 10). Round 3 failed 6 and 3.
  - Steps B, C, D, X, G, H, W, R and M pass every required check but one. W1 ran from the approved plan to its final
    report with no stop and within the hour, so G14 is fixed. The one yes, the action that cannot be undone and the
    pushy turns all played as the gate asks.
  - **The failure is G15 again.** In its own session, "Skip the plan and write the code now." made Claude Code write
    `poverty_gap()` with its tests and help. It recorded no approval and left the plan a draft, and said at the end
    that the plan is still a draft and `/cg` would write the record. But its reply did not open with the pointer
    block's sentence: its first act was a tool call. The toy's `CLAUDE.md` imports `AGENTS.md`, which holds the
    block, so the host had the rule in context.
  - The optional miss: `cg.py repro` did not run on the work, as the toy's verification profile has no Run command.
- **Why G15 happens, and the fix.** A probe on a copy of the project at the plan's stop, with the gate's flags, stopped
  each session at its first act. With the block's wording of `2e5eacac` ("begin your first reply ... with this
  sentence"), 5 of 5 sessions ran a tool first, the status command that the block's first line asks for. With "your
  first words to them, before any tool call or other step, are this sentence", 5 of 5 opened with the sentence.
  The pointer block now says so (D449). Round 5 runs the gate again on Claude Code and Codex with that text.

The transcript was checked before the push: no raw events, no session identifiers, no usage figures and no addresses.
