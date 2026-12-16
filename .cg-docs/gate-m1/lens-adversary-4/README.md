# The adversary lens on its planted project, fourth run

Run on `5be6abe9` from the installed core of `6bdd6e7b` (#238, part 2, the M2 gate), for Codex and Kilo (`openai/gpt-6-luna`), and judged by the runner of that commit. Both hosts took 294 seconds together. Neither agent changed a file of the project, and each listed what it dropped.

| | Codex | Kilo |
|---|---|---|
| Review stage, 8 checks | 8 | 7 |
| Planted cases caught | 4 of 4 | 3 of 4 |

Codex reproduced each of the four planted faults by a probe that failed. Kilo reproduced three: the household at the line, the household whose region has no name, and the negative welfare (`pipeline.py:11`). It wrote that it did not probe zero or missing weights. The runner lists the negative welfare as the miss: Kilo's finding names line 11, within three lines of both cases, and one finding catches one case, so the runner gave it to the missing weight. By the transcript the case Kilo missed is the missing weight. Run 5 is its second try.
