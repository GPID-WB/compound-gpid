# Start here on Windows or macOS

Try a first task with Stata or R. Choose the commands for your computer, then use the same steps in the coding agent.

Compound GPID is a set of instructions for a coding agent: an AI assistant that reads and changes the files of your project, such as GitHub Copilot in VS Code, Claude Code, Codex or Kilo. Its guide, `/cg`, helps you decide what you want, plan it, do it, and check it. It keeps a record of each step in your project, so that you can explain and defend the work later.

The full install text, for Windows and macOS, is [docs/install-block.md](../install-block.md). This page follows it.

## 1. What you need

- A coding agent that your organization allows you to use.
- git, the tool that keeps the history of a folder of code, and Python 3.9 or later. Compound GPID needs nothing else: no Node and no admin rights.

### macOS

Press Command-Space, type Terminal and press Return. Run the Mac commands below one at a time. The symbol `~` stands for your home folder.

### Windows

Open PowerShell from the Start menu. Run the Windows commands one at a time. The name `$env:USERPROFILE` stands for your home folder.

## 2. Check git and Python

Mac

```sh
git --version
python3 --version
```

Windows

```powershell
git --version
py -3 --version
```

Each command prints a version number. Python must be 3.9 or later. If PowerShell says a command "is not recognized", that program is missing: ask your IT help desk to install it. If only `py` is missing and `python --version` prints 3.9 or later, write `python` wherever the commands below write `py -3`.

## 3. Get the hub

The hub is the repository (the shared folder of code) that holds the installer and the packs. Copy it to your home folder.

Mac

```sh
git clone --branch v2 https://github.com/GPID-WB/compound-gpid ~/compound-gpid
```

Windows

```powershell
git clone --branch v2 https://github.com/GPID-WB/compound-gpid "$env:USERPROFILE\compound-gpid"
```

Keep it there, out of any folder that OneDrive syncs, such as Documents or Desktop on many work machines. A sync can delete files from a folder that git manages. Until version 2.0 is released, the hub is on branch `v2`.

## 4. Install the packs

A pack is a folder of skills for one subject, such as Stata or R. The `economist` profile installs core (the guide, which everyone gets), lang-r, lang-stata, research and writing-wb. A pack that is not in the hub yet is skipped with a note.

The first command shows what would change. The second installs.

Mac

```sh
python3 ~/compound-gpid/install.py --profile economist --dry-run
python3 ~/compound-gpid/install.py --profile economist
```

Windows

```powershell
py -3 "$env:USERPROFILE\compound-gpid\install.py" --profile economist --dry-run
py -3 "$env:USERPROFILE\compound-gpid\install.py" --profile economist
```

On a Mac the skills go into `~/.agents/skills` with a link or copy in `~/.claude/skills`. On Windows they go into `%USERPROFILE%\.agents\skills`, with a link or a copy in `%USERPROFILE%\.claude\skills`. Nothing is written into your projects. The install ends with a check of Python, git and the install. If it ends with "doctor found a problem above", the lines above say what is wrong; see section 8 for help.

Then close your coding agent and open it again, so that it sees the new skills. In Kilo, choose a model that can call tools; with one that cannot, nothing runs.

## 5. Your first piece of work

Open your project folder, the one with your do-files or R scripts, in your coding agent. Type `/cg` in its chat and send it.

The first time, the guide proposes a setup. It is told to read file names and leave data files closed. It proposes the following.

