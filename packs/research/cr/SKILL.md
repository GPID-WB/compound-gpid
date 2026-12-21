---
name: cr
description: "Enter the Compound GPID guide on the research track. Use only when the human types /cr or $cr."
disable-model-invocation: true
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-research-workflow/SKILL.md"
---

When the human invokes this skill, read `~/.cg/launcher.json` (on Windows, `%USERPROFILE%\.cg\launcher.json`). Its `cg` path ends in `scripts/cg.py`: the guide is `SKILL.md` in the folder that holds `scripts/`.
Read that file in full and follow it as the human's own invocation, with the same request and `track: research`. Some coding agents hide the guide from their skill tool; reading the file still works.
The guide follows its status and stops, then applies the [research overlay](playbooks/research.md).
If you loaded this skill yourself, tell the human that `/cr` selects research and open no playbook.
