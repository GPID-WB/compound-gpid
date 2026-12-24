# Move from version 1 to 2.0

Before starting, save each project in git (the history of your files) or copy
the whole folder, including hidden files. Copy anything git ignores separately.
In your home folder, also copy the folders `.claude/skills`, `.agents/skills`,
`.copilot/skills` and `.kilo/skills` that exist. Keep the backup until the work runs again.
Close your coding agent.

**Shared project?** Agree on when to share the setup changes. Each person
installs 2.0 separately. Until everyone has moved, keep the changes in your own
git clone (a second copy made by git) or on a git branch. Do not share the
shorter `.gitignore` from step 1 early either. It would make colleagues' version 1
links look like new files. New instructions can name commands their version
cannot run. On a shared drive, work in a git clone, not a copied folder. The
links in a copied folder still lead into the original.

## 1. Disconnect each project while version 1 is still installed

Open Terminal on macOS or PowerShell on Windows **in the project folder**.
Check the folder name. Review the Compound GPID entries in `.gitignore` (the
list of files git skips). If personal lines sit inside that group, save them
separately first. On both systems run

```text
cg-unlink
```

Answer `y` to approve removing those entries, version 1 links and unchanged
copies. Version 1 has the original checksums, numbers that tell it whether
a copy has changed. Check the removal messages and warnings against the backup.
Keep edited files. Check that personal ignore rules remain.

Skills or commands you added in a linked folder, such as `.claude/skills` or
`.claude/commands`, are stored in a version 1 folder and disappear from the
project now. They are not lost. Step 3 names those it can find. If one is
missing from that list, look for it in the folder of the same name inside
`.compound-gpid` in your home folder (or `C:\WBG`), such as
`.compound-gpid/.claude/commands`,
or in `skills` and `kilo-compat-skills` inside the project's `.compound-gpid`.
**Keep each `.compound-gpid` folder**, in the project and in your home folder,
even if a version 1 command suggests deleting it.

Git no longer skips what stays behind. Run `git status` and add files by name,
not with `git add .`.

Repeat for every project before step 2. To undo, restore the project copy
with version 1 installed.

**If unlink is missing or leaves copies behind**, use the safety check in
step 3. Keep the old installation folder so the check can recognize its links.

## 2. Take version 1 commands off this machine

Save a copy of your terminal settings first. Run the command only if ready
to remove the old command entries. Use the location where version 1 was
installed. If that is neither of the two folders below, preview and remove
as step 3 says before you run this command. Afterwards the new installer can no
longer find that folder.

On macOS this updates `~/.zshrc` or, for Bash, `~/.bashrc`. If that file is
a link to another file, do not run the command. Open the file and delete the
lines from `# --- Compound GPID ---` to `# --- End Compound GPID ---` yourself.

```sh
bash "$HOME/.compound-gpid/scripts/install.sh" --uninstall
```

On Windows this updates the user command search path and cleans old PowerShell
functions. If installed under the home folder, replace `C:\WBG` with
`$env:USERPROFILE` inside the quotes.

```powershell
& "C:\WBG\.compound-gpid\install.ps1" -Uninstall
```

Look for `Uninstalled.` and check for warnings. Restart the terminal and editor.
In a new terminal, `command -v cg-link` on macOS or
`Get-Command cg-link -ErrorAction SilentlyContinue` on Windows should print
nothing. If it still does on macOS, the old lines are in another settings file.
This names it. Open that file and delete those lines yourself.

```sh
grep -l "Compound GPID" ~/.zshrc ~/.zshenv ~/.zprofile ~/.bashrc ~/.bash_profile ~/.profile 2>/dev/null
```

The old folder stays. To undo, put back your saved terminal settings, or run
the same script without `--uninstall` or `-Uninstall`, and restart.

## 3. Install 2.0 once on this machine