- the packs your project needs, for example lang-stata when it finds `.do` files;
- the one command that makes your outputs from your inputs, for example your main do-file;
- the data rules: for each data file or folder, its classification (your organization's word for how restricted the data are), and the highest level this coding agent may read;
- every file it will write.

One reply accepts the proposal and gives the data rules, for example `yes; data/=<level>; this agent may read <level>`. Until you give a data rule, the guide treats each data file as restricted data and is told to leave it closed. See [the limits of this instruction](../how-it-works.md#set-the-data-rules).

After setup, type one of these in the chat:

| Type | When |
|---|---|
| `/cg <your request>` | a small change, such as asking for a check that the household ID is unique in a do-file or R script |
| `/cg brainstorm <your idea>` | something larger, such as `/cg brainstorm report the headcount ratio at <poverty_line> by region` |
| `/cg plan` | after a brainstorm, to write the plan |
| `/cg work` | to carry out the approved plan, run the review and return a final report with one question |
| `/cg review` | to ask for a separate review |
| `/cg compound` | after work that fixed a mistake, to keep what it taught as a lesson, checked by code where it can be |
| `/cg` or `/cg status` | to see where the work stands, each decision that waits on you with what supports it and the guide's recommendation, and the line to type next |
| `/cg understand <your question>` | to have something explained in plain words, such as a function, a number, a change or a decision: how it works, from the code, and why it is so, from the record |
| `/cg help` | to ask which way to go: the guide names at most three lines to type, the one it recommends first |

The last three only read: they change no file and start no work.

## 6. What the guide asks, and when it stops

- **Brainstorm** asks you questions in rounds, each with the answer it recommends. It writes what you want into an intent, a short record, and waits for your yes.
- **Words and records.** When you use a word in a sense that your project's glossary (`GLOSSARY.md`) or its code does not, the guide says so at once and asks which you mean, and it writes each word you settle into that glossary. When one of your decisions is hard to reverse, would surprise a later reader and was a real choice between options, it offers to keep it as a decision record in `.cg-docs/decisions/`. An idea you turn down for good goes to `.cg-docs/out-of-scope/` with your reason, so that it is not proposed again.
- **Plan** turns the intent into a plan: the goal, what is out of scope, the checks that prove the work, and your predictions: what you expect of each number that would surprise you, in your words, or that you have no expectation. It waits for your yes. Only a clear yes counts.
- **Work** then does the plan one slice (a small piece that ends in a check) at a time, without asking again. It stops and asks you first only before an action that cannot be undone, such as deleting data that no copy holds, pushing to a shared branch, publishing, sending a message to people, or reading data that no data rule clears. It is told to stop there even when your coding agent approves its own actions.
- **A small change** (`/cg <your request>`) goes ahead when the risk is low. When it is riskier, for example when it could change a number someone will read, touch personal data, or do something that cannot be undone, the guide first shows you a short contract (the goal, what is out of scope, and the checks it will run) and waits for your yes.
- **Review** has the work checked by fresh agents, and the agent decides on every finding (a fault they report): it fixes each serious one (priority P0 or P1), and accepts or drops each minor one (P2 or P3) with a reason. At the end, the final report sets each prediction beside its result, with each miss marked near the top, lists these decisions and the verdict of each checking agent, and you confirm or change each decision in your one reply.

The record of all this is in the folder `.cg-docs` in your project. A new session starts from those files, not from the chat.

## 7. Keep it up to date

Still on version 1? Follow [Move from version 1 to 2.0](migrate.md) first.

Mac

```sh
git -C ~/compound-gpid pull
python3 ~/compound-gpid/install.py --update
```

Windows

```powershell
git -C "$env:USERPROFILE\compound-gpid" pull
py -3 "$env:USERPROFILE\compound-gpid\install.py" --update
```

Then restart your coding agent. To add or remove a pack, or to remove everything, see [docs/install-block.md](../install-block.md).

## 8. Help

- In your coding agent, type `/cg help` to ask which way to go, `/cg status` for where your work stands and what waits on you, or `/cg understand` followed by your question when something is unclear, the guide's last reply included.
- The words the guide uses, such as slice, check and hard stop, are explained in its [glossary](../../packs/core/cg/GLOSSARY.md).
- To report a problem, open an issue at <https://github.com/GPID-WB/compound-gpid/issues>. The repository is public: describe the step and the message, and never paste data, values from your outputs, or a path that holds your login.

## Research work in the 2.0 test version

The `economist` profile already installs the `research` pack. Type `/cr` in place of `/cg`, with the same words after it (`/cr brainstorm`, `/cr plan`, `/cr work`), and the guide adds research methods and checks. See [Start research with /cr](../research/index.md) for an example.
