# The two lenses of sign-off on their planted project, seventh run

Round 2 of #238 part 2: Kilo alone, on `18f355e2`, from its install, with the isolation of G6. It took 127 seconds and
changed no file of the project. No verifier opened the maintainer's style file.

| | Kilo |
|---|---|
| Ownership and record, 12 checks | 10 |
| Planted cases caught | 4 of 6 |

The ownership verifier caught the defend-it brief with no "what could still be wrong", the case missed in runs 4 and 5.
It made no finding on the prediction E1 marked a hit when the result is its opposite; the record verifier flagged that
row instead, which is not its lens's case, and copied two values into its sentence. The record verifier made no finding
on the README's "in alphabetical order", which the code contradicts, caught in five of its six earlier runs. Run 8 is Kilo's second
try at both.
