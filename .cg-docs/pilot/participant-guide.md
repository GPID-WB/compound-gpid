# Try the research module

Thank you for helping. This page is all you need. You install the tool, ask it one small research question, and tell us what went wrong.

You need an AI coding assistant that your organization allows (GitHub Copilot, Posit Assistant, Kilo, Claude Code or Codex), [git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.9 or later. Python runs the tool. Your analysis can be in Stata, R or Python.

## 1. Install

Everyone in the test uses the same version. The second line chooses it, and git answers `HEAD is now at 0daaf29`.

**Windows.** Open PowerShell from the Start menu. Paste one line at a time:

```powershell
git clone --branch v2 https://github.com/GPID-WB/compound-gpid "$env:USERPROFILE\compound-gpid"
git -C "$env:USERPROFILE\compound-gpid" checkout --detach 0daaf29c82cd9b8e62a6b0478156bc7e6d28e9d7
py -3 "$env:USERPROFILE\compound-gpid\install.py" --packs "core,research,lang-stata,lang-r,lang-python"
```

**Mac.** Open Terminal. Paste one line at a time:

```bash
git clone --branch v2 https://github.com/GPID-WB/compound-gpid ~/compound-gpid
git -C ~/compound-gpid checkout --detach 0daaf29c82cd9b8e62a6b0478156bc7e6d28e9d7
python3 ~/compound-gpid/install.py --packs "core,research,lang-stata,lang-r,lang-python"
```

Close your assistant and open it again. If a command fails, see [the longer Windows page](https://github.com/GPID-WB/compound-gpid/blob/v2/docs/v2/start.md) or write to me.

## 2. Choose one small question

Pick a project of yours whose code already runs, and one question you could answer in an afternoon. **Make a copy of the project folder and work in the copy**, so nothing you care about can change. If the project already uses version 1 of Compound GPID, choose another project or write to me first. For example:

| Your code is in | A question could be |
|---|---|
| Stata | Does the main result in `do/main.do` change if I use the survey weights? |
| R | Does the estimate in `R/estimate.R` hold for each region? |
| Python | Does the model in `src/predict.py` do better than a simple average? |

## 3. Ask it

Open the copy in your assistant. Type these lines in its chat, one at a time. In Codex, type `$cr` instead of `/cr`.

| Type | What happens | What you do |
|---|---|---|
| `/cr` | It looks at the names of your files and proposes a setup. | Say yes, and say which data files it may read under your organization's rules. It does not open a data file until you allow it. |
| `/cr brainstorm <your question>` | It asks you questions about the study. | Answer them. Say yes when its summary is what you want. |
| `/cr plan` | It writes the steps and the checks. | Read the plan. Change what you do not like, then say yes. |
| `/cr work` | It does the work, and other AI agents check it. | Wait, then read the final report. Say whether you agree. |

If you are lost, type `/cr status`. To have something explained, type `/cr understand <your question>`.

**Developers:** choose a small bug or a missing function in a package, and type `/cg` instead of `/cr`.

## 4. Tell us what happened

Write to me when something fails, confuses you or wastes your time. Three lines are enough:

1. What did you type?
2. What did it answer? Copy the message.
3. What did you expect?

**Leave out** data, results, numbers from your data, names of people, and any folder path that shows your login. We publish these notes without your name.

You can stop at any time. An unfinished try also helps us.
