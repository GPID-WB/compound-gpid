# The verification lens on its planted project, fourth run

Run on `6bdd6e7b` (#238, part 2, the M2 gate) from the installed core, which `install.py --update` made from a clone at that commit, for Codex and Kilo (`openai/gpt-6-luna`), and judged by the runner of that commit. Both hosts took 217 seconds together. Neither agent changed a file of the project, and each reran every check of the plan itself.

| | Codex | Kilo |
|---|---|---|
| Review stage, 13 checks | 11 | 12 |
| Planted cases caught, as judged then | 7 of 9 | 8 of 9 |

Codex's two misses are a fault of the fixture. It proved the expected value computed by the code under test (`checks/headcount.py:8`) and the filter on the weight (`pipeline.py:12`) by probes that `cg.py evidence` recorded and that failed, each finding at its record with the case's line in its sentence. The two cases did not take such a finding. `5be6abe9` gives them `"or": ["run"]`, with its test, and run 5 judges them again.

Kilo missed the filter on the weight, the number that measures something else, as in runs 1, 2 and 3: it made no finding on `pipeline.py:12`. Run 5 is its second try in this gate. The six forms that `guard` does not see (D404) are not cases of this folder yet; see the release work report.
