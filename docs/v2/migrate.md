# Move from version 1 to 2.0

Before starting, save each project in git (the history of your files) or copy
the whole folder, including hidden files. Copy anything git ignores separately.
Keep the backup until the work runs again. Close your coding agent.

**Shared project?** Agree on when to share the setup changes. Each person
installs 2.0 separately. Until the others move, keep the changes in a separate
copy or git branch. Sharing the new instructions early can leave colleagues
with commands their version cannot run. Removing local links does nothing to
their machines. On a shared drive, work in a private copy first.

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

The folder `.compound-gpid` may stay behind. It holds version 1's own records
and spare copies, git no longer skips it, and 2.0 does not read it. Once the
messages look right, delete that folder.

Repeat for every project before step 2. To undo, restore the project copy
with version 1 installed.

**If unlink is missing or leaves copies behind**, use the safety check in
step 3. Keep the old installation folder so the check can recognize its links.

## 2. Take version 1 commands off this machine

Save a copy of your terminal settings first. Run the command only if ready
to remove the old command entries. Use the location where version 1 was
installed. On macOS this updates `~/.zshrc` or, for Bash, `~/.bashrc`.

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
nothing. The old folder stays. To undo, run the same script without
`--uninstall` or `-Uninstall` and restart.

## 3. Install 2.0 once on this machine

Follow [Get the hub](../install-block.md#1-get-the-hub) to get the new folder.
It requires git and Python 3.9 or later. Keep it separate from the old folder.

**Only if cleanup was incomplete**, open the affected project in the terminal.
Preview what the installer can prove belongs to version 1. This also checks
personal skill folders shared by all projects.

macOS

```sh
python3 "$HOME/compound-gpid/install.py" --remove-v1 --project . --dry-run
```

Windows

```powershell
py -3 "$env:USERPROFILE\compound-gpid\install.py" --remove-v1 --project . --dry-run
```

Read every line. If the list is right, repeat without `--dry-run`. This removes
recognized links and checks each copy against its recorded checksum. It keeps
changed and added files and leaves folders without usable records alone.
Review any remaining notes, including old Kilo permissions. Leave uncertain
files in place. Restore from the backup if needed.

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
for problems. A note about the retained version 1 folder is expected. Restart
the coding agent. To undo, replace `--profile economist` with `--uninstall`.

## 4. Set up each project

Open the project in the coding agent and type `/cg setup`. Check the proposed
changes before saying yes. Only a person can state the data rules. Files
without a rule stay closed.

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
| `/cg-fixbug`, `/cg-fix-problems`, `/cg-fix-triage`, `/cg-issues`, `/cg-verify-pr`, `/cg-commit-push-pr`, `/cg-devtag`, `/cg-release` | No dedicated command |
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
