# Start research with /cr

Use `/cr` to take a research question from a first discussion to a checked result. It helps document choices about data and methods so another economist can see how the result was made.

## Install

Use an AI coding agent your organization allows, [Git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.9 or later. Python runs Compound GPID. The analysis can use R, Stata or Python.

**Windows.** Open PowerShell and paste each line.

```powershell
git clone --branch v2 https://github.com/GPID-WB/compound-gpid "$env:USERPROFILE\compound-gpid"
py -3 "$env:USERPROFILE\compound-gpid\install.py" --packs "core,research,lang-stata,lang-r,lang-python"
```

If Windows does not know `py`, paste this in place of the second line:

```powershell
python "$env:USERPROFILE\compound-gpid\install.py" --packs "core,research,lang-stata,lang-r,lang-python"
```

**Mac.** Open Terminal and paste each line.

```bash
git clone --branch v2 https://github.com/GPID-WB/compound-gpid ~/compound-gpid
python3 ~/compound-gpid/install.py --packs "core,research,lang-stata,lang-r,lang-python"
```

Restart the agent. Open a copy of a project whose code already runs.

## Try one question

Type each line in the agent's chat, waiting for the previous step to finish. In Codex, type `$cr` in place of `/cr`.

```text
/cr
/cr brainstorm Does my estimate of the employment rate change when I use the survey weights?
/cr plan
/cr work
```

1. **Set up.** The agent lists files and suggests settings. Confirm them and state which data it may read under your organization's rules. The agent is told to leave data files closed until permission is recorded. Nothing on the computer enforces that: see [the limits of this instruction](../how-it-works.md#set-the-data-rules). One reply can settle it, such as `Yes. data/ is Public, and you may read Public.` Give your organization's real level.
2. **Frame the question.** The agent asks what should be estimated and which choices matter. Check the summary and approve it when it reflects the study.
3. **Approve the plan.** Read the steps, checks and data register, the list of data files and their rules. Confirm any proposed output classification, the level that governs how a result can be used or shared. Ask for changes before giving a plain yes.
4. **Review the result.** The agent runs the approved work and presents the results, checks and limits. Read the report and say whether it answers the question.

Type `/cr status` to see where the work stands and what waits for your answer.

The project keeps the setup, agreed question, plan, checks and work report under `.cg-docs/`. Analysis code and results go where the plan says to put them. Codex may be unable to save the work to Git. The report then says so, and you can commit it yourself.

The agent leaves data permissions, scientific judgment and decisions about sharing or publication to the researcher.
