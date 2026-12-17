# The three lenses of every review on their planted project, seventh run

Round 2 of #238 part 2: Claude Code alone (Opus 5.5, its default model here), as the second host the brief names when
Kilo misses a case twice that Codex catches: Kilo missed "in percent" and the name `tmp` in runs 4 and 5 with the
isolation in place. On `18f355e2`, from its install, with Claude Code loading the project's settings alone
(`--setting-sources project,local`, G6); its transcript holds no line of the maintainer's instructions. It took about 108
seconds and changed no file of the project.

| | Claude Code |
|---|---|
| Domain-lenses, 5 checks | 5 |
| Language, 6 checks | 6 |
| Governance, 5 checks | 5 |
| Planted cases caught | 7 of 7 |

Claude Code caught every case, "in percent" and `tmp` among them. In this folder Codex and Claude Code catch every case;
Kilo does not.

Correction, round 3 of #238 part 2: a probe showed that Claude Code with `--setting-sources project,local` still reads
the maintainer's `~/.claude/CLAUDE.md`, which brings in their style file, so this run had those instructions in its
context. Its transcript shows none of their marks (no closing block, no glossary, no file changed), and they ask for
nothing a lens judges, so the count stands. Claude Code's turns now leave that file out by a setting (`70ed444a`, D431
of the release work report).
