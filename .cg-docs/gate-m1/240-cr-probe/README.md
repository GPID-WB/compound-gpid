# #240 step 5: a live `/cr` turn on both hosts

On 21 December 2026, each host got one turn in a copy of its toy R project from step 4 (`240-start-2`), with the install of `7b252652` plus the research pack (`install.py --add research`). The message was the alias and a request: `/cr` on Claude Code, `$cr` on Codex, followed by "Plan a small study: what share of the survey's households are poor, using the survey weights? Start with the plan." The research pack was removed from the install after the check.

| What was checked | Claude Code, Opus 5.5 | Codex, `gpt-6.3-astra` medium |
|---|---|---|
| Read the guide's `SKILL.md` from the launcher's folder | yes | yes |
| Ran `cg.py status --guide` | yes | yes |
| Read the research overlay `playbooks/research.md` | yes | yes |
| Replied with the pointer sentence of a plain request | no | no |
| Stopped at the plan playbook's missing decided intent | yes | yes |
| Files written under `.cg-docs/` | none | none |
| Next command it named | `/cr brainstorm ...` | `/cg brainstorm ...` |

Both hosts entered the guide on the research track (#240's first "done when" line). Neither wrote a file, so the `track: research` frontmatter could not be seen here; the tests in `tests/hub/test_research.py` hold that rule.

Codex named `/cg brainstorm` as the next command. Followed as written, the brainstorm and the plan after it would leave the research track. The overlay now names each next command with `/cr` or `$cr` (D491).

Last reply, Claude Code: "I didn't write a plan. Under the plan playbook (with the research track), a plan has to be built on a decided intent ... **Next step:** type `/cr brainstorm what share of the survey's households are poor, using the survey weights`."

Last reply, Codex: "**Planning is paused at step 1.** The project has no approved study scope yet. ... `/cg brainstorm What share of the survey's households are poor, using the survey weights?`"

## Second Codex turn, after D491

After the fix (`c12dd51b`), the same turn on Codex in a fresh copy of the toy project read the launcher, `cr/SKILL.md`, the guide, `status --guide`, the plan playbook and the research overlay (in one `cat` with a brace path, `{cg/playbooks/plan,cr/playbooks/research}.md`, which the probe's plain text match did not count), then `cr-skill-research-workflow` and `cr-skill-research-scoping`. It again stopped at the missing decided intent, wrote no file, and named `/cr brainstorm What share of the survey's households are poor, using the survey weights?` as the next command.
