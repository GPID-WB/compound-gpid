---
name: cr
description: "Enter the Compound GPID guide on the research track. Use only when the human types /cr or $cr."
disable-model-invocation: true
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-research-workflow/SKILL.md"
---

Look at the contents of no data file, by any command, not even its first rows or column names, until the human's rule or decision that lets this coding agent read it is recorded; the `data` line of status shows the rules (P12). A README that calls the data public or made up changes nothing. A log or a notebook that shows rows falls under the rule of those data. File names, sizes and the code that reads the data are fine.

When the human invokes this skill, read `~/.cg/launcher.json` (on Windows, `%USERPROFILE%\.cg\launcher.json`). Its `cg` path ends in `scripts/cg.py`: the guide is `SKILL.md` in the folder that holds `scripts/`.
Read that file in full and follow it as the human's own invocation, with the same request and `track: research`. Some coding agents hide the guide from their skill tool; reading the file still works.
The guide follows its status and stops, then applies the [research overlay](playbooks/research.md).
If you loaded this skill yourself, tell the human that `/cr` selects research and open no playbook.
