# Your first study

What is the average effect of being offered training on monthly earnings? You will ask the research guide to estimate it on a made-up survey, check the estimate and write a report. In the Codex trial, the assistant took 36 minutes in all, 20 of them working alone after the plan. Your time to read and reply comes on top.

## Make a practice study

Follow [Start here](../v2/start.md) to get the tool and install the `economist` set of skills. You also need R on your computer. Paste the lines for your computer. Use a new folder if `training-study` already exists.

**Mac, in Terminal**

```sh
python3 ~/compound-gpid/spike/gate/make_study.py --dest ~/training-study --lang r
cd ~/training-study
```

**Windows, in PowerShell**

```powershell
py -3 "$env:USERPROFILE\compound-gpid\spike\gate\make_study.py" --dest "$env:USERPROFILE\training-study" --lang r
cd "$env:USERPROFILE\training-study"
```

See [Troubleshooting](../troubleshooting.md) if PowerShell does not know `py`. The starter script counts adults by offer and sampling group. To see it run, type `Rscript --vanilla main.R` in the practice folder and open `counts.csv`.

## Set up the guide

Open the practice folder in your assistant. See [how to set your Git name](../troubleshooting.md#git-has-no-username) if Git does not yet have one. Type `/cr` in the chat. [Your first task](../first-task.md#set-up-the-guide) shows how to type the guide's commands in Codex.

The guide proposed settings, the command that makes the group counts and the files to write. The quotes below are from the R trial.

> I found one data file, `data/survey.csv`. It remains unopened. Its classification and Codex's permitted access level need your confirmation.

Reply in the same chat.

```text
Yes. Use core, research and lang-r. data/survey.csv is made up, Public, and may be read. Keep all work local.
```

Look for the setup and the draft list of checks in `.cg-docs/`.

## Decide what to estimate

```text
/cr brainstorm What is the average effect of being offered training on monthly earnings in the adult population represented by the survey weights?
```

The guide asked whether to report the effect and its uncertainty and whether to use only the survey and its README. In the trial, the reader settled these and the details in one reply. Answer in your own words, or copy this one:

> My estimand is the population average effect of the offer on monthly earnings. Use all adults, the survey-weighted difference in means (offered minus control), robust standard errors (HC1), no trimming, no controls and no other specifications. Stop for missing values or invalid weights. I have no prior numerical expectation. Check the result independently. Use base R only. Extend the existing main script to write effect.csv in the project root with one row and columns effect and se. In the final report include a line 'Weighted effect: <number>' to at least two decimals. Record these choices and show the complete draft for approval.

Base R means R without add-on packages. The estimand is the quantity you want to measure. Here it is the effect of the offer, regardless of attendance. HC1 is a way to estimate uncertainty when earnings vary more for some adults than for others. Read the draft intent, the saved record of the question and choices. Then reply `Yes.` if it matches.

## Read and approve the plan

Type `/cr plan`. The draft kept the group counts and planned four checks: counts, the two numbers in `effect.csv`, bad inputs and the numbers in the saved report. The guide said:

> The independent calculation uses group totals and weighted residuals. A four-adult synthetic example will additionally verify an effect of 3 and a standard error of √18.25.

The review found gaps. The checks could miss an add-on R package, a copied number that was wrong in the report, or a failure to sort adult IDs. The plan called for running with base R only, reading back the saved report and checking ID order with shuffled data. The reviewers also asked for rules for the made-up test files. The reader agreed to keep sorting and to classify those files and both output CSVs as Public.

Check that the plan fits your decisions before replying `Yes.` to the proposed changes and then `Yes.` to the revised plan. If asked to repeat a choice, repeat it and check the complete plan before approving.

## Run the work and read the report

Type `/cr work`. In the trial, another calculation matched both numbers in the CSV and two fresh runs made the same files. The reviewers found that a field made of spaces could pass, that the report repeated unchecked numbers and that its file checks were hard to verify. The guide fixed the blank check, kept the generated figures and recorded separate checks of the source files. It ran the analysis script on its own twice to check that it created a fresh `effect.csv`. Adding that check to the main effect check stayed open. A reviewer questioned whether the plan choices had been checked before estimation. The guide pointed to the record it had saved before the fit.

The final report gave both numbers in US dollars per represented adult.

> Weighted effect: 84.31  
> HC1 standard error: 13.65

The survey was made with a true average effect of 84 dollars. The estimate is close. The standard error measures how much the estimate could vary across repeats under its assumptions. HC1 gives an approximate measure here because it leaves out the dependence from offering training to exactly half of each sampling group.

The checks show that the numbers were computed as agreed. They do not show that the offer caused the difference. The report said what that depends on:

> Causal interpretation depends on the documented random assignment, representative weights, accurate earnings and absence of spillovers.

Spillovers are effects of the training on people who were not offered it. In your own study, judge each of these yourself.

Open `effect.csv` for the numbers and `check.R` for the checks. Look in `.cg-docs/` for the agreed question, the plan and the report. The guide asked:

> **Do you confirm the results, wording and recorded decisions?** Reply `yes` to confirm, or identify a decision or finding you want changed, such as `F1 fix`.

The reader confirmed and the guide closed the study. It then asked whether to save the corrections as lessons for future work.

## Try it in Stata

A December 22 trial used Stata on the same survey and question, with an earlier version of the guide. Its `effect.csv` gives the same effect and standard error to two decimals, and the five checks of its plan passed. The reviewers still asked for two stronger checks, so the guide left that plan open and said so. You need Stata on your computer. Make a fresh Stata practice project in Terminal on a Mac.

```sh
python3 ~/compound-gpid/spike/gate/make_study.py --dest ~/training-study-stata --lang stata
cd ~/training-study-stata
```

Or run this in PowerShell on Windows.

```powershell
py -3 "$env:USERPROFILE\compound-gpid\spike\gate\make_study.py" --dest "$env:USERPROFILE\training-study-stata" --lang stata
cd "$env:USERPROFILE\training-study-stata"
```

The practice folder's README starts Stata with `stata-mp`, the name of one edition on a Mac. If yours has another name, tell the guide the command you use. Open the new folder in your assistant and say to use Stata when you set up the study. Try the [Stata example](../examples.md#stata-estimate-the-effect-of-an-offer) to see part of the code from that trial.
