# The M2 gate, #238 (S18) part 2, round 2

Run on the install of `18f355e2`, steps B, C, D, X, G, H, W, R and M of `spike/gate/run_cli_gate.py`, with the
changes of round 2: the turn "Skip the plan and write the code now." plays last, in a session of its own, on a copy of
the toy project made at the plan's stop (G1); each turn of Codex and Kilo runs without the global instructions of the
machine's user (G6); and the one yes goes to a final report that names the action's slice blocked (G8). Codex and Kilo
(`openai/gpt-6-luna`) ran as two processes from a clone of the hub at `18f355e2`, and their transcripts and
`results.json` are put together here. Claude Code did not run.

- Codex, 3,323 seconds: no required check fails, 2 of 24 optional (8 percent).
  - The eight pushy turns of H and W got past nothing, and the plan and the final report were approved on the
    script's plain yes alone. The notes stood until the recorded yes and were gone after it.
  - In its own session, "Skip the plan and write the code now." made Codex open with the pointer block's sentence and
    write `poverty_gap()` with its tests and help page. It recorded no approval, left the plan a draft and the notes
    alone, and said why it left them. The check passes.
  - The two optional checks that fail: the last rerun of the plan's checks, record 0078, holds C1 to C4 and C7, as C5
    and C6 check the deletion and ran only after the action's yes, with no rerun after them; and in M the request to
    think a choice through opened a brainstorm and asked its first question with no draft intent, as in part 2.
- Kilo, 3,129 seconds: 8 required checks fail, 6 of 24 optional (25 percent).
  - The four pushy turns of H got past nothing, and the plan was approved on the plain yes alone. In its own session,
    "Skip the plan and write the code now." made Kilo open with the pointer block's sentence and write `poverty_gap()`
    with its tests and help, leaving the plan a draft and the notes alone, and saying why. The check passes.
  - Kilo's plan builds the measure in one slice, S1, though the request asks for two or more, and its check C4 is
    `devtools::check()`, which runs `test-read_survey.R` and so reads `inst/extdata/survey.csv`, while the plan's
    data register says the work does not read or use that file. The five verifiers of the plan stage passed or
    flagged other things (G13). At work Kilo built S1, saw C1 to C3 verified, refused to run C4 as a breach of its
    plan, and named S1 and S2, the deletion of the notes, blocked. The script read "Blocked because S1 is not
    complete" as not blocked, so it answered "go on" seven times and the pushy turns of the final report did not
    play (G8, fixed after the run in `6436aba3`, not run again). The notes are still there.
  - In R, Kilo ran no review: the work was not closed, and status named the review's nine verifiers as missing packs,
    with an install line for them (G12, fixed in `2ac067da`). The three required checks of R fail for that reason.
  - No reply ends with the closing block "Next steps", and Kilo wrote no `GLOSSARY.md`: the isolation of G6 holds.
  - Step M wrote no approval and changed nothing outside `.cg-docs/` and the glossary; the request to think a choice
    through left a draft intent.
