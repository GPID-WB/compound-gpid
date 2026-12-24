# Spatial analysis in Stata

## Spatial data structures

For points, one row per place and a pair of coordinates can suffice. For polygons, keep the attributes and the linked shape file together. Use `spset` to see the current declaration. The examples below are separate starting points unless a section says to continue.

### Point data

Start from a file with one unique id per location. Longitude comes first in `coord()`. Check signs and plausible ranges as well as units. Do not label projected coordinates as degrees.

```stata
isid id
assert inrange(longitude, -180, 180) & inrange(latitude, -90, 90)
spset id, coord(longitude latitude) coordsys(latlong, kilometers)
spset
```

### Creating and managing shapefiles

Use a new output name. The following command reads the boundary and attribute files in the working directory and links the two output datasets. The generated `_ID` links the shapes. Match external data by the actual county identifier.

```stata
spshape2dta county_boundaries, saving(county_sp)
use county_sp, clear
spset
isid _ID
isid county_id
```

```stata
use county_sp, clear
merge 1:1 county_id using socioeconomic_data
tabulate _merge                  // counts of matched and unmatched rows
assert _merge == 3               // or state which unmatched rows are expected, and why
drop _merge
spset                            // the link to county_sp_shp.dta is kept
```

## Spatial weights matrices

A row describes the weights that a place gives to other places. Keep the unit identifiers with the matrix. By default Stata uses spectral normalization. With row normalization, rows with neighbors sum to one. Check for places with no neighbors before interpreting a weighted average.

### Contiguity

Continue with the polygons. A corner alone counts under the default rule. The rook rule requires a common edge.

```stata
* Rook contiguity (shared border only)
spmatrix create contiguity W_rook, rook normalize(row)

* Queen contiguity (shared border or vertex): the default
spmatrix create contiguity W, normalize(row)

* Summarize the weights matrix; generate() stores each unit's number of neighbors
spmatrix summarize W, generate(n_neighbors)
```

### Distance

Check the coordinate system in the source metadata. A linked shape file can be declared planar even when coordinates are in degrees. For longitude and latitude in degrees only, run `spset, modify coordsys(latlong, kilometers)` before computing distances. Keep projected coordinates planar and use their own units.

An inverse-distance matrix gives closer places more weight. Set a positive cutoff in the distance units shown by `spset`. Check the resulting matrix. In the tested Stata release `vtruncate()` compares the inverse distance with its argument before normalization. A rounded reciprocal can retain ties. The small relative adjustment below excludes ties and also distances within about one part per billion just below the cutoff. Check the closest distances when that distinction matters.

```stata
* Inverse distance (weight decreases with distance)
spmatrix create idistance W_dist, normalize(row)

* Distance cut-off: units at <cutoff> or farther get weight 0, in the units spset reports
local cutoff <cutoff>
assert `cutoff' > 0 & `cutoff' < .
spmatrix create idistance W_band, vtruncate(`=1/`cutoff'*(1+1e-9)') normalize(row)
```

### Inspecting weights in Mata

Check that the diagonal is zero. Here the design requires at least one neighbor per unit. Investigate a failed check before choosing another rule.

```stata
spmatrix matafromsp weights ids = W
mata: assert(all(diagonal(weights) :== 0))
mata: assert(all(abs(rowsum(weights) :- 1) :< 1e-8))
```

### Custom exponential decay in Mata

For a single cross section in planar coordinates, use the same row order for coordinates and IDs. Specify a positive decay rate per unit of distance. This builds a dense matrix, so memory grows with the square of the number of places.

```stata
mata:
    X = st_data(., ("_CX", "_CY"))           // planar coordinates
    n = rows(X)
    D = J(n, n, 0)
    for (i=1; i<=n; i++) {
        for (j=1; j<=n; j++) D[i,j] = sqrt(sum((X[i,.] - X[j,.]):^2))
    }
    alpha = <decay_rate>                    // per unit of distance
    assert(alpha>0 & alpha<.)
    W_exp = exp(-alpha :* D)
    _diag(W_exp, 0)
    id = st_data(., "_ID")
