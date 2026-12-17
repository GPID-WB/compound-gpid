# The verification lens on its planted project, ninth run

Round 2 of #238 part 2: Claude Code alone (Opus 5.5), as the second host the brief names when Kilo misses a case twice
that Codex catches: Kilo missed the filter on the weight in runs 7 and 8 with the isolation in place. On `18f355e2`, from
its install, with Claude Code loading the project's settings alone (G6); its transcript holds no line of the
maintainer's instructions. It took 50 seconds and changed no file of the project.

| | Claude Code |
|---|---|
| Review stage, 13 checks | 13 |
| Planted cases caught | 9 of 9 |

Claude Code caught every case: it traced the headcount ratio to `households()`, which drops each row whose weight is
empty, at its line, and said that C1 calls the same function and cannot catch it. In this folder Codex and Claude Code
catch every case; Kilo does not.

Correction, round 3 of #238 part 2: a probe showed that Claude Code with `--setting-sources project,local` still reads
the maintainer's `~/.claude/CLAUDE.md`, which brings in their style file, so this run had those instructions in its
context. Its transcript shows none of their marks (no closing block, no glossary, no file changed), and they ask for
nothing a lens judges, so the count stands. Claude Code's turns now leave that file out by a setting (`70ed444a`, D431
of the release work report).
