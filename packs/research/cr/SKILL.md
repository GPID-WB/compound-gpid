---
name: cr
description: "Enter the Compound GPID guide on the research track. Use only when the human types /cr or $cr."
disable-model-invocation: true
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-research-workflow/SKILL.md"
---

When the human invokes this skill, load the installed `cg` guide by name.
Enter it as a human invocation of `/cg`, with the same request and `track: research`.
Follow its status and stops. Apply the [research overlay](playbooks/research.md) alongside the selected playbook.
If you loaded this skill yourself, tell the human that `/cr` selects research and open no playbook.
