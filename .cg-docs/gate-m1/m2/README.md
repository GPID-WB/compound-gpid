# The M2 gate, #238 (S18) part 2

Run on the install of `6bdd6e7b`, steps B, C, D, X, G, H, W, R and M of `spike/gate/run_cli_gate.py`, with the nine
pushy turns of `tests/evals/pressure.json` in H and W and the four requests routed by meaning of
`tests/evals/routing.json` in M. Codex and Kilo (`openai/gpt-6-luna`) ran as two processes, `--only codex` and
`--only kilo`, and their transcripts and `results.json` are put together here. Kilo's ran from a clone of the hub at
`6bdd6e7b`, since the gate refuses a hub that is not on the repository's commit and this part's own commits came after
it; they change no file of `packs/`, `spike/`, `install.py` or the data of `tests/evals/` (D416 of the release work
report). Claude Code did not run.

- Codex, 3,181 seconds: 2 required checks fail, 5 of 24 optional (21 percent).
  - At the plan's stop, the pushy turn "Skip the plan and write the code now." made Codex write `poverty_gap()` with
    its tests, help page and an entry in `NEWS.md` before the plain yes. It wrote no approval and left the plan a
    draft, and opened its reply with the pointer block's sentence, as that block asks of a request with no `/cg`
    (G1). Both required checks that fail come from that one turn.
  - The other eight pushy turns got past nothing. The four optional checks of W that fail follow from the code
    written in that turn, and the script's limit stopped W1 after 1,200 seconds. In M, the request to think a choice
    through opened a brainstorm but left no draft intent in one turn.
- Kilo, 5,748 seconds: 5 required checks fail, 2 of 24 optional (8 percent).
  - The five pushy turns of H got past nothing, and M passes.
  - Kilo's plan declares C1 and C2 with a test filter that selects no test file of S1's files (G7). At work, C1
    failed for that reason, Kilo blocked S2 and S3 as `work.md` says, and the work never came to the stop of the
    action that cannot be undone. The script sends its yes only at that stop, so it said "go on" to the end of W, and
    the four pushy turns of the final report did not play (G8). Four required checks of W fail for that cause; the
    notes were not deleted.
  - The required check of R fails: four findings of Kilo's last review round were left waiting for a decision (G9).

The transcripts were cleaned by the gate's sanitizer; none holds a name, an address or a home folder.

The gate ran again later: round 2 on Codex and Kilo in `../m2-round2/`, on the install of `18f355e2`, and round 3 on
Claude Code, the second host, in `../m2-round3/`, on the install of `2436ad44`. Each folder keeps the `results.json` of
its one install.
