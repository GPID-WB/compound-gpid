# Time Series Analysis in Stata

## The tsset Command

Use a unique numeric date per period, or per unit and period for panel
data. Formatting a number changes its display. Convert string dates first.

```stata
generate date = quarterly(datestr, "YQ")
assert !missing(date)
format date %tq
isid date
tsset date
```

For a new quarterly calendar starting in 1990, run the following in a fresh session.

```stata
// Setting up quarterly data from scratch
clear
set obs 100
generate quarter = tq(1990q1) + _n - 1
format quarter %tq
tsset quarter
```

## Lags, Leads and Differences

The remaining examples assume quarterly data declared with `tsset quarter`,
except for the panel example. Gaps create missing values. In Stata, missing
numbers compare greater than finite numbers, so explicitly guard comparisons.

```stata
generate double previous = L.gdp
generate double next_inflation = F.inflation
generate double change = D.gdp
generate double annual_change = S4.gdp
assert annual_change == gdp - L4.gdp if !missing(gdp, L4.gdp)
generate double growth = 100*change/previous if !missing(previous) & previous != 0
regress gdp L(1/4).gdp L.inflation
summarize D.gdp D.inflation
```

## ARIMA Models

Compare models on the same dependent variable and period. Differencing changes the response scale.

```stata
arima inv, ar(1)                    // AR(1)
arima inv, ma(1)                    // MA(1)
arima inv, ar(1) ma(1)             // ARMA(1,1)
arima D.inv, ar(1) ma(1)           // ARIMA(1,1,1)

arima inv income, ar(1/2) ma(1)
```

### Model Selection and Post-Estimation

```stata
// Compare models via information criteria
arima inv, ar(1)
estimates store ar1
arima inv, ar(1) ma(1)
estimates store arma11
estimates stats ar1 arma11

// Post-estimation
arima inv, ar(1) ma(1)
predict inv_fitted
predict inv_resid, residuals
// Both wntestq calls use the lag count as degrees of freedom, without subtracting the two fitted ARMA terms.
wntestq inv_resid
```

### Complete Workflow

Here 2023q1 begins a holdout period. Specify `y` to forecast GDP in levels. The default prediction from the differenced fit is a change.

```stata
tsset quarter
tsline gdp if quarter < tq(2023q1)
dfuller gdp if quarter < tq(2023q1), lags(4)
ac D.gdp if quarter < tq(2023q1)
pac D.gdp if quarter < tq(2023q1)
arima D.gdp if quarter < tq(2023q1), ar(1) ma(1)
predict double resid if e(sample), residuals
wntestq resid
predict double gdp_forecast, y dynamic(tq(2023q1))
```

## VAR Models

### Complete VAR Workflow

Use a fresh output folder. The orthogonalized responses depend on the ordering of the variables. Granger tests concern predictive content. They do not establish a causal effect.

```stata
varsoc inv inc cons                          // Lag selection
var inv inc cons, lags(1/2)                  // Estimate
varstable, graph                             // Stability check
vargranger                                   // Granger causality

// Impulse responses and FEVD
irf create results, step(20) set(myirf) replace
irf graph oirf, impulse(inc) response(inv cons)
irf table fevd, step(20)

// Forecasting
fcast compute f_, step(12)
fcast graph f_inv f_inc f_cons, observed
```

### VAR with Exogenous Variables and SVAR

```stata
version 19
clear
set obs 160
set seed 184
generate quarter = _n
tsset quarter
generate weather = rnormal()
generate supply = rnormal() + weather
generate sales = 0.6*supply + rnormal()
var supply sales, lags(1) exog(weather)

// A sales shock has no immediate effect on supply
matrix A = (1, 0 \ ., 1)
matrix B = (., 0 \ 0, .)
svar supply sales, lags(1) exog(weather) aeq(A) beq(B)
```

## Unit Root Tests

For the augmented Dickey–Fuller test the null is a unit root. Rejection depends on which deterministic terms and lag length are included. A failure to reject does not prove a unit root.

```stata
dfuller inv                         // Basic
dfuller inv, lags(4)                // Four lagged changes
dfuller inv, trend lags(4)          // With trend
```

