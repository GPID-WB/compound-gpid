# Troubleshooting

| What you see | Why it can happen | What to do |
|---|---|---|
| PowerShell says `git` or `python` is not recognized. | The program is missing or PowerShell cannot find it. | [Check Git and Python](v2/start.md#2-check-git-and-python). If the version command still fails in a new PowerShell window, ask your IT help desk to check the installation. |
| The assistant does not show the new skills, or does not recognize the guide's command. | The app was open when the skills were installed, or the needed pack is missing. In Codex, the commands use a different first character. | Close and reopen the assistant. Check the command spelling in [Your first task](first-task.md#set-up-the-guide). Check the install output for the pack you need. |
| PowerShell does not know `py`. | Some Windows installations have `python` but lack the `py` launcher. | Run `python --version`. If it prints 3.9 or later, replace the whole `py -3` at the start of each command with `python`. |
| A model starts but fails to finish a task or study. | A weaker model failed in the trials. In Kilo, a model without tool access cannot run the commands. | Choose the tested model by name. Reopen the same project and ask for its status before going on. [Choose an assistant](choose-assistant.md). |
| Files disappear or return in a project synced by OneDrive. | The sync service can change files that Git manages. | Put the tool and practice projects in a folder outside OneDrive. If a project is already affected, use a clean copy outside OneDrive and keep the original until you have checked for unsaved work. |
| The installer says “doctor found a problem above”. | The skills were installed, and a check of the machine or the installed copies failed. | Find the line marked `FAIL` above the message. Fix the named problem, then [run the check again](#run-the-install-check). |
| The assistant skips a step or starts work before an approval. | The assistant can miss an instruction. | Stop the run. Type `/cg status` or `/cr status` and compare what it reports with the project files and your last approval. Ask the assistant to return to the step it missed. |
| A download in managed Positron fails or the connection resets. | In the trial, Posit Assistant needed a specific Copilot download that the organization's network blocked. | Use one of the [tested assistants](choose-assistant.md) on the same project folder. Ask your IT help desk about any download your organization needs to allow. |
| The guide says Git has no `user.name`. | It needs a name to record who replied. | [Set your Git name](#git-has-no-username) in the practice folder and answer the pending question again. |
| The practice kit says the destination already exists or belongs to another project. | The kit needs a new folder outside any project that has `.cg-docs/`. | Choose a fresh destination outside that project. Keep the earlier copy if it holds work you need. |

## Run the install check

On a Mac, run this in Terminal.

```sh
python3 ~/.agents/skills/cg/scripts/cg.py doctor
```

On Windows, run this in PowerShell.

```powershell
py -3 "$env:USERPROFILE\.agents\skills\cg\scripts\cg.py" doctor
```

Read the `FAIL` lines. A missing `gh`, GitHub's command-line tool, is a warning for the optional issues pack.

## Git has no user.name

In a terminal open to the practice project, set the name and email you want Git to use in that folder. Replace the text in angle brackets with your own details.

```sh
git config --local user.name "<your name>"
git config --local user.email "<your email>"
```

## Report a problem

If a problem persists, open an issue at <https://github.com/GPID-WB/compound-gpid/issues>. Say what you typed, what the assistant answered and what you expected. The list is public, so first remove data values, people's names and paths that show a login.
