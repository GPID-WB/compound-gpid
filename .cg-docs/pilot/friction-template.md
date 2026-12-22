# Friction note, and how it becomes a `dogfood` issue

One note per problem. A participant sends three lines: what they typed, what it answered, what they expected (section 4 of `participant-guide.md`). The maintainer writes the note from them, checks it against the rules below, shows it to the participant if they ask, and files it.

## What a note may hold

The issue is public. Slice S17 of the release plan, and its data register row `dogfood-issues-and-pilot-records`, allow only two things:

- **the steps that failed**: the stage, the command typed (such as `/cg plan` or `install.py --update`) and the message the guide or the tool gave;
- **the paths of code and record files**, each written from the project folder down, such as `do/main.do`, `R/estimate.R` or `.cg-docs/plans/<file>.md`.

Never put in: a home folder (one that starts with `C:\Users`, `/Users` or `~`), a login, the project folder's name, the path of a data file, a row, a value, an output, a count drawn from the data (such as a number of households), the words of a request that name the project's subject, or anyone's name.

## The note

Copy this, fill the blanks, and delete what does not apply.

```markdown
**What happened.** <the stage (install, setup, brainstorm, plan, work, review, compound, status), the command typed, and what the guide or the tool did>

**Message.** <the message, word for word, with any path outside the project taken out>

**Expected.** <what you expected instead>

**Files.** <paths of code and record files, from the project folder down; or "none">

**Where.** <coding agent and model; Windows or macOS; Stata, R or Python>

**Cost.** <minutes lost; solved alone, with help, or not>

**Data.** This issue holds no data from any project: only the steps that failed and the paths of code and record files, from the project folder down.

Found in the pilot (#243).
```

## Filing it (the maintainer)

1. Save the note outside any project, for example as `~/temp/pilot/friction-1.md`.
2. Search it. This prints each line that holds a home folder or an `@` (an e-mail address, or a GitHub mention that would notify someone). It prints nothing when the note is clean:

   ```bash
   grep -nE '/Users/|C:\\Users|\\Users\\|/home/|~/|@' ~/temp/pilot/friction-1.md
   ```

   Then read it once more for data paths, values, counts and names: no command finds those.
3. File it:

   ```bash
   gh issue create --repo GPID-WB/compound-gpid --title "dogfood (pilot): <the step that failed, in a few words>" --label v2 --label dogfood --milestone "v2 M4 Pilot" --body-file ~/temp/pilot/friction-1.md
   ```

   It prints the new issue's address. Send its number to the dispatching session: it adds the ClickUp subtask (`AGENTS.md`) and has the problem fixed before the release.

The labels are `v2` and `dogfood`, not `v2.0`: check C75 compares the label `v2.0` with ClickUp's listing of 2.0, and check C27 already holds every open `dogfood` issue back from the release.
