# Structural equation models and factor analysis in Stata

## The sem command

Stata treats initial capitals as unobserved variables by default. Keep observed variable names lowercase here. The first equation estimates the slope of y on each predictor holding the other fixed. The second estimates how a common factor relates to three indicators.

```stata
// Equivalent to: regress y x1 x2
sem (y <- x1 x2)

// Latent factor F measured by indicators x1, x2, x3
sem (F -> x1 x2 x3)
```

## Confirmatory factor analysis (CFA)

Here the indicators were generated from two correlated factors. The data hold only the indicators when the model is fit. Check the fitted correlation before constraining it to zero. The likelihood-ratio test compares the two nested models on the same rows.

```stata
version 19
clear
set seed 897
set obs 1200
generate double spatial = rnormal()
generate double recall = 0.6*spatial + 0.8*rnormal()
forvalues j = 1/4 {
    generate double map`j' = (0.8 + 0.2*`j')*spatial + rnormal()
    generate double word`j' = (1.1 - 0.1*`j')*recall + rnormal()
}
drop spatial recall

* Compare the standardized factor correlation with the simulated 0.6.
sem (Space -> map1 map2 map3 map4) (Memory -> word1 word2 word3 word4), standardized
estimates store correlated
sem (Space -> map1 map2 map3 map4) (Memory -> word1 word2 word3 word4), cov(Space*Memory@0)
lrtest correlated .
```

### Single factor and scale

Continue with the map items above. One loading fixed to one sets the scale. Alternatively set the factor variance to one. For an isolated factor with uncorrelated errors, three nonzero loadings can identify the model but leave no spare covariance information for a fit test. Four indicators give a way to check the restrictions.

```stata
sem (Space -> map1@1 map2 map3 map4), standardized
estat gof, stats(all)
sem (Space -> map1 map2 map3 map4), variance(Space@1)
```

## Measurement models

Shared labels constrain loadings to equality. Consider this only if the items use comparable scales. A positive number of degrees of freedom alone cannot guarantee identification.

```stata
sem (F -> x1@a x2@a x3 x4), variance(F@1)
estat framework
```

## Structural models

Here three indicators measure job satisfaction and three measure performance. The last path relates the two factors. A fitted path alone gives no evidence about the direction of causation.

```stata
// Measurement + structural: JobSat predicts Performance
sem (JobSat -> sat1 sat2 sat3) ///
    (Performance -> perf1 perf2 perf3) ///
    (Performance <- JobSat), ///
    standardized
```

## Mediation and indirect effects

In this linear model without an interaction, the product of two slopes gives the indirect path. The sum of the direct and indirect paths is the total. Separating these paths causally requires assumptions about confounding and timing.

```stata
// Training -> Motivation -> Performance
sem (motivation <- training) ///
    (performance <- training motivation)

// Test indirect, direct, and total effects
nlcom (indirect: _b[motivation:training] * _b[performance:motivation]) ///
      (direct: _b[performance:training]) ///
      (total: _b[motivation:training] * _b[performance:motivation] + _b[performance:training])
```

```stata
estat teffects
nlcom (sobel: _b[motivation:training] * _b[performance:motivation]), post
test sobel = 0
```

For two mediators, use the names in the fitted equations. Allow correlated residuals when the specification calls for them.

```stata
sem (skills <- training) (motivation <- training) ///
    (performance <- training skills motivation), cov(e.skills*e.motivation)
estat teffects
nlcom (via_skills: _b[skills:training] * _b[performance:skills]) ///
      (via_motivation: _b[motivation:training] * _b[performance:motivation])
```

### Bootstrap confidence intervals

For independent, complete rows, resample the product itself. Fitting a model with bootstrap standard errors and then calling `nlcom` still uses a linear approximation for the product.

```stata
version 19
set seed 123
assert !missing(training, motivation, performance)
bootstrap indirect=(_b[motivation:training]*_b[performance:motivation]), reps(1000): ///
    sem (motivation <- training) (performance <- training motivation)
estat bootstrap, percentile
```

## Model fit statistics

Compare candidate models on the same items and sample. Use fit statistics together with the residuals and the substantive model. A modification index suggests a restriction worth investigating. It cannot supply a reason to change the model.

```stata
sem (F -> x1 x2 x3 x4 x5 x6)
estimates store model1
sem (F1 -> x1 x2 x3) (F2 -> x4 x5 x6)
estimates store model2
estimates stats model1 model2
estat gof, stats(all)
estat mindices
```

## Exploratory factor analysis

Use the same six items. Compare the fit of one and two factors by maximum likelihood. Check for boundary estimates before interpreting the comparison. For standardized items, one minus the uniqueness gives the share of variance attributed to common factors.

```stata
factor x1 x2 x3 x4 x5 x6, ml factors(2)
estat factors, factors(2)
screeplot
```

Principal components use total variance. Their scores are linear combinations of the observed items.

```stata
pca x1 x2 x3 x4 x5 x6
screeplot
estat loadings
predict pc1 pc2, score
```

## Factor rotation methods

The first rotation constrains the factors to be uncorrelated. The second lets them correlate. Check the rotation label. In Stata `oblimin` alone is orthogonal. After the oblique rotation, compare the correlations between factors with the correlations of items and factors.

```stata
factor x1 x2 x3 x4 x5 x6, factors(2)
rotate, varimax
rotate, oblique oblimin
estat common          // Factor correlations
estat structure       // Item-factor correlations
estat rotatecompare
predict f1 f2, bartlett
```

## Reliability analysis

Suppose five items use a 1 to 5 scale and only the third runs in the opposite direction. Reverse it once, then keep that coding with `asis`. Here the mean score requires all five responses. With incomplete items choose and report a rule before computing a score.

```stata
foreach item of varlist sat1 sat2 sat3 sat4 sat5 {
    assert inrange(`item', 1, 5) if !missing(`item')
}
generate byte sat3_rev = 6 - sat3
local items sat1 sat2 sat3_rev sat4 sat5
alpha `items', asis item detail casewise
egen double satisfaction = rowmean(`items') if !missing(sat1, sat2, sat3, sat4, sat5)
```

An item-rest correlation compares one item with the remaining scale. A high alpha alone cannot establish that the items measure one factor.