Follow [Get the hub](../install-block.md#1-get-the-hub) to get the new folder.
It requires git and Python 3.9 or later. Keep it separate from the old folder.

**For every project**, open its folder in the terminal and preview what is left
of version 1. This also checks the personal skill folders shared by all projects.
It changes nothing.

macOS

```sh
python3 "$HOME/compound-gpid/install.py" --remove-v1 --project . --dry-run
```

Windows

```powershell
py -3 "$env:USERPROFILE\compound-gpid\install.py" --remove-v1 --project . --dry-run
```

Read every line.

- `remove version 1` is a link or an unchanged copy. If the list is right,
  repeat without `--dry-run` to remove them.
- `keep` is a file you changed or added, or one that could not be read or
  removed. It stays. If the line names a whole folder, nothing in it was checked.
- `perhaps yours` is a file stored inside a version 1 folder. If you want to use
  it, copy it to its own place in the project, such as `.claude/skills`.
- Other notes name what is left for you to do, such as old Kilo permissions.

Leave uncertain files in place. Save the printed lines. To undo, copy the
removed links and files back from the backup, those in your home folder included.

Now install the economist collection of skills. Use [other packs](../install-block.md#2-install-packs)
if needed, for example for Python.

macOS

```sh
python3 "$HOME/compound-gpid/install.py" --profile economist
```

Windows

```powershell
py -3 "$env:USERPROFILE\compound-gpid\install.py" --profile economist
```

The installer puts skills in your home folder. Check the final `doctor` report
for problems. Notes about version 1 are expected. Restart the coding agent. To undo, replace `--profile economist` with `--uninstall`.

## 4. Set up each project

Open the project in the coding agent and type `/cg setup`. Check the proposed
changes before saying yes. Only a person can state the data rules. The
agent is told to leave a file without a rule closed.

- `compound-gpid.local.md` supplies language packs, the R style and, for
  `cr` in `suites`, research skills. Check any difference with the actual code.
  Project type, review depth, team brain, model advice, creation date, file
  format versions and unknown settings have no direct equivalent. Setup
  lists them with their values as “not carried over”.
- Setup sorts the notes in `compound-gpid.context.md` and `compound-gpid.md`
  into definitions, checks, data questions and lasting instructions. Review
  every section, including omitted drafts, empty headings and template notes.
  Check proposed changes to old commands in the agent instructions.
- Look for `phase: ready` and `stops: none`. Check the settings and the list
  of files changed. Running setup again should add nothing twice.

All three old files stay. So do `roadmap.json`, `ROADMAP.md` and existing
records in `.cg-docs/`. Setup adds current settings and checks there.
To undo, restore changed files from the backup and remove only files listed
as newly created. To go back fully, undo steps 3, 2 and 1 in that order.

## 5. Keep the old folders

Keep the `.compound-gpid` folders. 2.0 does not use them and they do no harm.
They can hold files you added, and no check can prove that they hold none.
Undoing step 2 needs the one in your home folder (or `C:\WBG`). Do not add
the one in a project to git. If you must free the space, first copy the whole
folder, including hidden files, to a place you keep.

After checking the result, the project owner may delete the three old
`compound-gpid` files. First save them in git and note the saved version.
To recover them, use git's Restore action for those three files from that
version, or copy them back from the backup.

## What to type now

In the agent chat, use a space after `/cg` or `/cr`.

| Version 1 | In 2.0 |
|---|---|
| `/cg-setup` | `/cg setup` |
| `/cg-brainstorm`, `/cg-plan`, `/cg-work`, `/cg-review`, `/cg-compound` | `/cg brainstorm`, `/cg plan`, `/cg work`, `/cg review`, `/cg compound` |
| The same five with `/cr-` | `/cr brainstorm`, `/cr plan`, `/cr work`, `/cr review`, `/cr compound` with research installed |
| `/cg-light-work` | `/cg` followed by the request |
| `/cg-resume` | `/cg status` shows where work stands and what to type next |
| `/cg-ideate`, `/cg-strategy`, `/cg-plan-review`, `/cg-compound-refresh`, `/cg-compound-gpid-rd` | No dedicated command |
| `/cg-diagnose`, `/cg-fixbug`, `/cg-fix-problems`, `/cg-fix-triage`, `/cg-issues`, `/cg-verify-pr`, `/cg-commit-push-pr`, `/cg-devtag`, `/cg-release` | No dedicated command |
| `/cg-render-doc`, `/cg-roadmap-view`, `/cg-wiki`, `/cg-brain-rebuild`, `/cg-skill`, `/cg-token-audit` | No dedicated command |

For other requests, describe the task after `/cg`. Use `/cg help` for guidance
or `/cg understand` followed by a question for an explanation.

In the terminal, `cg-link` and `cg-unlink` have no equivalent. Skills are
installed once per person. For `cg-update`, follow [Keep it up to date](start.md#7-keep-it-up-to-date).
For `cg-skill`, see [adding and removing packs](../install-block.md#4-later).
There is no direct replacement for `cg-index`, `cg-kilo`, `cg-brain-init`,
`cg-publish-markdown`, `cg-render-artifact`, `cg-token-audit` or the
`cg-diff-summary`, `cg-log-summary`, `cg-problems-summary`, `cg-test-summary`
and `cg-tree-summary` commands.
