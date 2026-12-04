# Spatial Analysis in Stata

Every command below follows the Stata manual's Sp entries (`help sp_intro`). Where Sp has no command for a
method, the text says so instead of naming one.

## Contents

- [Spatial Data Structures](#spatial-data-structures)
- [Creating and Managing Shapefiles](#creating-and-managing-shapefiles)
- [Spatial Weights Matrices](#spatial-weights-matrices)
- [Spatial Autocorrelation](#spatial-autocorrelation)
- [Spatial Regression Models](#spatial-regression-models)
- [The spregress Command](#the-spregress-command)
- [Geographic Visualization](#geographic-visualization)
- [Distance Calculations](#distance-calculations)
- [Spatial Panel Data](#spatial-panel-data)
- [Geospatial File Formats](#geospatial-file-formats)
- [Practical Examples](#practical-examples)

---

## Spatial Data Structures

Stata organizes spatial data into two linked datasets:

1. **Attribute Data** -- regular .dta with variables for analysis
2. **Spatial Data** -- coordinate/shape information (_shp.dta file)

### The spset Command

Links attribute data to spatial coordinate data. `spset` takes no `using`: data made by `spshape2dta` are
already set and linked to their `_shp.dta` file.

```stata
* Check current spatial settings
spset

* Relink the shapefile after a break
spset, modify shpfile(county_shp)

* Point data from coordinates: x (longitude) first, then y (latitude)
spset id, coord(longitude latitude) coordsys(latlong, kilometers)
```

---

## Creating and Managing Shapefiles

### Loading Shapefiles

```stata
* spshape2dta translates county_boundaries.shp and .dbf, in the current folder
spshape2dta county_boundaries, replace saving(county_sp)
* Creates: county_sp.dta (attributes) + county_sp_shp.dta (coordinates)

use county_sp, clear
spset
```

The older `shp2dta` (SSC) writes files for `spmap`; the Sp commands read the pair of files that `spshape2dta`
writes.

### Creating Point Data from Coordinates

```stata
clear
input id latitude longitude population
1 40.7128 -74.0060 8336817
2 34.0522 -118.2437 3979576
end

spset id, coord(longitude latitude) coordsys(latlong, kilometers)
save city_points, replace
```

### Merging Attribute Data with Shapefiles

Count the matched and unmatched rows, and assert what you expect, before any row is dropped (P10).

```stata
use county_sp, clear
merge 1:1 county_id using socioeconomic_data
tabulate _merge                  // counts of matched and unmatched rows
assert _merge == 3               // or state which unmatched rows are expected, and why
drop _merge
spset                            // the link to county_sp_shp.dta is kept
```

---

## Spatial Weights Matrices

Define neighborhood structure and strength of spatial relationships. Element w[i,j] indicates the relationship between observations i and j. Diagonal is always zero.

`spmatrix create` normalizes spectrally by default (largest eigenvalue 1); add `normalize(row)` for rows that
sum to 1.

### Contiguity-Based Weights

Contiguity needs data linked to a shapefile.

```stata
* Rook contiguity (shared border only)
spmatrix create contiguity W_rook, rook normalize(row)

* Queen contiguity (shared border or vertex): the default
spmatrix create contiguity W, normalize(row)

* Summarize the weights matrix; generate() stores each unit's number of neighbors
spmatrix summarize W, generate(n_neighbors)
```

### Distance-Based Weights

`spmatrix create idistance` sets w[i,j] to 1/distance, with distances in the units that `spset` reports. Its
only option of its own is `vtruncate(#)`, which sets w[i,j] to 0 when 1/distance is # or less.

```stata
* Inverse distance (weight decreases with distance)
spmatrix create idistance W_dist, normalize(row)

* Distance cut-off: units at <cutoff> or farther get weight 0, in the units spset reports
local cutoff <cutoff>
spmatrix create idistance W_band, vtruncate(`=1/`cutoff'') normalize(row)
```

Sp has no option for k nearest neighbors or for another decay, such as 1/distance squared: build such a
matrix in Mata and load it with `spmatrix spfrommata`, as below.

### Custom Weights in Mata

`spmatrix spfrommata` takes a Mata matrix and a Mata vector of the `_ID` values, in the order of the rows.

```stata
mata:
    n = st_nobs()
    W_custom = J(n, n, 0)
    for (i=1; i<=n; i++) {
        for (j=1; j<=n; j++) {
            if (i != j & abs(i-j) <= 5) W_custom[i,j] = 1/(abs(i-j))
        }
    }
    id = st_data(., "_ID")
end

spmatrix spfrommata W_custom = W_custom id, normalize(row)
```

### Normalization Options

```stata
spmatrix create contiguity W_raw, normalize(none)       // no normalization
spmatrix create contiguity W_norm, normalize(row)       // rows sum to 1
spmatrix create contiguity W_spec                       // spectral norm, the default
```

### Inspecting Weights in Mata

```stata
spmatrix matafromsp W_mata id = W
mata: W_mata[1..10, 1..10]
```

---

## Spatial Autocorrelation

### Moran's I

Global measure of spatial autocorrelation. Range: -1 (dispersion) to +1 (clustering). I=0 means random spatial pattern.

`estat moran` runs after `regress` and tests the residuals; it reports a chi-squared test, not the I statistic.
To test one variable, regress it on a constant, so that the residuals are the variable less its mean.
`estat moran` offers no permutation inference.

```stata
spmatrix create contiguity W, normalize(row)

* Test single variable
regress unemployment
estat moran, errorlag(W)

* Test the residuals of a model, against two matrices at once
regress unemployment income education
estat moran, errorlag(W) errorlag(W_dist)
```

### Geary's C

Alternative to Moran's I based on differences rather than covariance. C<1 = positive autocorrelation, C=1 = none, C>1 = negative.

Sp has no command for Geary's C.

### Local Indicators of Spatial Association (LISA)

Identifies spatial clusters and outliers at the local level.

Sp has no command for local statistics or their tests. `spgenerate` makes the spatial lag W*x, from which the
quadrants of a Moran scatterplot follow; a quadrant alone is not a test of a local cluster.

```stata
summarize income
generate z_income = (income - r(mean)) / r(sd)
spgenerate Wz_income = W*z_income          // W row-normalized

* Classify: High-High, Low-Low, High-Low, Low-High
generate str9 cluster_type = ""
replace cluster_type = "High-High" if z_income > 0 & Wz_income > 0
replace cluster_type = "Low-Low" if z_income < 0 & Wz_income < 0
replace cluster_type = "High-Low" if z_income > 0 & Wz_income < 0
replace cluster_type = "Low-High" if z_income < 0 & Wz_income > 0
```

---

## Spatial Regression Models

### Model Summary Table

| Model | Specification | When to Use | Stata Command |
|-------|--------------|-------------|---------------|
| **OLS** | y = Xb + e | No spatial dependence | `regress` |
| **SAR** | y = rWy + Xb + e | Spillovers in outcome | `spregress, ml dvarlag(W)` |
| **SEM** | y = Xb + u; u = lWu + e | Spatial error correlation | `spregress, ml errorlag(W)` |
| **SDM** | y = rWy + Xb + WXt + e | Spillovers in X and y | `spregress, ml dvarlag(W) ivarlag(W: ...)` |
| **SLX** | y = Xb + WXt + e | Spillovers only in X | `spregress, ml ivarlag(W: ...)` |
| **SAC** | y = rWy + Xb + u; u = lWu + e | Both lag and error | `spregress, ml dvarlag(W) errorlag(W)` |

### When to Use Which

- **SAR (Spatial Lag):** Theory suggests spatial spillovers in outcome (e.g., regional growth, disease spread)
- **SEM (Spatial Error):** Spatial pattern in residuals from omitted variables; main interest is in beta, not spatial process
- **SDM (Spatial Durbin):** Both own and neighbors' characteristics matter; theory unclear about mechanism; can test down to SAR or SEM

### Tests for Model Selection

Sp has no Lagrange multiplier tests. Test the OLS residuals with `estat moran`, then compare the spatial models:
`lrtest` for nested models fitted by `ml` with the default `vce(oim)`, and `estat ic`.

```stata
regress income education unemployment poverty
estat moran, errorlag(W)

spregress income education unemployment poverty, ml dvarlag(W)
estimates store sar
spregress income education unemployment poverty, ml dvarlag(W) ///
    ivarlag(W: education unemployment poverty)
estimates store sdm
lrtest sar sdm            // SAR is SDM with the ivarlag() terms at zero
```

**Decision rule:**
1. Moran test of the OLS residuals not significant -> OLS
2. Otherwise fit SDM, and test down to SAR (`lrtest`, or `test` of the `ivarlag()` terms)
3. Compare SAR, SEM and SDM with `estat ic`

---

## The spregress Command

### Syntax

```stata
spregress depvar indepvars [if] [in], {gs2sls | ml} [options]
```

### Key Options

**Spatial structure:**
- `dvarlag(spmatrix)` -- spatial lag of dependent variable (SAR)
- `errorlag(spmatrix)` -- spatial lag of errors (SEM)
- `ivarlag(spmatrix: varlist)` -- spatial lag of independent variables (SLX)

**Estimation method:** one of the two is required; there is no default.
- `ml` -- maximum likelihood
- `gs2sls` -- generalized spatial 2SLS; `heteroskedastic` treats the errors as heteroskedastic

**Standard errors** (with `ml`):
- `vce(oim)` -- observed information matrix (default)
- `vce(robust)` -- heteroskedasticity-robust

`spregress` has no `vce(cluster)`.

### All Model Specifications

```stata
* SAR
spregress y x1 x2 x3, ml dvarlag(W)

* SEM
spregress y x1 x2 x3, ml errorlag(W)

* SDM
spregress y x1 x2 x3, ml dvarlag(W) ivarlag(W: x1 x2 x3)

* SAC/SARAR (can use different W matrices)
spregress y x1 x2 x3, ml dvarlag(W1) errorlag(W2)

* SLX
spregress y x1 x2 x3, ml ivarlag(W: x1 x2 x3)
```

### Direct, Indirect, and Total Effects

In spatial lag models, a change in X produces feedback effects through the spatial multiplier, so the impact is not simply beta.

```stata
spregress income education unemployment, ml dvarlag(W)
estat impact education unemployment

* Direct effect: impact on unit i from change in i's own X
* Indirect effect: spillover from neighbors' X changes
* Total effect: Direct + Indirect
```

### Post-Estimation

```stata
* Impact measures (for models with spatial lag)
estat impact [varlist]

* Information criteria (not after gs2sls)
estat ic

* Predictions
predict yhat                    // reduced-form mean, the default
predict resid, residuals

* Marginal effects
margins, dydx(*)

* Test spatial parameters (names from spregress ..., coeflegend)
test _b[W:y] = 0        // spatial lag, after dvarlag(W)
test _b[W:e.y] = 0      // spatial error, after errorlag(W)
```

### Comprehensive Model Comparison Example

```stata
use county_sp, clear
spmatrix create contiguity W, normalize(row)

* OLS baseline
regress income education unemployment poverty
estimates store m1_ols
estat moran, errorlag(W)

* SAR
spregress income education unemployment poverty, ml dvarlag(W) vce(robust)
estimates store m2_sar
estat impact

* SEM
spregress income education unemployment poverty, ml errorlag(W) vce(robust)
estimates store m3_sem

* SDM
spregress income education unemployment poverty, ///
    ml dvarlag(W) ivarlag(W: education unemployment poverty) vce(robust)
estimates store m4_sdm
estat impact

* Compare all models (star and se cannot be combined)
estimates table m1_ols m2_sar m3_sem m4_sdm, ///
    star stats(N ll aic bic) b(%9.3f)

* LR test of nested models: refit with the default vce(oim)
quietly spregress income education unemployment poverty, ml dvarlag(W)
estimates store m2_sar_oim
quietly spregress income education unemployment poverty, ///
    ml dvarlag(W) ivarlag(W: education unemployment poverty)
estimates store m4_sdm_oim
lrtest m2_sar_oim m4_sdm_oim
```

---

## Geographic Visualization

### spmap (user-written)

Install once, at the Stata prompt with `repado` active, never in a do-file (see `stata-shared`):

```stata
ssc install spmap
ssc install shp2dta
```

### Choropleth Maps

```stata
* Quantile classification
spmap income using county_shp, id(county_id) ///
    clmethod(quantile) clnumber(5) fcolor(Blues)

* Custom breaks
spmap income using county_shp, id(county_id) ///
    clmethod(custom) clbreaks(0 20000 40000 60000 80000 100000) ///
    legend(title("Income ($)"))
```

### Classification Methods

```stata
spmap y using shp, id(_ID) clmethod(quantile) clnumber(5)   // equal counts per class
spmap y using shp, id(_ID) clmethod(eqint) clnumber(5)      // equal intervals
spmap y using shp, id(_ID) clmethod(natural) clnumber(5)    // Jenks natural breaks
spmap y using shp, id(_ID) clmethod(stdev)                  // standard deviations
spmap y using shp, id(_ID) clmethod(custom) clbreaks(0 10 20 30 40 50)
```

### Color Schemes

```stata
spmap y using shp, id(_ID) fcolor(Blues)    // sequential
spmap y using shp, id(_ID) fcolor(RdBu)     // diverging
spmap y using shp, id(_ID) fcolor(Set1)     // categorical
spmap y using shp, id(_ID) fcolor(Grays)    // grayscale
```

### Small Multiple Maps

```stata
foreach var in income education unemployment {
    spmap `var' using county_shp, id(county_id) ///
        clmethod(quantile) clnumber(5) ///
        title("`var'") saving(`var'_map, replace)
}
graph combine income_map.gph education_map.gph unemployment_map.gph, rows(1)
```

### Point Overlays and Labels

```stata
* Points on a polygon map
spmap using county_shp, id(county_id) ///
    point(data(city_points) xcoord(longitude) ycoord(latitude) ///
          by(population) fcolor(red) size(*0.5))

* Labels
spmap income using county_shp, id(county_id) ///
    label(data(county_sp) xcoord(_CX) ycoord(_CY) ///
          label(county_name) size(*0.5))
```

---

## Distance Calculations

### Using spmatrix for Distance

```stata
* Inverse distance
spmatrix create idistance W_dist, normalize(row)

* Distance cut-off: units at <cutoff> or farther get weight 0, in the units spset reports
local cutoff <cutoff>
spmatrix create idistance W_band, vtruncate(`=1/`cutoff'') normalize(row)
```

Sp has no k-nearest-neighbor option; see [Custom Weights in Mata](#custom-weights-in-mata).

### Geodetic vs. Planar Distance

```stata
* For lat/long: distances on the sphere, in kilometers or miles
spset county_id, coord(longitude latitude) coordsys(latlong, kilometers)
spmatrix create idistance W_geo, normalize(row)

* For projected coordinates (meters): planar distances, in meters
spset county_id, coord(x_meters y_meters) coordsys(planar)
spmatrix create idistance W_planar, normalize(row)
```

### Distance Decay Options

`spmatrix create idistance` uses 1/distance only. For 1/distance squared or an exponential decay, build the
matrix in Mata, as below.

### Custom Exponential Decay in Mata

```stata
mata:
    X = st_data(., ("_CX", "_CY"))           // planar coordinates
    n = rows(X)
    D = J(n, n, 0)
    for (i=1; i<=n; i++) {
        for (j=1; j<=n; j++) D[i,j] = sqrt(sum((X[i,.] - X[j,.]):^2))
    }
    alpha = <decay_rate>                    // per unit of distance
    W_exp = exp(-alpha :* D)
    _diag(W_exp, 0)
    id = st_data(., "_ID")
end
spmatrix spfrommata W_exp = W_exp id, normalize(row)
```

### Haversine Distance in Mata

```stata
mata:
    function haversine(lat1, lon1, lat2, lon2) {
        R = 6371  // Earth radius in km
        lat1_rad = lat1 * pi() / 180
        lat2_rad = lat2 * pi() / 180
        dLat = (lat2 - lat1) * pi() / 180
        dLon = (lon2 - lon1) * pi() / 180
        a = sin(dLat/2)^2 + cos(lat1_rad) * cos(lat2_rad) * sin(dLon/2)^2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        return(R * c)
    }
end
```

---

## Spatial Panel Data

Combines spatial (N units) and temporal (T periods) dimensions. `spxtregress` needs a strongly balanced panel
(`spbalance` checks and makes one), and the weights matrix is built from one period.

### Setup

```stata
use county_panel, clear
xtset county_id year           // panel structure
spbalance                       // reports whether the panel is strongly balanced
spset county_id                 // spatial structure
spmatrix create contiguity W if year == <first_year>, normalize(row)
```

### spxtregress Models

`fe` or `re` is required. With `fe`, `i.year` is not allowed together with `dvarlag()` or `errorlag()`;
with `re`, it is.

```stata
* Spatial lag with unit fixed effects
spxtregress income education unemployment, fe dvarlag(W)

* Time effects: with re
spxtregress income education unemployment i.year, re dvarlag(W)

* Random effects spatial lag
spxtregress income education unemployment, re dvarlag(W)

* Spatial error with fixed effects
spxtregress income education unemployment, fe errorlag(W)

* Spatial Durbin panel
spxtregress income education unemployment, ///
    fe dvarlag(W) ivarlag(W: education unemployment)
```

### Complete Spatial Panel Example

```stata
use county_panel, clear
xtset county_id year
spset county_id
spmatrix create contiguity W if year == <first_year>, normalize(row)

* Standard panel FE (baseline)
xtreg income education unemployment poverty, fe
estimates store panel_fe

* Spatial lag FE
spxtregress income education unemployment poverty, fe dvarlag(W)
estimates store sp_lag_fe

* Spatial error FE
spxtregress income education unemployment poverty, fe errorlag(W)
estimates store sp_err_fe

* Spatial Durbin FE
spxtregress income education unemployment poverty, ///
    fe dvarlag(W) ivarlag(W: education unemployment poverty)
estimates store sp_dur_fe

* With time effects (re; fe does not allow i.year with dvarlag())
spxtregress income education unemployment poverty i.year, re dvarlag(W)
estimates store sp_lag_re_time
testparm i.year

* Compare
estimates table panel_fe sp_lag_fe sp_err_fe sp_dur_fe, ///
    star stats(N ll aic bic) b(%9.3f)

* Spillover effects
estimates restore sp_lag_fe
estat impact education unemployment poverty
```

### Spatial Panel Diagnostics

`estat moran` runs after `regress` only: test each year's cross-section.

```stata
levelsof year, local(years)
foreach t of local years {
    quietly regress income education unemployment poverty if year == `t'
    estat moran, errorlag(W)
}
```

---

## Geospatial File Formats

### Shapefile (.shp)

Components: `.shp` (geometry), `.dbf` (attributes), `.shx` (index), `.prj` (projection)

```stata
spshape2dta county_boundaries, replace saving(county_sp)
* Creates: county_sp.dta + county_sp_shp.dta

use county_sp, clear
describe
use county_sp_shp, clear
describe
summarize _X _Y
```

### GeoJSON / KML

Convert externally first, then import:
```stata
* Use ogr2ogr (GDAL) in terminal:
* ogr2ogr -f "ESRI Shapefile" output.shp input.geojson
* Then: spshape2dta output, replace saving(geo_data)
```

### CSV with Coordinates (Point Data)

```stata
import delimited "locations.csv", clear
spset id, coord(longitude latitude) coordsys(latlong, kilometers)
spmatrix create idistance W, normalize(row)
spregress value predictor1 predictor2, ml dvarlag(W)
```

### Coordinate Systems

```stata
* Latitude/Longitude (WGS84): longitude is x, latitude is y
spset county_id, coord(lon lat) coordsys(latlong, kilometers)

* Projected coordinates (meters)
spset county_id, coord(x_meters y_meters) coordsys(planar)
```

---

## Practical Examples

### Example 1: County Income Analysis (Full Workflow)

```stata
use county_sp, clear              // made by spshape2dta, linked to county_sp_shp.dta
spmatrix create contiguity W, normalize(row)

* Test for spatial autocorrelation
regress income
estat moran, errorlag(W)

* Visualize
spmap income using county_sp_shp, id(_ID) ///
    clmethod(quantile) clnumber(5) fcolor(YlOrRd) ///
    legend(title("Median Income"))

* OLS baseline + residual test
regress income education unemployment poverty
estimates store ols
estat moran, errorlag(W)

* Spatial lag model
spregress income education unemployment poverty, ml dvarlag(W) vce(robust)
estimates store sar
estat impact education unemployment poverty

* Compare OLS, SAR, SEM, SDM
spregress income education unemployment poverty, ml errorlag(W) vce(robust)
estimates store sem

spregress income education unemployment poverty, ///
    ml dvarlag(W) ivarlag(W: education unemployment poverty) vce(robust)
estimates store sdm

estimates table ols sar sem sdm, star stats(N ll aic bic) b(%9.3f)

* Moran scatterplot quadrants (not a local test)
summarize income
generate z_income = (income - r(mean)) / r(sd)
spgenerate Wz_income = W*z_income
generate cluster_type = 1 if z_income > 0 & Wz_income > 0
replace cluster_type = 2 if z_income < 0 & Wz_income < 0
replace cluster_type = 3 if z_income > 0 & Wz_income < 0
replace cluster_type = 4 if z_income < 0 & Wz_income > 0
label define cluster_lbl 1 "High-High" 2 "Low-Low" 3 "High-Low" 4 "Low-High"
label values cluster_type cluster_lbl

spmap cluster_type using county_sp_shp, id(_ID) ///
    clmethod(unique) fcolor(red blue yellow green) ///
    legend(title("Spatial Clusters"))
```

### Example 2: Housing Prices with Distance Decay

```stata
spset id, coord(lon lat) coordsys(latlong, kilometers)

* Inverse distance weights (distances on the sphere, in kilometers)
spmatrix create idistance W_inv, normalize(row)

* OLS vs spatial lag
regress price sqft bedrooms distance_cbd
estimates store ols

spregress price sqft bedrooms distance_cbd, ml dvarlag(W_inv)
estimates store sar_inv

estimates table ols sar_inv, star stats(N ll aic)
estat impact sqft bedrooms distance_cbd
```

---

## Best Practices

### Choosing Weights Matrices

- **Contiguity:** administrative boundaries with clear neighbors
- **Distance:** point data or when distance matters theoretically
- **K-nearest neighbors:** ensures uniform neighbor count; built in Mata, since Sp has no option for it
- **Distance cut-offs:** specific geographic range of influence (`vtruncate()`)
- Always test multiple specifications and compare AIC

```stata
foreach w in W1 W2 W3 {
    quietly spregress y x1 x2, ml dvarlag(`w')
    estat ic
}
```

### Model Selection Workflow

1. Estimate OLS
2. Test residuals: `estat moran, errorlag(W)` after `regress`
3. If significant, estimate SAR, SEM, SDM
4. Compare with `estat ic` (AIC/BIC)
5. For lag models, always report `estat impact`

### Robustness Checks

```stata
* Vary the weights matrix
foreach w in W W_dist W_band {
    quietly spregress y x1 x2, ml dvarlag(`w')
    estimates store model_`w'
}
estimates table model_*, star stats(N ll aic)
```

### Common Pitfalls

- Forgetting that `spmatrix create` normalizes spectrally unless `normalize(row)` is given
- Mixing coordinate systems (lat/lon vs. projected), or giving latitude as x in `coord()`
- Reporting only beta without direct/indirect effects for SAR models
- Not testing OLS residuals for spatial autocorrelation before using spatial models
- Missing data creates holes in spatial structure -- check with `misstable summarize`

### Reporting Spatial Results

Always include:
- Spatial parameter (rho or lambda) with SE
- Direct, indirect, total effects (for lag models)
- Moran test results
- Weights matrix specification + average neighbors
- AIC/BIC for model comparison

### User-Written Packages

Install once, at the Stata prompt with `repado` active, never in a do-file (see `stata-shared`):

```stata
ssc install spmap       // choropleth maps
ssc install shp2dta     // shapefile conversion
ssc install spwmatrix   // additional weights options
ssc install splagvar    // spatial lag variables
```
