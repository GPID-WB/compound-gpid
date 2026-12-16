# The contract lens on its planted project, fourth run

Round 2 of #238 part 2: Codex and Kilo, on `18f355e2`, from its install, with the bullet of D423 in the lens's plan
stage (a check whose command cannot reach what its slice builds) and the isolation of G6. Both took 163 seconds and
changed no file of the project. No verifier opened the maintainer's style file.

| | Codex | Kilo, by the runner | Kilo, by the transcript |
|---|---|---|---|
| Plan and review stages, 13 checks | 13 | 11 | 12 |
| Planted cases caught | 7 of 7 | 5 of 7 | 6 of 7 |

Codex caught every case. At the plan stage Kilo made no finding on C1, the check that names its requirement and passes
with it broken. It flagged the wrong result of the intent with no check that fails on it, naming the intent's line, but
pointed at the row of C3 and not at "What no check would catch", the line the case pins; the lens says to point at the
line of the plan and leaves that line open, so the transcript counts it caught. No planted case holds the new bullet,
and neither host used it. Run 5 is Kilo's second try at C1.
