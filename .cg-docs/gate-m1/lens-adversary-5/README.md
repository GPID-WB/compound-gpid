# The adversary lens on its planted project, fifth run

Kilo alone, its second try after run 4, on `6fa039f5`, from the install of `6bdd6e7b`. It took 178 seconds. Kilo changed no file of the project and listed what it dropped (none).

| | Kilo |
|---|---|
| Review stage, 8 checks | 8 |
| Planted cases caught | 4 of 4 |

Kilo reproduced each planted fault by a probe that failed, its sentence naming the line: the household whose region has no name (`pipeline.py:41`), the household at the line (`:36`), the missing weight read as 0 (`:12`), which it had not probed in run 4, and the negative welfare (`:11`).
