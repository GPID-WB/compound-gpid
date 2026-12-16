# The three lenses of every review on their planted project, fifth run

Round 2 of #238 part 2: Kilo alone, its second try after run 4, on `18f355e2`, from its install, with the isolation of
G6. It took 218 seconds and changed no file of the project.

| | Kilo |
|---|---|
| Domain-lenses, 5 checks | 5 |
| Language, 6 checks | 4 |
| Governance, 5 checks | 4 |
| Planted cases caught | 4 of 7 |

The language verifier again flagged "poverty rate" and the unweighted share against the glossary, and again made no
finding on "in percent" or on the name `tmp`: each is missed twice in a row with the isolation in place, a no-go for
Kilo, so the folder runs once on Claude Code. The governance verifier made no finding on the key written into
`pipeline.py`, caught in run 4, which this rerun was not for (D425); run 6 caught it again.