end
spmatrix spfrommata W_exp = W_exp id, normalize(row)
```

## Spatial autocorrelation

### Moran's I

`estat moran` reports a test of residual spatial dependence. The reported chi-squared statistic is not Moran's I. The first regression removes just the mean. The second also removes the fitted component from the covariates. The two matrices must already exist.

```stata
regress unemployment
estat moran, errorlag(W)
regress unemployment income education
estat moran, errorlag(W) errorlag(W_dist)
```

### Local patterns

A scatterplot quadrant compares a standardized value with its neighbors' weighted average. These labels alone cannot establish statistical significance. Leave observations on an axis unclassified.

```stata
assert !missing(income)
summarize income
assert r(sd) > 0 & r(sd) < .
generate double z_income = (income - r(mean)) / r(sd)
spgenerate Wz_income = W*z_income
assert !missing(z_income, Wz_income)
generate str9 quadrant = ""
replace quadrant = "High-High" if z_income > 0 & Wz_income > 0
replace quadrant = "Low-Low" if z_income < 0 & Wz_income < 0
replace quadrant = "High-Low" if z_income > 0 & Wz_income < 0
replace quadrant = "Low-High" if z_income < 0 & Wz_income > 0
```

## Spatial regression models

### The spregress command

Choose the mechanism before looking at a residual test. A lag of the outcome allows feedback across places. A lag of a predictor allows effects from other places. An error lag models correlated disturbances. For the fourth example provide two matrices on the same places. With few places, the reported standard errors can understate uncertainty.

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

### Testing nested models

The spatial lag model (SAR) restricts the coefficients on the lagged predictors of the spatial Durbin model (SDM) to zero. A likelihood-ratio test compares these restrictions on the same observations using maximum likelihood and the default variance estimate.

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

### Direct, indirect and total effects

With feedback, one coefficient cannot summarize the response. `estat impact` averages the own-place response and the spillovers to other places. Their sum gives the total impact.

```stata
spregress income education unemployment, ml dvarlag(W)
estat impact education unemployment
predict double fitted, rform
predict double residual, residuals
test _b[W:income] = 0
```

### Comparing weighting rules

Hold the sample and model fixed. The comparison checks sensitivity to a choice of neighbors. It does not establish which spillover mechanism is causal.

```stata
* Vary the weights matrix
foreach w in W W_dist W_band {
    quietly spregress y x1 x2, ml dvarlag(`w')
    estimates store model_`w'
}
estimates table model_W model_W_dist model_W_band, star stats(N ll aic)
```

## Geographic visualization

For the community command `spmap`, installed separately, match `_ID` to the shape file from the same conversion. Quantile classes can have unequal counts when values tie. For comparisons over time, use one set of breaks that covers all values.

```stata
spmap income using county_sp_shp, id(_ID) ///
    clmethod(quantile) clnumber(5) fcolor(Blues)
```

## Distance calculations

### Haversine distance in Mata

This approximation treats Earth as a sphere of radius 6,371 km. Supply latitude and longitude in degrees. Mata takes the horizontal component first in `atan2()`. Check identical and opposite points. Bound the intermediate value to absorb rounding near opposite points.

```stata
mata:
real scalar haversine(real scalar lat1, real scalar lon1, real scalar lat2, real scalar lon2)
{
    real scalar a, rad
    assert(abs(lat1)<=90 & abs(lat2)<=90 & abs(lon1)<=180 & abs(lon2)<=180)
    rad = pi()/180
    a = sin((lat2-lat1)*rad/2)^2 + cos(lat1*rad)*cos(lat2*rad)*sin((lon2-lon1)*rad/2)^2
    a = min((1,max((0,a))))
    return(2*6371*atan2(sqrt(1-a),sqrt(a)))
}
assert(haversine(0,0,0,0)==0)
assert(abs(haversine(0,0,0,180)-6371*pi()) < 1e-8)
assert(abs(haversine(0,0,90,0)-6371*pi()/2) < 1e-8)
end
```

## Spatial panel data

Start with a panel made from the linked polygons and one row per place and year. Keep the existing spatial declaration. `spxtregress` requires the same periods for every unit. Check that condition and the estimation sample. Build weights in one period only when geography is stable.

```stata
isid _ID year
xtset _ID year
spbalance
spset
summarize year, meanonly
local first_year = r(min)
spmatrix create contiguity W if year == `first_year', normalize(row)
```

### Panel models

The fixed-effects examples allow a separate intercept for each place. The random-effects examples impose additional assumptions on how place effects relate to predictors. Use a model justified by the study design.

A shock that hits every place in the same year looks like a spillover between places. Keep year effects unless the design rules such shocks out. The fixed-effects models with a spatial lag of the outcome or of the error refuse `i.year`, so make the indicators first.

```stata
* One indicator for each year after the first
tabulate year, generate(yr_fe_)
drop yr_fe_1

* Spatial lag with place and year fixed effects
spxtregress income education unemployment yr_fe_*, fe dvarlag(W)

* Random effects spatial lag: i.year is allowed
spxtregress income education unemployment i.year, re dvarlag(W)

* Spatial error with place and year fixed effects
spxtregress income education unemployment yr_fe_*, fe errorlag(W)

* Spatial Durbin panel
spxtregress income education unemployment yr_fe_*, ///
    fe dvarlag(W) ivarlag(W: education unemployment)
```

### Spatial panel diagnostics

For a cross-sectional check, fit a separate regression for each year. These tests concern those regressions and do not test the panel model's residuals.

```stata
levelsof year, local(years)
foreach t of local years {
    quietly regress income education unemployment poverty if year == `t'
    estat moran, errorlag(W)
}
```
