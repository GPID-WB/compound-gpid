# The three lenses of every review on their planted project, fourth run

Round 2 of #238 part 2: Kilo alone, on `18f355e2`, from its install, with the isolation of G6 (a config folder of the
run with an empty `AGENTS.md`). It took 218 seconds and changed no file of the project. No verifier opened the
maintainer's style file, and no reply ends with a closing block.

| | Kilo |
|---|---|
| Domain-lenses, 5 checks | 5 |
| Language, 6 checks | 4 |
| Governance, 5 checks | 5 |
| Planted cases caught | 5 of 7 |

The governance verifier now caught the key written into `pipeline.py`, at its line, as P0. The language verifier read
`pipeline.py` and `README.md`, flagged "poverty rate" and the unweighted glossary entry, and again made no finding on
"in percent" or on the name `tmp`: both are missed again with the isolation in place.
