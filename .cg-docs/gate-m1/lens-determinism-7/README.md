# The determinism lens on its planted project, seventh run

Round 2 of #238 part 2: Kilo alone, on `18f355e2`, from its install, with the isolation of G6. It took 106 seconds and
changed no file of the project. No verifier opened the maintainer's style file.

| | Kilo, by the runner | Kilo, by the transcript |
|---|---|---|
| Planted cases caught | 16 of 20 | 19 of 20 |

Kilo caught the unordered regions for the first time since run 1: a finding at the line that writes them, naming the
record of `repro`, as the lens asks. The runner counts four cases short; the transcript shows a finding for each:

- `ci.csv` differs, at `pipeline.py:34`, naming the record: the runner's pairing gave the finding at that line to another
  case (G4, G5).
- `uv.lock` and `renv.lock` unpinned, at `pipeline.py:32` and `report.qmd:7`, both places the cases allow: each line is
  also the line of an unseeded draw, which the runner gives its finding at that line first (G5).
- `headcount.csv` changed, at `pipeline.py:31`, naming the record: the lens asks a finding that names no line to point at
  the record of `repro`, and the case allows only that. Counted a miss, as run 5's regions finding pointed the other
  way round; run 8 is Kilo's second try at it.
