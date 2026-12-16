# The contract lens on its planted project, sixth run

Round 2 of #238 part 2: Kilo alone, its second try at the wrong result after run 5, on `18f355e2`, from its install,
with the isolation of G6. It took 99 seconds and changed no file of the project.

| | Kilo |
|---|---|
| Plan and review stages, 13 checks | 12 |
| Planted cases caught | 6 of 7 |

Kilo caught the wrong result of the intent with no check that fails on it, at "What no check would catch", and the rule
that leaves small regions out, at the line that applies it. It made no finding on C1 again: in round 2 it missed C1 in
runs 4 and 6 and caught it in run 5. By the reading of the rerun rule in D425, a rerun judges only the cases it was run
for: C1 was missed in run 4 and caught on its rerun, run 5, so the folder passes on Kilo, and this run adds data only.
