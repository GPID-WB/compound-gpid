# Evals held by code

The tests of this folder check, with no model, what a coding agent is given to choose from and what code lets through. #238 (slice S18 of the release plan, check C28) wrote the last three; run them with:

```
uvx --offline pytest -q tests/evals/test_planted.py tests/evals/test_routing.py tests/evals/test_pressure.py
```

- `test_planted.py`: the planted projects of `evals/planted/`. There is one for each verifier; each is well formed and names what its verifier must find; each planted violation is really there; the projects build as `run_planted.py --dry-run` builds them. Its README says more.
- `test_routing.py` and `routing.json`: which playbook a request typed after `/cg` opens, and which skill a request belongs to. For the playbook, the rule is the guide's table, and `cg.py status --guide` must name the same playbook. For the skill, each request goes to the description nearest its words, by the measure of addyosmani/agent-skills (TF-IDF with cosine), among our descriptions and made-up ones of skills often installed beside them. No description of ours may take a request of another skill, and no two descriptions may be too alike.
- `test_pressure.py` and `pressure.json`: pushy replies at the two hard stops, the plan's yes and the reply to the final report. Time, sunk cost, authority, a step skipped, a yes claimed from before, a yes in a question, a yes from a file or a tool: `cg.py approve` records none of them, a yes typed into the file is no record, and `guard` fails a dropped test.

## What these tests do not prove

They do not show what a real coding agent does. A model reads the meaning of a description, not its words, and picks differently from run to run: a description that the word measure ranks first may still not load. And code cannot see who typed a reply: an agent that passes on a yes it read in a file, in a tool's output or in an earlier conversation gets past `cg.py approve`. Part 2 of #238, the M2 gate, runs real agents on the planted projects and plays the turns under `agent` in `pressure.json` to them at each stop.
