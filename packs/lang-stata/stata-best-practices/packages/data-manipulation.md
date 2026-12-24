# Data management with community packages

Use project copies of the packages needed below (see `repkit.md`). The examples are independent. Check missing values and the unit of observation before grouping records.

## Group summaries with gtools

The command replaces the data in memory with one row per group. Save the result before restoring the original rows.

```stata
preserve
gcollapse (mean) mean_price=price (median) med_price=price ///
    (sd) sd_price=price (count) n=price, by(foreign)
isid foreign
save "price_by_origin.dta", replace
restore
```

## Keep all rows

The count uses observed prices. It can be smaller than the number of cars in a group.

```stata
gegen mean_price = mean(price), by(foreign)
gegen sd_price = sd(price), by(foreign)
gegen n_obs = count(price), by(foreign rep78)
```

## Reshape scores

Start with one row per person and columns named `score1`, `score2` and so on. The second reshape reverses the first.

```stata
isid id
greshape long score, i(id) j(test)
isid id test
greshape wide score, i(id) j(test)
```

## Panel endpoints

Get the earliest and latest years even when rows arrive out of order.

```stata
isid idcode year
gcollapse (mean) avg_wage=ln_wage (count) n_wages=ln_wage ///
    (min) first_year=year (max) last_year=year, by(idcode)
```

## Trailing means with rangestat

Use one row per day and a numeric daily date. Both limits are included. A gap reduces the number of available days. Check the count before treating an average as a full week.

```stata
isid date
rangestat (mean) ma7=value (count) days7=value, interval(date -6 0)
rangestat (mean) ma30=value, interval(date -29 0)
generate double full_week = ma7 if days7 == 7
```

## Event windows

Each row serves as a possible event date. Keep the event rows after computing the windows. With one row per firm per day, these windows span five days before and six days from the event.

```stata
* Pre- and post-event averages by group
rangestat (mean) pre_avg=outcome, interval(date -5 -1) by(firm_id)
rangestat (mean) post_avg=outcome, interval(date 0 5) by(firm_id)
```

## Windows within panels

The centered mean uses future observations. For a predictor based on prior years, use the second window.

```stata
isid idcode year
xtset idcode year

rangestat (mean) wage_trend=ln_wage, interval(year -2 2) by(idcode)
rangestat (mean) lag3_wage=ln_wage, interval(year -3 -1) by(idcode)
```

## Five days including today

With complete daily data the sixth result averages days 2 through 6. A single `window(5)` uses days 1 through 5 instead. The smoother can average fewer terms when data are missing.

```stata
tsset date
tssmooth ma value_ma5 = value, window(4 1 0)
generate double manual = (value + L.value + L2.value + L3.value + L4.value)/5
assert reldif(value_ma5, manual) < 1e-6 if !missing(manual)
```

## Words with egenmore

Check how the package treats punctuation in a few representative names before counting words across the file.

```stata
egen n_words = nwords(make)
```

## Count distinct combinations

Use `joint` for the count of observed pairs. Inspect the saved result before another command replaces it.

```stata
distinct foreign rep78, joint
display r(ndistinct)
```

## Identify repeated keys

A tag selects one row per complete key. The duplicate count below flags every member of a repeated key.

```stata
assert !missing(idcode, year)
egen tag = tag(idcode year)
duplicates tag idcode year, generate(repeats)
count if tag == 1
count if repeats > 0
```

## Count missing fields before dropping rows

The tag counts missing fields. A positive count means at least one is missing. A count of three means all three are missing. The last line drops only those rows. To keep complete cases instead, use `keep if n_miss == 0` in its place.

```stata
missings report price mpg rep78
missings tag price mpg rep78, generate(n_miss)
tabulate n_miss
drop if n_miss == 3
```

## Compare complete and incomplete records

The second mean still excludes rows missing the wage itself.

```stata
bysort year: missings report ln_wage ttl_exp tenure
missings tag ln_wage ttl_exp tenure, generate(n_miss)

* Compare complete vs incomplete cases
summarize ln_wage if n_miss == 0
summarize ln_wage if n_miss > 0
```

## Carry values within a person

Use this only when a value is known to remain valid. The first missing record of a person must never inherit the previous person’s value.

```stata
isid id year
bysort id (year): carryforward value, gen(value_filled)
by id: assert missing(value_filled) if _n == 1 & missing(value)
```

On saved, unchanged data, `missings dropobs price mpg rep78` also removes rows where all three fields are missing. It can refuse changes to unsaved data. Review the counts before dropping anything.
