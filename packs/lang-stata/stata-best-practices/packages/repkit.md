# Reproducible Stata projects with repkit

Use the project root as the working directory for these examples. Start a fresh Stata session for setup. The folder `code/ado` must exist. A copy of `repkit` must already be available for the first call to `repado`.

## Use only the project packages

In strict mode, Stata searches its built-in commands in BASE and then the project folder in PLUS. The second check makes sure the project also has its own copy of `repkit`.

```stata
version 19
which repkit
repado using "code/ado"
which repkit
adopath
```

## Record the installed versions

After activating the project folder, inspect the package record. This requires the installation record `stata.trk`. Keep the report and the package folder together in version control.

```stata
repadolog, save
```

## Compare two runs

Use a script that loads its own inputs. Save any work in memory first. Use an existing output folder reserved for this check. The tested version clears the data and replaces the `reprun` subfolder. Both runs execute the script, including any file writes.

```stata
reprun "code/check.do" using "reports"
```

## Make row order reproducible

Set the seed before a random draw. Check the key before sorting so ties cannot assign draws to different records.

```stata
version 19
isid id year
sort id year
set seed 20240301
generate byte random_group = runiform() < 0.5
by id: generate obs_num = _n
```

## Scan a script

Run the scan separately for each script. The tested version accepts `complete` for extra checks. Review each finding against the data and the purpose of the code.

```stata
repscan "code/check.do", complete
```

## First setup and later checks

If the initial copy of `repkit` is missing, install it once at the Stata prompt. On first setup, run `repado` and install `repkit` and the other dependencies into the project folder interactively before checking them there. See `package-management.md`. The `nostrict` option leaves other folders available and can hide missing dependencies.

For different local paths, read `help reproot_setup` and `help reproot` before configuring each machine. Keep personal paths out of the project. For style checks see `help lint`. Check Stata’s Python environment first. The tested version of `lint` needed pandas.
