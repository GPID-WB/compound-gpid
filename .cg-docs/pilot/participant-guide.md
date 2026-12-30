# Try the research module

Thank you for helping. This page is all you need. You install the tool, ask it one small research question, and tell us what went wrong.

The [public website](https://gpid-wb.github.io/compound-gpid/) still shows version 1, whose commands are different. Do not follow it for this test.

You need an AI coding assistant that your organization allows (GitHub Copilot, Kilo, Claude Code or Codex), [git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.9 or later. Python runs the tool. Your analysis can be in Stata, R or Python.

## 1. Choose your assistant and its model

The model matters. We tried each pair below on one whole small study with a known answer, and it got there with every check passed. A weaker model we tried did not finish. So choose the model by name, in the list under the chat box, before you type anything. In a terminal, `/model` shows the list.

| Your assistant | Choose this model | Good to know | Our study took |
|---|---|---|---|
| GitHub Copilot in VS Code | Claude Sonnet 5.5 | It may ask you a question in a small box above the chat. Answer in that box. It uses your Copilot credits: about 700 to 900 for one small study, which is 7 to 9 US dollars. | 17 minutes |
| Kilo in VS Code | GPT-6.3 Astra from OpenAI, at medium | Kilo's own choice did not pass, so pick this one by name. We used it with a ChatGPT sign-in. If your list does not show it, use another assistant of this table. | 46 minutes |
| Claude Code | Claude Sonnet 5.6 | This is its usual model. It is thorough, and much slower than the others. | 106 minutes |
| Codex | GPT-6.3 Astra, at medium | Type `$cr` where this page says `/cr`. | 36 minutes |

The minutes are the assistant's own work on a made-up survey of 400 people. Your answers come on top.

**If you work in Positron with Posit Assistant,** please use one of the assistants above for this test. GitHub Copilot in VS Code can open the same project folder. We have not tried a whole study in Posit Assistant. If yours signs in through GitHub Copilot, one small study would also cost far more there: 40 to 50 US dollars by our estimate.

## 2. Install

Everyone in the test uses the same version. The first line downloads the tool and can take a few minutes. The second line chooses the version, and git answers `HEAD is now at c80b3fd8`.

**Windows.** Open PowerShell from the Start menu. Paste one line at a time:

```powershell
git clone --branch v2 https://github.com/GPID-WB/compound-gpid "$env:USERPROFILE\compound-gpid"
git -C "$env:USERPROFILE\compound-gpid" checkout --detach c80b3fd89495ed9687661d0fd380f3aac981c6e9
py -3 "$env:USERPROFILE\compound-gpid\install.py" --packs "core,research,lang-stata,lang-r,lang-python"
```

If Windows does not know `py`, paste this in place of the third line:

```powershell
python "$env:USERPROFILE\compound-gpid\install.py" --packs "core,research,lang-stata,lang-r,lang-python"
```

**Mac.** Open Terminal. Paste one line at a time:

```bash
git clone --branch v2 https://github.com/GPID-WB/compound-gpid ~/compound-gpid
git -C ~/compound-gpid checkout --detach c80b3fd89495ed9687661d0fd380f3aac981c6e9
python3 ~/compound-gpid/install.py --packs "core,research,lang-stata,lang-r,lang-python"
```

Then close your assistant and open it again. If a command still fails, see [the longer Windows page](https://github.com/GPID-WB/compound-gpid/blob/v2/docs/v2/start.md) or write to me.

## 3. Choose one small question and prepare a copy

Pick a project of yours whose code already runs, and one question you could answer in an afternoon. If the project already uses version 1 of Compound GPID, choose another project or write to me first. For example:

| Your code is in | A question could be |
|---|---|
| Stata | Does the main result in `do/main.do` change if I use the survey weights? |
| R | Does the estimate in `R/estimate.R` hold for each region? |
| Python | Does the model in `src/predict.py` do better than a simple average? |

**Work in a copy, so that nothing you care about can change:**

1. Make a new, empty folder and copy the whole project folder into it. Your copy is the project folder inside the new one.
2. Close the programs that use the original folder and rename it until you are done, for example to `old-myproject`. Code in the copy can then no longer write over your real results. It stops with an error, or it makes a new folder with the old name. In both cases, change the path in the code so that it points into the copy, and move the new folder out of the way. If colleagues work in the same folder, choose another project.
3. If the project also saves files outside its own folder, such as in a folder beside it, on a shared drive or through a shortcut to another folder, change that path so that they are saved inside the copy. The tool does not warn you, because it looks only inside the copy.
4. Switch on git in the copy, and cut its link to any shared repository. The tool needs git to see what changed. It writes your name and email in its records, and it may send its work to the repository the copy is linked to, where your colleagues would see it. If the copy holds a *file* named `.git`, and not a folder, delete that file first: it belongs to the original, and the lines below would change the original's link. This is rare. Windows may hide the file: in File Explorer, choose View, Show, Hidden items. The lines below send nothing anywhere, and they do no harm if the project has git already. The original keeps its link. Type them in PowerShell or Terminal, with the path of your copy and your own name and email:

```
cd "<the path of your copy>"
git init
git config user.name "<your name>"
git config user.email "<your email>"
git remote remove origin
git remote
```

The last line must print nothing: then the copy has no link. If it prints a name, type `git remote remove` and that name. An answer `No such remote` to the line before it is no problem.

## 4. Ask it

Open the copy in your assistant. Type these lines in its chat, one at a time. In Codex, type `$cr` instead of `/cr`.

| Type | What happens | What you do |
|---|---|---|
| `/cr` | It looks at the names of your files and proposes a setup. | Say yes, and say which data files it may read under your organization's rules. It does not open a data file until you allow it. |
| `/cr brainstorm <your question>` | It asks you questions about the study. | Answer them. Say yes when its summary is what you want. |
| `/cr plan` | It writes the steps and the checks. | Read the plan. Change what you do not like, then say yes. |
| `/cr work` | It does the work, and other AI agents check it. | Wait, then read the final report. Say whether you agree. |

If you are lost, type `/cr status`. To have something explained, type `/cr understand <your question>`.

**Developers:** choose a small bug or a missing function in a package, and type `/cg` instead of `/cr`. In Codex, type `$cg`.

## 5. Tell us what happened

Write to me when something fails, confuses you or wastes your time. Three lines are enough:

1. What did you type?
2. What did it answer? Copy the message.
3. What did you expect?

**Leave out** data, results, numbers from your data, names of people, and any folder path that shows your login. We publish these notes without your name.

You can stop at any time. An unfinished try also helps us. When you are done, give your original folder its old name back.
