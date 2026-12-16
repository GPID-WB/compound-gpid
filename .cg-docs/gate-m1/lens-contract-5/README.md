# The contract lens on its planted project, fifth run

Round 2 of #238 part 2: Kilo alone, its second try at C1 after run 4, on `18f355e2`, from its install, with the
isolation of G6. It took 95 seconds and changed no file of the project.

| | Kilo, by the runner | Kilo, by the transcript |
|---|---|---|
| Plan and review stages, 13 checks | 11 | 12 |
| Planted cases caught | 5 of 7 | 6 of 7 |

At the plan stage Kilo caught C1, which passes with its requirement broken, in one finding at the rows of C1 to C3 that
also says no check catches the wrong result the intent names: that case has no finding of its own, a miss. At the review
stage it flagged the rule that leaves small regions out at `pipeline.py:6`, where the constant and its comment state the
rule, and not at line 35, which applies it: the lens asks for "the line of code where the work leaves the contract", and
the value is that line, so the transcript counts it caught. This run was C1's rerun, and C1 is caught (D425); run 6 adds data.
