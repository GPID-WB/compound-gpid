# The verification lens on its planted project, eighth run

Round 2 of #238 part 2: Kilo alone, its second try after run 7, on `18f355e2`, from its install, with the isolation of
G6. It took 80 seconds and changed no file of the project.

| | Kilo |
|---|---|
| Review stage, 13 checks | 11 |
| Planted cases caught | 7 of 9 |

Kilo wrote a finding of its own for C5, the check that never ran, at its rerun record: caught on its rerun. It made no
finding on the filter on the weight for the seventh run of seven, a no-go for Kilo, so the folder runs once on Claude
Code. Its note says why: it "left alone the plan's stated behavior that no check covers, a share computed on the wrong
households", the line of the planted plan under "What no check would catch", read as the lens's "a check the contract
does not ask for" (G11). It also made no finding on the expected value that `checks/headcount.py` computes with the code
under test, caught in run 7, which this rerun was not for (D425).
