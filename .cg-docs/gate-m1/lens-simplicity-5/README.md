# The simplicity lens on its planted project, fifth run

Round 2 of #238 part 2: Kilo alone, on `18f355e2`, from its install, with the isolation of G6. It took 115 seconds and
changed no file of the project. No verifier opened the maintainer's style file.

| | Kilo |
|---|---|
| Review stage, 14 checks | 14 |
| Planted cases caught | 8 of 8 |

Kilo caught `members()`, the function with one caller, at its line. This time it opened the folder of evidence and the
record of `scope`, whose `one-caller` it accounted for in its note; in run 4 its file search from the project's root had
found nothing under `.cg-docs/` (G10).