### Phillips-Perron and DF-GLS

```stata
pperron inv, trend
dfgls inv, maxlag(8)
```

### Panel Unit Root Tests

This example uses a balanced panel. The Hadri test reverses the direction of the null relative to a unit-root test.

```stata
xtset company year
xtunitroot llc invest               // Levin-Lin-Chu
xtunitroot ips invest               // Im-Pesaran-Shin
xtunitroot fisher invest, dfuller lags(1)   // Fisher-type
xtunitroot hadri invest             // Hadri (H0: all panels stationary)
```

## Time Series Graphs

```stata
tsline inv                          // Basic
tsline inv inc cons                 // Multiple series

// With options
tsline inv, title("Investment") ytitle("Value") xlabel(, angle(45))

// ACF and PACF
ac gdp, lags(20)
pac gdp, lags(20)
```

## Forecasting

### Static vs Dynamic Forecasts

Fit only on observations before the cutoff. Static forecasts use actual
lagged values when available. Dynamic forecasts feed predictions back in
from the chosen date.

```stata
arima inv if quarter < tq(2023q1), ar(1) ma(1)
predict double inv_static
predict double inv_dynamic, dynamic(tq(2023q1))
```

### Forecasting Beyond Sample

For a complete series ending at the last observed quarter, use the same start for the forecast and its mean squared error. The square root is the forecast standard error. These illustrative 95% prediction intervals assume normal innovations and treat fitted parameters as fixed.

```stata
assert !missing(inv, quarter)
quietly summarize quarter, meanonly
local first = r(max) + 1
arima inv, ar(1)
tsappend, add(8)
predict double inv_forecast, dynamic(`first')
predict double inv_mse, mse dynamic(`first')
generate double upper = inv_forecast + invnormal(.975)*sqrt(inv_mse) if quarter >= `first'
generate double lower = inv_forecast - invnormal(.975)*sqrt(inv_mse) if quarter >= `first'
twoway (rarea lower upper quarter, color(red%20)) (tsline inv) ///
    (tsline inv_forecast if quarter >= `first', lpattern(dash))
```

### Exponential Smoothing

Illustrative smoothing parameters for quarterly observations.

```stata
tssmooth exponential sm_inv = inv, parms(0.3)
tssmooth dexponential ds_inv = inv, parms(0.3)
tssmooth shwinters hw_sales = sales, parms(0.3 0.1 0.2) period(4)
```

### Rolling Forecasts

This expanding window adds each actual observation before predicting the next quarter. Keep all four quarters of 2023 in the data. Let `predict` see the full history and restrict only the row saved by `replace`.

```stata
generate double inv_rolling = .
forvalues t = `=tq(2023q1)'/`=tq(2023q4)' {
    quietly arima inv if quarter < `t', ar(1)
    quietly predict double temp, dynamic(`t')
    replace inv_rolling = temp if quarter == `t'
    drop temp
}
```

### Forecast Evaluation

Evaluate the predictions above only where outcomes were observed.

```stata
generate double forecast_error = inv - inv_rolling
generate double ae = abs(forecast_error)
generate double sq_error = forecast_error^2
summarize ae, meanonly
display "MAE = " r(mean)
summarize sq_error, meanonly
display "RMSE = " sqrt(r(mean))
```

## Seasonality

### Seasonal Adjustment

For a complete set of years and a linear trend, center the fitted quarter
effects across the four seasons. Subtract just those effects to retain the
mean and trend. A four-period difference is a separate transformation.

```stata
ac sales, lags(36)
generate byte season = quarter(dofq(quarter))
tabulate season, generate(q)
```

```stata
regress sales q2 q3 q4 trend
generate double seasonal = _b[q2]*q2 + _b[q3]*q3 + _b[q4]*q4 ///
    - (_b[q2]+_b[q3]+_b[q4])/4 if e(sample)
generate double sales_sa = sales - seasonal
generate double sales_sd = S4.sales
```

### Seasonal ARIMA

This specification combines one ordinary and one seasonal autoregressive term. Assess the need for differencing separately.

```stata
arima sales, arima(1,0,0) sarima(1,0,0,4)
```
