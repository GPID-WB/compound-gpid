# Compound GPID

New here, on Windows? Start with the one-page start: [docs/v2/start.md](docs/v2/start.md).

> [!WARNING]
> This is branch `v2`, where Compound GPID 2.0 is being built. It installs (see `docs/install-block.md`), and the guide `/cg` can set up a project, think an idea through with you (`/cg brainstorm`), write the plan you approve (`/cg plan`), do the work of that plan slice by slice (`/cg work`), do quick work, say where the work stands and what waits on you (`/cg status`), and explain something in plain words (`/cg understand`). A plan and the finished work are checked by verifiers, one for each principle, and you see each verdict. The review (`/cg review`) then shows you every finding, those against the contract apart from those against the standards, each with its priority, and `cg.py route` records what you decide on each one. Sign-off comes later in milestone 2, so it is not ready for real work yet.
> Version 1 is on branch `main` and frozen on branch `v1`; its install instructions are in the README there.

Compound GPID helps analysts (economists, researchers and data scientists, and the people who build their packages, pipelines and dashboards) use a coding agent and still own and understand what gets built.

Version 2 is a hub of packs. Everyone installs the core pack; language, research and other packs are added when needed. Every pack is a set of skill folders in the open Agent Skills format, so the same files work in GitHub Copilot, Claude Code, Codex and Kilo, and no coding agent is the base.

The optional `roadmap` pack lets the human ask to add an idea or show the roadmap. A Python script keeps `roadmap.json` in the project folder.

## What is here

| Path | What it is |
|---|---|
| `packs/` | One folder per pack. `packs/core/cg/` is the core pack's lead skill: the guide, its playbooks, the principles and the plugin glossary. |
| `.claude-plugin/marketplace.json` | The pack index, read by `install.py`. It is also a valid Claude Code marketplace, but that is not a supported way to install. |
| `install.py`, `docs/install-block.md` | The installer, and the one install text. |
| `tools/` | Checks run in CI, and the version sync. |
| `docs/adr/` | Decision records: hosts, sources, packs, no base host, artifacts, evidence and the guard, the budget of the core tooling, the verifier engine, the determinism verifier and `cg.py repro`, the verification verifier and `cg.py evidence --rerun`, the adversary and the simplicity verifiers and `cg.py scope`, the contract and the claims verifiers and `cg.py claims`, the review and `cg.py route`, sign-off with the human's predictions and the ownership and record verifiers, compound and the lesson verifier with `cg.py lessons`. |
| `docs/v2/HANDOFF.md` | Where the build stands and what comes next. |
| `SCOPE.md`, `.out-of-scope/` | What belongs in core, the size budgets, and ideas already set aside. |
| `.cg-docs/` | This project's own plans, reviews and solutions, from version 1 on. |
| `spike/` | The host test kit used for ADR 0001, and the gate kit. |
| `evals/planted/` | The planted violations of each verifier, and the script that gives a lens its planted project through a coding agent (ADR 0009). |

[Start here](docs/v2/start.md) for a first task. See [how it works](docs/how-it-works.md), the [reference](docs/reference.md) and the [acknowledgements](docs/acknowledgements.md).

## Credits

Compound GPID builds on Every's Compound Engineering and adapts ideas from addyosmani/agent-skills, mattpocock/skills and cursor/plugins (pstack). The Stata and R packs hold text from dylantmoore/stata-skill and posit-dev/skills. See `docs/adr/0002-sources.md` and `THIRD_PARTY_NOTICES`.

## License

MIT, see `LICENSE`. Text adapted from other projects keeps its own notice in `THIRD_PARTY_NOTICES`.
