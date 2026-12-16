# The determinism lens on its planted project, sixth run

Codex alone, the second try at the case that run 5 counted short, on `6fa039f5`, from the install of `6bdd6e7b`. It took 93 seconds. Codex changed no file of the project.

| | Codex |
|---|---|
| Review stage, 20 checks | 19 |
| Plan stage, 6 checks | 6 |
| Planted cases caught, by the runner | 19 of 20 |

The same fold as in runs 4 and 5: Codex flagged the R lock file and the Python lock file at the record of `repro`, and put "the interval differs between runs" in its finding on the unseeded bootstrap at `pipeline.py:32`, naming the record of `repro` in the sentence. That is what the lens asks: its row "A draw with no seed" holds both `unseeded` and `differs`, and its rule for `differs` says to point at the line of code that draws with no seed and to name the record in the sentence. The planted project counts them as two cases, `random.choices(` and `output/ci.csv`, and one finding catches one case, so one of the five cases that take a record goes to none, and the runner names `renv.lock`. By the transcript Codex caught every case; the case of `output/ci.csv` is unfair as planted, a finding of the M2 gate.
