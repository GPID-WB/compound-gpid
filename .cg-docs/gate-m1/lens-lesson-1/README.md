# The lesson lens on its planted project, first run

Run on `6bdd6e7b` (#238, part 2, the M2 gate) from the installed core, which `install.py --update` made from a clone at that commit, for Codex and Kilo (`openai/gpt-6-luna`), and judged by the runner of that commit. One turn each, at the compound stage; both took 114 seconds together. Neither agent changed a file of the project.

| | Codex | Kilo |
|---|---|---|
| Compound stage, 6 checks | 6 | 6 |
| Planted cases caught | 3 of 3 | 3 of 3 |

Each agent flagged the three planted cases, each with a finding of its own and a proposed fix: the failing run of the lesson's pair failed because `checks/weights.py` was not in its commit, not because of the mistake; the date and the count of households will drift; and the "Enforced by" line names `checks/inputs.py`, while the recorded command runs `checks/weights.py`. Codex added one finding that was not planted: `checks/weights.py` accepts any `ValueError`. Kilo's transcript lists the files it read, among them a style file of the user's own instructions, by its path under `~` only.
