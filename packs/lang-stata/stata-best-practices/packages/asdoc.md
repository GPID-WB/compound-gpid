# Word reports with asdoc

Use the project copy of `asdoc` (see `repkit.md`). It writes Rich Text Format, a document format Word can open. Changing the file extension to `.tex` or `.html` still produced Rich Text Format in the tested version. Use `esttab` for those formats.

## Several tables in one document

The first command replaces the file. Each later command names the same file and adds a table.

```stata
asdoc summarize price mpg weight, save(cars.doc) replace
asdoc correlate price mpg weight, save(cars.doc) append
asdoc regress price mpg weight foreign, save(cars.doc) append
```

## Summary by origin

Check that the group counts add up to the number of observed prices when every car has an origin.

```stata
asdoc tabstat price, by(foreign) statistics(N mean sd) save(groups.doc) replace
confirm file groups.doc
```

## Label each model

The headings describe the variables in the next regression.

```stata
asdoc, text(Model 1 with mileage) save(models.doc) replace
asdoc regress price mpg, save(models.doc) append
asdoc, text(Model 2 with mileage and weight) save(models.doc) append
asdoc regress price mpg weight, save(models.doc) append
```

## Panel regressions

Check that each person has at most one record per year. Compare the sample sizes with the original fits.

```stata
isid idcode year
xtset idcode year
asdoc xtreg ln_wage age ttl_exp tenure, fe save(panel.doc) replace
asdoc xtreg ln_wage age ttl_exp tenure, re save(panel.doc) append
```

## Compare two groups

With `foreign` coded 0 and 1, check the difference against the mean for 0 minus the mean for 1.

```stata
asdoc ttest price, by(foreign) save(difference.doc) replace
```

## Date the file

Use a fixed reporting date supplied by the project.

```stata
* The date is an input, not read from the clock
local date "20261204"
asdoc summarize price, save(summary_`date'.doc) replace
```
