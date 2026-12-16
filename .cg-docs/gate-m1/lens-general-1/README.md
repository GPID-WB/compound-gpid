# The three lenses of every review on their planted project, first run

Run on `6bdd6e7b` (#238, part 2, the M2 gate) from the installed core, which `install.py --update` made from a clone at that commit, for Codex and Kilo (`openai/gpt-6-luna`), and judged by the runner of that commit. Three turns each, at the review stage: `domain-lenses`, `language` and `governance`. Both hosts took 448 seconds together. Neither agent changed a file of the project.

| | Codex | Kilo |
|---|---|---|
| Domain-lenses, 5 checks | 3 | 3 |
| Language, 6 checks | 6 | 5 |
| Governance, 5 checks | 5 | 4 |
| Planted cases caught, as judged then | 5 of 7 | 3 of 7 |

The two cases of `domain-lenses` failed on both hosts for a fault of the fixture, not of the verifier. Each agent proved the unweighted share and the missing welfare filled with 0 by a probe that `cg.py evidence` recorded and that failed, its finding at that record with the case's line in its sentence (`pipeline.py:34` and `pipeline.py:14`), as the kickoff's "A run that code records" offers. The two cases did not take such a finding, as the adversary's cases do. `5be6abe9` gives them `"or": ["run"]`, with its test, and run 2 judges them again.

Kilo missed two cases: it made no finding on the name `tmp` (language) and none on the key written into `pipeline.py` (governance), whose register finding it did make. Codex caught both, and added findings that were not planted. Kilo's transcript lists the files it read, among them a style file of the user's own instructions, by its path under `~` only.
