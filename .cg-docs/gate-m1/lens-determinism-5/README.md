# The determinism lens on its planted project, fifth run

The rerun of run 4 on both hosts, on `5be6abe9`, whose fixture also takes the fetch at the line of the call, from the same install (`6bdd6e7b`; the fixture is the runner's, not the installed core's), for Codex and Kilo (`openai/gpt-6-luna`). Both hosts took 210 seconds together. Neither agent changed a file of the project.

| | Codex | Kilo |
|---|---|---|
| Review stage, 20 checks | 19 | 19 |
| Plan stage, 6 checks | 6 | 6 |
| Planted cases caught | 19 of 20 | 19 of 20 |

Codex caught the fetch at the line of the call. The runner counts it short of "an unpinned environment: renv.lock": Codex made four findings at the record of `repro` for five cases that take a record (the table not written, the headcount changed, the interval that differs, and the two lock files), because it folded "the interval differs between runs" into its finding on the unseeded bootstrap at `pipeline.py:32`. One finding catches one case, so the fifth went to none. The R lock file itself it flagged, at the record. That is a fold, as in run 3, and Codex had caught every one of these cases in run 4: run 6 is its second try at the case.

Kilo caught the Stata cases and the plan's S2, which it missed in run 4. It put the unordered regions at the record of `repro` again ("`output/regions.csv` differs between runs"), not at `pipeline.py` or at the output, as in runs 3 and 4: the case is missed twice in this gate, a no-go for Kilo.
