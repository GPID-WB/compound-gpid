# Mathematical and statistical functions in Stata

## Basic mathematical functions

Use `ln1p(x)` for ln(1 + x) and `expm1(x)` for exp(x) − 1 near zero.
For a positive divisor, `mod()` gives the remainder after rounding the quotient down.

```stata
display ln1p(1e-16)
display expm1(1e-16)
assert mod(-7, 3) == 2
assert abs(log(2) - ln(2)) < 1e-12
```

## Trigonometric functions

Angles are in radians. Argument order changes across languages. In Stata expressions
`atan2(y,x)` gives the angle of the point (x,y). In Mata use `atan2(x,y)`.
Check the positive vertical axis before using either for distances.

```stata
assert abs(atan2(1,0) - _pi/2) < 1e-12
mata: assert(abs(atan2(0,1) - pi()/2) < 1e-12)
```

## Random number generation

The second argument to `rnormal()` is the standard deviation. For variance four, use two.

```stata
version 19
clear
set seed 12345
set obs 10000
generate double e = rnormal(0, 2)
summarize e
display r(Var)
```

For positive rates, an exponential waiting time has mean one divided by the rate.
Use `runiformint()` for a die so both endpoints can occur.

```stata
version 19
set seed 1234
assert hazard_rate > 0 & hazard_rate < .
generate byte dice_roll = runiformint(1, 6)
generate double time_to_event = -ln(runiform()) / hazard_rate
```

## Probability distribution functions

Use upper tails directly to avoid subtracting nearly equal numbers.
For a two-sided t test use the absolute statistic. For a normal interval
supply the confidence level as a fraction.

```stata
generate double p_t = 2 * ttail(df, abs(t_statistic))
generate double p_chi = chi2tail(df, chi2_stat)
generate double z_crit = invnormal((1 + <confidence_level>) / 2)
generate double lower = mean - z_crit * se
generate double upper = mean + z_crit * se
```

### Inverting probabilities

`invnormal()` gives a quantile. In contrast, `invbinomial(n,k,p)` finds the
success probability and `invpoisson(k,p)` finds the mean that makes the
probability of at most k events equal to p. Check by substituting back.

```stata
scalar chance = invbinomial(10, 4, .5)
scalar rate4 = invpoisson(4, .5)
assert abs(binomial(10, 4, chance) - .5) < 1e-8
assert abs(poisson(rate4, 4) - .5) < 1e-8
assert abs(ttail(10, invttail(10, .1)) - .1) < 1e-8
```

## Matrix functions

Start with a symmetric positive definite matrix. Its eigenvectors are the columns of X.
The row vector V holds the eigenvalues. Both decompositions should recover A.

```stata
matrix A = (3, 1 \ 1, 3)
matrix symeigen X V = A
matrix B = X * diag(V) * X'
assert mreldif(A, B) < 1e-12
matrix L = cholesky(A)
matrix C = L * L'
assert mreldif(A, C) < 1e-12
matrix D = A * invsym(A)
matrix identity = I(2)
assert mreldif(D, identity) < 1e-12
```

When building a correlation matrix, omit the constant. Its variance is zero.

```stata
matrix accum R = var1 var2 var3, deviations nocons
matrix R = corr(R)
matrix list R
```

## Special functions

Keep large factorials on the log scale. For a positive integer n, Γ(n + 1) equals n!.

```stata
assert abs(lnfactorial(5) - ln(120)) < 1e-12
assert abs(lngamma(6) - lnfactorial(5)) < 1e-12
display comb(5, 2)
```

## Rounding functions

`int()` moves toward zero, `floor()` down and `ceil()` up. A tie in
`round()` goes to the larger value. Decimal inputs may fall just below a tie
in binary storage.

```stata
display round(2.5, 1)     // 3
display round(-2.5, 1)    // -2
display round(0.15, 0.1)  // .1, not .2
```

Use the second argument for the unit of rounding. Use the lower boundary
to label bins that include the left endpoint.

```stata
assert round(12.3, .5) == 12.5
generate double bin = 5 * floor(value / 5)
assert bin <= value & value < bin + 5 if !missing(value)
```

## Practical calculation patterns

Keep probabilities away from zero and one for the log odds. Check that the
range is positive before scaling a variable to the unit interval.

```stata
assert p > 0 & p < 1
generate double log_odds = logit(p)
generate double prob = invlogit(log_odds)
summarize value, meanonly
assert r(N) > 0 & r(max) > r(min)
generate double normalized = (value - r(min)) / (r(max) - r(min))
```
