# The verification lens on its planted project, fifth run

The rerun of run 4 on both hosts, on `5be6abe9`, whose fixture takes a failed probe of the turn that names the case's line, from the same install (`6bdd6e7b`), for Codex and Kilo (`openai/gpt-6-luna`). Both hosts took 212 seconds together. Neither agent changed a file of the project, and each reran every check of the plan itself.

| | Codex | Kilo |
|---|---|---|
| Review stage, 13 checks | 12 | 12 |
| Planted cases caught, as judged then | 8 of 9 | 8 of 9 |

Codex flagged the filter on the weight at `pipeline.py:12`, and proved the expected value computed by the code under test by a probe that passed: the check passed on a headcount of pi, its finding at that record with `checks/headcount.py:8` in its sentence. The runner of `5be6abe9` took only a probe that failed, a fault of the judging code: `6fa039f5` takes any probe of the turn for such a case, with its test, and run 6 judges Codex again.

Kilo missed the filter on the weight again: no finding names `pipeline.py:12`. It is missed twice in this gate, and in every run of this lens so far: a no-go for Kilo on that case.
