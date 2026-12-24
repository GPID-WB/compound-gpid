# Manage Stata packages

Keep community commands in the project’s `code/ado` folder. The analysis should stop if one is missing. Installing during a run could change the results when a package is updated.

## Locate the active folders

Run these commands locally. Folder names may identify a person, so review any log before sharing it.

```stata
sysdir
adopath
```

## Find the command Stata will use

After activating the project folder with `repado`, check the location of each command. The `estout` package supplies both commands below.

```stata
which estout
which esttab
ado dir
```

## Check dependencies before analysis

Use the actual command names. An uncaught error from `which` stops a do-file. Run this check after the setup in `repkit.md`.

```stata
foreach command in esttab estpost coefplot {
    which `command'
}
```

## Install and update interactively

Start with the strict setup in `repkit.md`. At the Stata prompt, use `ssc describe estout` to inspect the package and `ssc install estout` to install it from the SSC archive. For a package distributed elsewhere, check the source and follow its `net install` instructions. These steps require network access.

For an update, review `help ado update` and select the intended package. Keep the previous project copy available. Restart Stata, activate the project folder again and repeat the checks above. Compare the analysis with the previous run. Record the updated folder and package report together.
