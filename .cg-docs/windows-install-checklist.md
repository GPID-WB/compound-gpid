# Windows test install from `docs/v2/start.md`

This checklist is slice S16 of the plan `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md` (R60, C85). The maintainer runs it on a World Bank Windows machine, in Windows PowerShell. Each step runs one command through `cg.py evidence`, which runs it, shows what it printed, and writes a record of its exit code in the work report of S16, `.cg-docs/work-reports/2026-12-23-windows-test-install.md`. Back on the Mac, `python3 tools/admin/check_install_evidence.py` (C85) passes only when the newest record of each step, and of each command of the one-page start named in the first line above, exited 0.

The checklist holds no copy of the page's commands. Step 2 prints, from the page itself, the line to type for each of them.

## Before you start

1. The folder `%USERPROFILE%\compound-gpid` does not exist on this machine, since the page clones the hub into it. If it exists, rename it first.
2. S16's work report and its tier record are on branch `v2` of GPID-WB/compound-gpid. The coordinator makes them on the Mac and pushes them.
3. git on this machine can push to GPID-WB/compound-gpid, and `git config --global user.name` and `user.email` are set.
4. The records go to a branch of their own, `s16-windows`, never to `v2`: other sessions push to `v2` while the run goes on, and this branch keeps the run apart from them. The clone stays on `v2`, so `check-push` still compares with `v2`. Back on the Mac, the coordinator merges `s16-windows` into `v2`.
5. Make the clone of `v2` that keeps the records, outside OneDrive, and list the records of the work report. These two lines run without a record, since `cg.py` is not on the machine before the first one.

```powershell
git clone --branch v2 https://github.com/GPID-WB/compound-gpid "$env:USERPROFILE\compound-gpid-s16"
py -3 "$env:USERPROFILE\compound-gpid-s16\packs\core\cg\scripts\cg.py" evidence --report .cg-docs/work-reports/2026-12-23-windows-test-install.md --project "$env:USERPROFILE\compound-gpid-s16"
```

The second line must print a line that starts with `0001-` and says `tier`. If it says "not a work report of this project" or "no risk is computed", stop: the work report is not ready on `v2`.

## How to run a step

Copy the whole line, paste it into PowerShell, and press Enter. `--%` tells PowerShell to pass the rest of the line as it is, so that the quotes reach `cg.py`. `cg.py` shows what the command printed, then `exit:` and `record:`. When `exit:` is not 0, stop and do not go on: note the step and the message, with no path that holds your login, for the work report. Running a step again writes a new record; the check reads the newest.

## Steps

1. Windows. This command exits 0 only on Windows, so records made on another machine do not pass.

```powershell
py -3 "$env:USERPROFILE\compound-gpid-s16\packs\core\cg\scripts\cg.py" evidence --report .cg-docs/work-reports/2026-12-23-windows-test-install.md --project "$env:USERPROFILE\compound-gpid-s16" --run --% "cmd /c ver"
```

2. The page's commands: each line of each code block of `docs/v2/start.md`, in the order of the page. This line prints, for each of them, the line to type: the step-1 line, with the command run through `powershell -NoProfile -Command`, since `cg.py evidence` runs commands through `cmd` on Windows. Type each printed line in order, one at a time, as in "How to run a step".

```powershell
py -3 "$env:USERPROFILE\compound-gpid-s16\tools\admin\check_install_evidence.py" --lines
```

3. Add the records to git.

```powershell
py -3 "$env:USERPROFILE\compound-gpid-s16\packs\core\cg\scripts\cg.py" evidence --report .cg-docs/work-reports/2026-12-23-windows-test-install.md --project "$env:USERPROFILE\compound-gpid-s16" --run --% "git add .cg-docs/evidence/2026-12-23-windows-test-install"
```

4. Commit them.

```powershell
py -3 "$env:USERPROFILE\compound-gpid-s16\packs\core\cg\scripts\cg.py" evidence --report .cg-docs/work-reports/2026-12-23-windows-test-install.md --project "$env:USERPROFILE\compound-gpid-s16" --run --% "git commit -m \"docs(v2): records of the Windows test install (S16, issue 263)\""
```

5. Take what others pushed to `v2` since the clone, so that step 6 compares with it.

```powershell
py -3 "$env:USERPROFILE\compound-gpid-s16\packs\core\cg\scripts\cg.py" evidence --report .cg-docs/work-reports/2026-12-23-windows-test-install.md --project "$env:USERPROFILE\compound-gpid-s16" --run --% "git pull --rebase origin v2"
```

6. Search what the push would add.

```powershell
py -3 "$env:USERPROFILE\compound-gpid-s16\packs\core\cg\scripts\cg.py" evidence --report .cg-docs/work-reports/2026-12-23-windows-test-install.md --project "$env:USERPROFILE\compound-gpid-s16" --run --% "py -3 packs/core/cg/scripts/cg.py check-push"
```

7. Look at what step 6 printed. It must start with `ok:`. If it names a file or a line, of data, an email address or a token, push nothing: tell the coordinator the kind it named, not the text.

8. Push the records to the branch `s16-windows`.

```powershell
py -3 "$env:USERPROFILE\compound-gpid-s16\packs\core\cg\scripts\cg.py" evidence --report .cg-docs/work-reports/2026-12-23-windows-test-install.md --project "$env:USERPROFILE\compound-gpid-s16" --run --% "git push origin HEAD:s16-windows"
```

## After step 8: carry the last records

`cg.py` writes a record after its command ends, so the records of steps 3 to 8 are not in the commit of step 4. These lines carry them to the same branch, and need no record of their own. They do not pull again: a rebase now would rewrite the commit step 8 pushed, and the push would be refused. Look at what `check-push` prints, as in step 7, before the last line.

```powershell
git -C "$env:USERPROFILE\compound-gpid-s16" add .cg-docs/evidence/2026-12-23-windows-test-install
git -C "$env:USERPROFILE\compound-gpid-s16" commit -m "docs(v2): the last records of the Windows test install (S16, issue 263)"
py -3 "$env:USERPROFILE\compound-gpid-s16\packs\core\cg\scripts\cg.py" check-push --project "$env:USERPROFILE\compound-gpid-s16"
git -C "$env:USERPROFILE\compound-gpid-s16" push origin HEAD:s16-windows
```

## Then, on the Mac

Fetch `origin`, merge `origin/s16-windows` into `v2` in the checkout that is on `v2` (no change of branch), run `cg.py check-push --against origin/v2` and push `v2`, then run C85 through `cg.py evidence`; it prints `ok:` when every step and every command of the page has a newest record that exited 0. The result goes in S16's work report.
