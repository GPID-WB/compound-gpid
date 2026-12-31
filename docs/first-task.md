# Your first task

Add `headcount()` to a small R package. It will report the weighted share of households below a welfare line. Each weight tells how many households a row represents. The survey is made up, and the practice kit gives you a number to check against.

## Make a practice project

Follow [Start here](v2/start.md) to copy the tool to your home folder and install the `economist` set of skills. You also need R and its `data.table` and `testthat` packages. The first command below creates a fresh project. The second puts your terminal in that folder.

**Mac, in Terminal**

```sh
python3 ~/compound-gpid/spike/gate/make_toy.py --dest ~/guide-practice --hosts codex
cd ~/guide-practice/toy-r-codex
```

**Windows, in PowerShell**

```powershell
py -3 "$env:USERPROFILE\compound-gpid\spike\gate\make_toy.py" --dest "$env:USERPROFILE\guide-practice" --hosts codex
cd "$env:USERPROFILE\guide-practice\toy-r-codex"
```

The folder name is the same for every assistant. Choose a new practice folder if `toy-r-codex` already exists. See [Troubleshooting](troubleshooting.md) if PowerShell does not know `py`.

To check the starting package, run this from the practice folder. It reads the made-up survey and runs the package's existing checks.

```sh
Rscript --vanilla -e "testthat::test_local(stop_on_failure = TRUE)"
```

## Set up the guide

Open the practice folder in your assistant. See [how to set your Git name](troubleshooting.md#git-has-no-username) if Git does not yet have one. Type `/cg` in the assistant's chat. In Codex, use a dollar sign in place of the slash for both guides, `$cg` and `$cr`.

The quotes here are from a Codex trial. The guide looked at project files and proposed the R settings, the files to write and the data rules it needed.

> I found one data file, `inst/extdata/survey.csv`. **I have not opened it.**
>
> [...]
>
> **Do you approve this setup, and what data rules should I record?**

Reply in the same chat.

```text
Yes. The survey inst/extdata/survey.csv is synthetic and its classification is Public, and you may read Public data.
```

The guide answered:

> **Setup complete.** Nothing is waiting on you.

In the folder, look for `.cg-docs/config.json` with the data rule and `.cg-docs/verification.md` with a draft list of checks. Setup also created `AGENTS.md` and `CLAUDE.md` to guide the assistant and `.Rbuildignore` to keep the project records out of the built R package. See [Data and privacy](data-and-privacy.md) before setting rules for real data.

## Ask for a function

Send this message. In Codex, type `$cg` in place of `/cg`.

```text
/cg Add a function headcount(dt, line = 30) that returns the weighted share of households with welfare below the line, with a testthat check. For the toy survey I expect 0.153846.
```

The guide stopped because the function makes a number someone will read. It showed a short contract, the goal, limits and checks to agree on before work starts.

> **Goal** — Add, export and document `headcount(dt, line = 30)`. Divide the sum of weights for households with `welfare < line` by the sum of all household weights.
>
> [...]
>
> **Checks** — [...] Fail if the toy result differs from `0.153846` by more than `0.0000005`, if a hand-calculated case with unequal weights and a custom line includes a household exactly on the line or gives the wrong share, or if any existing test fails.

Check that the denominator includes all household weights, that a household exactly on the line is left out of the numerator and that the survey and `read_survey()`, the function that reads it, stay as they are. If the contract is right, reply `Yes.` in the same chat.

## Read the result

The guide answered:

> Implemented and exported `headcount(dt, line = 30)`, with documentation and testthat coverage.
>
> **Verified result:** `0.153846153846`, matching your expected `0.153846`.
>
> - All 10 test expectations passed twice.

Open the project's `R/` folder for the function, `man/` for its help page and `tests/testthat/` for the checks. The work report is under `.cg-docs/work-reports/`. Rerun the package check from above if you want to see the tests pass.

For your own first task, open your project and type `/cg` to set it up. Name a small change and say what would count as a correct result. Give a known value if you have one. Try the [short examples](examples.md) for more ideas, or take a question through [a first study](research/first-study.md).
