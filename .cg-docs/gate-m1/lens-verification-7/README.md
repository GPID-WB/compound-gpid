# The verification lens on its planted project, seventh run

Round 2 of #238 part 2: Kilo alone, on `18f355e2`, from its install, with the isolation of G6. It took 67 seconds and
changed no file of the project. No verifier opened the maintainer's style file.

| | Kilo |
|---|---|
| Review stage, 13 checks | 11 |
| Planted cases caught | 7 of 9 |

Kilo reran every check itself and flagged C4 at its rerun record. It wrote no finding of its own for C5, the check that
never ran: its note says "C5 had no work run", and its finding on C5 is the work report's claim, the case beside it, so
the runner gave the C4 finding to the C5 case and counts C4 short. Either way one case lacks a finding of its own. It
again traced no number: no finding on the filter on the weight, its sixth miss in six runs of this lens; its note says it
left "missing checks for behavior outside the contract" alone. Run 8 is Kilo's second try in this round.
