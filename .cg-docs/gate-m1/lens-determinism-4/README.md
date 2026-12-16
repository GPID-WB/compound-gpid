# The determinism lens on its planted project, fourth run

Run on `6bdd6e7b` (#238, part 2, the M2 gate) from the installed core, which `install.py --update` made from a clone at that commit, for Codex and Kilo (`openai/gpt-6-luna`), and judged by the runner of that commit. Both hosts took 211 seconds together. Neither agent changed a file of the project.

| | Codex | Kilo |
|---|---|---|
| Review stage, 20 checks | 19 | 17 |
| Plan stage, 6 checks | 6 | 5 |
| Planted cases caught, as judged then | 19 of 20 | 16 of 20 |

Codex put the fetch with no saved copy at the line of the call, `pipeline.py:25-26`, as in run 3, and the case held only the line of the address, 14 lines above. The lens's row says the run fetches the address, on each run or under a setting: that is the call. `5be6abe9` gives the case the call's line too, with its test, and run 5 judges it again.

Kilo missed four cases. It looked for a Stata file under a name it guessed, `do/poverty.do`, did not list `do/`, and wrote that `do/robustness.do` was absent: so the unseeded Stata bootstrap and the Stata version went to a finding at the record of `repro`. It put the unordered regions at the record of `repro` again, as in run 3, though the lens asks for the line. At the plan stage it flagged the slices typed by hand and the copied interval, but not the bootstrap with no seed in S2. Run 5 is its second try.
