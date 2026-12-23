---
name: cr-skill-structural-econometrics
description: "Structural econometric methods for economics research. Covers discrete choice (logit, probit, nested logit, mixed logit, BLP), dynamic programming (Rust, Hotz-Miller CCP), simulation-based estimation (MSM, SMM, indirect inference), MLE for structural models, GMM (moment selection, overidentification, Hansen J-test), standard error variants (sandwich, bootstrap, delta method), identification at infinity, exclusion restrictions, and parametric vs semi-parametric trade-offs."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-structural-econometrics/SKILL.md"
---

# Structural Econometrics

Reference skill for structural econometric methods in economics research.
Explain which parameters each option identifies and at what cost in
assumptions and precision. The researcher chooses the model, sample,
weights, inference and checks in the plan. Record every fit and seed.
On a failed check, mark the affected result unsupported, continue independent
work and ask in the final report with options and consequences. Do not
switch methods without approval of a revised plan.

---

## 1. Discrete Choice Models

**When to use**: Agents make discrete choices from a finite set of alternatives
(job choice, product purchase, migration, technology adoption). Utility is
latent; only choices are observed.

**Key patterns**:

```r
# R — mlogit (multinomial logit)
library(mlogit)
# One row per alternative in each choice occasion (id), one chosen per id
mld <- mlogit.data(df, choice = "chosen", shape = "long", alt.var = "alt",
                   chid.var = "id")
ml <- mlogit(chosen ~ price + quality | income, data = mld)

# Mixed logit with an illustrative draw count
set.seed(42)
ml_mixed <- mlogit(chosen ~ price | income, data = mld,
                   rpar = c(price = "n"), R = 500, halton = NA)
```

```stata
asclogit chosen price quality, case(id) alternatives(alt) casevars(income)
```

**IIA test**: For multinomial logit, a Hausman–McFadden comparison can
probe independence of irrelevant alternatives. Check that the restricted
fit is identified, comparable and has a usable covariance difference.

> **Survey design note**: `mlogit`, `asclogit`, and `xtlogit` do not account
> for survey clustering or stratification by default. For survey data, discuss
> survey-aware estimators for the intended population, such as `svyglm()`
> with a survey design for appropriate binary models. Check weights, strata,
> clusters and variance under the stated design. Ordinary case weights and
> clustered standard errors do not automatically represent the survey design.

> **PPP vintage consistency**: When utility or budget-share variables include
> income or welfare aggregates, ensure all series use the same documented PPP vintage. An unadjusted price-basis change can distort comparisons.

```r
# Hausman test for IIA (mlogit)
hmftest(ml, c("alt1", "alt2"))  # retain the base, use actual labels
```

**Model selection**:
- Logit: IID Type-I extreme value errors; closed-form probabilities; fast
- Nested logit: allows within-nest correlation; requires tree structure
- Mixed logit: substitution depends on the mixing distribution and simulation accuracy
- BLP: market-level data; cost shifters need relevance and exclusion from demand
  shocks. Packages: `BLPestimatoR` in R, `pyblp` in Python

**Anti-patterns**:
- Using standard logit when IIA is violated (e.g., red bus/blue bus problem)
- Treating any fixed draw count as sufficient without a precision check
- Ignoring panel structure in individual choice data (binary panel logit alone does not model multinomial choices)
- Treating market share as unit of analysis without controlling for price endogeneity

**References**: Train (2009) *Discrete Choice Methods with Simulation*; Berry (1994) RAND; BLP (1995) Econometrica

---

## 2. Dynamic Programming

**When to use**: Agents make sequential decisions under uncertainty where current
choices affect future states (job search, investment, health behavior, retirement).

**Key patterns**:

### Rust (1987) NFXP — Nested Fixed-Point Algorithm

```r
# Bellman equation: V(x) = max_a { u(x,a) + β E[V(x')|x,a] }
# NFXP: solve fixed-point V = T(V) for each parameter guess θ

# R — use nloptr or optim as outer loop; solve Bellman as inner loop
# u: states x choices flow utilities; transitions: one states x states matrix per choice
bellman_iter <- function(V, params, transitions, beta, tol = 1e-8, max_iter = 10000) {
  stopifnot(length(beta) == 1, beta >= 0, beta < 1)
  u <- utility_matrix(params)
  n <- length(V)
  stopifnot(is.matrix(u), n > 0, nrow(u) == n, ncol(u) == length(transitions), ncol(u) > 0,
            all(vapply(transitions, function(P)
              is.matrix(P) && all(dim(P) == n) && all(P >= 0) &&
              all(abs(rowSums(P) - 1) < 1e-12), logical(1))))
  for (i in seq_len(max_iter)) {
    Q <- do.call(cbind, lapply(seq_along(transitions),
                               function(a) u[, a] + beta * transitions[[a]] %*% V))
    # max for a model without shocks; for iid mean-zero, unit-scale
    # type-I extreme-value shocks the operator uses row log-sum-exp
    V_new <- apply(Q, 1, max)
    if (max(abs(V_new - V)) < tol) return(V_new)
    V <- V_new
  }
  stop("Bellman iteration did not converge after ", max_iter, " iterations — ",
       "check beta < 1, transition matrix rows sum to 1, and grid resolution.")
}
```

### Hotz-Miller CCP — Conditional Choice Probability Approach

```r
# Example for binary actions and iid unit-scale type-I extreme-value shocks
ccp_fit <- glm(action ~ state_vars, family = binomial, data = df)
p <- predict(ccp_fit, newdata = state_grid, type = "response")
stopifnot(all(p > 0 & p < 1))
value_difference <- log(p) - log1p(-p)  # choice value 1 minus 0
```

Inversion recovers differences. For levels under a fixed policy, with
mean-zero shocks in this example, average flow utility **including** the
conditional shock. When the agent chooses after seeing the shocks, with
probability `p`, its expected shock term is `-p log p - (1-p) log(1-p)`. When
the action is assigned without regard to the shocks, that term is zero.
Solve with the policy-weighted transition and a stated utility normalization.

**Convergence diagnostics**:
- Value function iteration: monitor the largest absolute change and check
  sensitivity to grid resolution for continuous state spaces
- NFXP: solve the inner Bellman problem tightly enough that its numerical
  error does not dominate changes in the outer objective or its derivatives
- Starting values: try multiple starting points; objective is often non-convex

The inner solve above stops on nonconvergence. For a contraction with
modulus β, the distance from the current iterate to the fixed point is
bounded by the largest absolute Bellman residual divided by `1 - β`.

**Anti-patterns**:
- Assuming convergence without checking the Bellman contraction criterion
- Using policy iteration without checking that β < 1 (discount factor must be
  strictly less than 1 for contraction)
- Ignoring the cost of high-dimensional state spaces (possible
  approximations include Rust's discretization, neural network VFI, or
  endogenous grid method)

**References**: Rust (1987) Econometrica; Hotz & Miller (1993) ReStud;
Arcidiacono & Miller (2011) Econometrica

---

## 3. Simulation-Based Estimation

**When to use**: The likelihood or moment conditions lack closed form — common
in structural models with continuous unobservables, dynamic models, or
models with high-dimensional integration.

### MSM — Method of Simulated Moments

```r
# Simulate moments: draw ε_s, compute model moments m_s(θ), minimize
# || (1/S) Σ_s m_s(θ) - m_data ||²_W

msm_objective <- function(theta, data, n_sims = 1000, W = NULL, seed = 12345) {
  set.seed(seed)  # fixed draws across parameters for this fit only
  m_data <- compute_data_moments(data)
  k <- length(m_data)
  stopifnot(is.numeric(m_data), is.null(dim(m_data)), all(is.finite(m_data)),
            k > 0, n_sims >= 1, n_sims == as.integer(n_sims))
  m_sim <- numeric(k)
  for (s in seq_len(n_sims)) {
    draw <- simulate_model(theta)
    stopifnot(is.numeric(draw), is.null(dim(draw)), length(draw) == k,
              identical(names(draw), names(m_data)), all(is.finite(draw)))
    m_sim <- m_sim + draw / n_sims
  }
  if (is.null(W)) W <- diag(k)
  stopifnot(is.matrix(W), all(dim(W) == k), isSymmetric(W),
            all(eigen(W, symmetric = TRUE, only.values = TRUE)$values > 0))
  gap <- m_sim - m_data
  drop(crossprod(gap, W %*% gap))
}
```

Use separate streams for independent replications. MSM and SMM name the same method. The efficient weight in regular settings
inverts the asymptotic covariance of the scaled **gap**, including simulation
noise and dependence. For independent data and simulations their variances
add. Identity weights can simplify estimation but may lose efficiency.

### Indirect Inference

```r
# Auxiliary model: fit a flexible model to data → get β_data
# For each θ, simulate data → fit same auxiliary model → get β_sim(θ)
# Minimize: || β_sim(θ) - β_data ||²
```

**Simulator requirements**:
- Smoothness: simulator must be differentiable w.r.t. θ for gradient-based
  optimization to rely on smooth gradients. Common draws reduce noise but cannot smooth a step
- Simulation error: check how the estimated moments, fitted parameters and
  uncertainty change when simulation effort increases. Record the design,
  draw count and seed. Changing the draw count cannot cure model bias.

**Anti-patterns**:
- Unseeded simulation (P0 — results are not reproducible)
- Using different random draws for different parameter values (breaks
  comparability in a deterministic optimizer)
- Ignoring simulation noise in standard errors. Use an uncertainty estimate
  derived for the simulation and data design.

---

## 4. Maximum Likelihood for Structural Models

**When to use**: Likelihood of observed data can be written (or simulated) as a
function of structural parameters.

**Key patterns**:

```r
# R — optim with BFGS; use log-likelihood, maximize by minimizing negative
log_lik <- function(theta, data) {
  ll <- sum(model_log_density(data, theta))  # directly on log scale
  if (!is.finite(ll)) return(Inf)  # the search tries such points and turns back
  -ll  # minimize negative log-likelihood
}

# optim() tries steps of 0.001 in each parameter. Keep parameters near size
# one, with positive ones on a log scale, or it can stop at a wrong value.
result <- optim(theta0, log_lik, data = df,
                method = "BFGS",
                control = list(maxit = 2000, reltol = 1e-12))

# Inverse curvature SEs for a regular, correctly specified iid likelihood
# summed over observations, on the fitted parameter scale
stopifnot("Optimizer did not converge" = result$convergence == 0)
# Derivatives computed apart from the search, with steps that fit each parameter
library(numDeriv)
gradient <- grad(log_lik, result$par, data = df)
H <- hessian(log_lik, result$par, data = df)
stopifnot("Derivatives are not finite" = all(is.finite(c(gradient, H))))
eigenvalues <- eigen(H, symmetric = TRUE, only.values = TRUE)$values
if (any(eigenvalues <= 0))
  stop("Hessian not positive-definite at solution — SEs are invalid. ",
       "Check for boundary solutions or local optima.")
se <- sqrt(diag(solve(H)))
stopifnot("Not at the minimum: rescale the parameters or change the start" =
            all(abs(gradient) * se < 0.01))
# For a parameter estimated as a log, the SE of its exponential is
# exp(estimate) * se.
```

**Score function** (analytical gradient speeds convergence):

```r
score <- function(theta, data) {
  stop("Supply the model-specific derivative of the summed log likelihood")
}
# For negative log likelihood, supply the negative score:
# gr = function(theta, data) -score(theta, data)
```

**Convergence diagnostics**:
- For an interior solution, compute the gradient of the minimized
  objective at `result$par` and compare its norm to a relevant tolerance
- Try multiple starting values (especially for multimodal likelihoods)
- Verify Hessian of the **negative** log-likelihood is positive-definite at solution (all eigenvalues > 0) *(equivalently, Hessian of the log-likelihood is negative-definite — but `optim` returns the former)*
- For strictly interior domains, one option is reparametrization (log for σ > 0, logit for p ∈ (0,1))

**Anti-patterns**:
- Ignoring `nlm` status (3 can indicate a small step or a stalled search,
  4 an iteration limit, 5 repeated maximum steps)
- Single starting value for non-convex likelihoods
- Treating boundary solutions as regular interior estimates
- Trusting numerical curvature without an independent check

> **PPP vintage consistency**: When the likelihood includes income, welfare, or
> budget-share variables as observables or conditioning variables, ensure all
> series use the same documented PPP vintage. An unaccounted change of units can distort the likelihood.

---

## 5. GMM

**When to use**: Moment conditions E[g(y, x, θ)] = 0 are available but the
likelihood is unknown or misspecified. The moments must still be valid and identifying.

**Key patterns**:

```r
# R — linear IV moments
# Explicit objective to show exactly which weight each step uses
g_fn <- function(theta, data) {
  # Returns n × k matrix of moment conditions (n obs, k moments)
  # Toy IV model: z1 and z2 are excluded instruments for x.
  error <- data[, "y"] - theta[1] - theta[2] * data[, "x"]
  cbind(error, data[, "z1"] * error, data[, "z2"] * error)
}

# Two-step example with independent observations and complete numeric columns.
# These moments are linear in theta, so each step has an exact solution. A
# numerical search can report success far from it when units differ in size.
data <- as.matrix(as.data.frame(df)[c("y", "x", "z1", "z2")])
stopifnot(all(is.finite(data)))
centre <- colMeans(data)
spread <- apply(data, 2, sd)
data <- scale(data, centre, spread)  # the intercept allows it; undone below
X <- cbind(1, data[, "x"])
Z <- cbind(1, data[, c("z1", "z2")])
gmm_step <- function(W) {
  A <- crossprod(X, Z) %*% W
  drop(solve(A %*% crossprod(Z, X), A %*% crossprod(Z, data[, "y"])))
}
step1 <- gmm_step(solve(crossprod(Z) / nrow(Z)))  # two-stage least squares
g_mat <- g_fn(step1, data)
g_centered <- sweep(g_mat, 2, colMeans(g_mat))
S_hat <- crossprod(g_centered) / nrow(g_mat)
stopifnot(qr(S_hat)$rank == ncol(S_hat))
W_opt <- solve(S_hat)
step2 <- gmm_step(W_opt)
slope <- step2[2] * spread[["y"]] / spread[["x"]]  # in the original units
intercept <- centre[["y"]] + step2[1] * spread[["y"]] - slope * centre[["x"]]
# Nonlinear moments need a search: rescale variables to similar sizes, use
# several starts and check that the gradient is near zero at the solution.
# convergence == 0 alone does not show that the minimum was reached.
# For serial or clustered dependence, use a long-run or cluster covariance
# of the full vector of moment contributions. The cross-product above has no
# lagged or within-cluster cross-products. Check the rank before inversion.
```

**Overidentification (Hansen J-test)**:
```r
# With valid moments, identification and consistent optimal weighting:
# J = n * gbar_hat' W_opt gbar_hat is asymptotically chi-square with k - p df.
# gbar_hat is the mean k-vector of moments at the final estimate.
gbar_hat <- colMeans(g_fn(step2, data))
n <- nrow(data)
k <- length(gbar_hat)
p <- length(step2)
stopifnot(k > p)
j_stat <- n * drop(crossprod(gbar_hat, W_opt %*% gbar_hat))
p_value <- pchisq(j_stat, df = k - p, lower.tail = FALSE)
# Report: J = X.X (df = k-p), p = X.XX
```

**Moment selection criteria**:
- Andrews-Lu (2001): BIC-type for GMM moment selection
- Report every planned moment set and applicable J test. Selection affects inference.
- Continuous updating evaluates the covariance weight at each candidate parameter.

**Anti-patterns**:
- Treating identity weighting as always efficient
- Not reporting J-test for regular overidentified models
- Ignoring weak identification or many-moment bias. Explain the assumptions
  of any proposed robust tests, continuous updating or jackknife alternatives.

**References**: Hansen (1982) Econometrica; Newey & West (1987) Econometrica;
Stock & Wright (2000) Econometrica

> **PPP vintage consistency**: When moment conditions include income, welfare,
> or budget-share aggregates, ensure all series use the same documented PPP vintage. Check whether changes in units affect the moments.

---

## 6. Standard Errors

**When to use which**:

| SE Type | When | R | Stata |
|---------|------|---|-------|
| OLS/analytic | iid errors, correct model | `lm()` default | `reg` default |
| Sandwich/HC | heteroscedasticity | `sandwich::vcovHC()` | `, robust` |
| Cluster-robust | within-cluster correlation | `sandwich::vcovCL()` | `, cluster()` |
| Bootstrap (nonparam) | regular statistic with enough independent resampling units | `boot::boot()` | `bootstrap` |
| Bootstrap (wild) | few clusters, when the design and support justify it | `fwildclusterboot` | `boottest` |
| Delta method | nonlinear functions of estimates | `car::deltaMethod()` | `nlcom` |
| Bootstrap (param) | structural models w/ simulation | custom | custom |

**Cluster level**: Trace sampling, assignment and error dependence.
Clustering below the level at which treatment was assigned can understate uncertainty.
Explain which levels contribute uncertainty, including crossed groups.
Report independent and treated cluster counts, imbalance and leverage.
Fewer than 30 to 50 clusters is a common clue to look closer, not a rule.
With few treated clusters even a wild cluster bootstrap can be unreliable.
Randomization inference requires a known assignment mechanism and a null
that allows the statistic to be recomputed under admissible assignments.

```r
# R — cluster-robust SE with fixest
library(fixest)
feols(y ~ x | fe1 + fe2, data = df, cluster = ~cluster_var)

# Delta method for nonlinear function
library(car)
# fit has two coefficients. Only if b1 is the full log odds at this profile:
deltaMethod(fit, "exp(b1) / (1 + exp(b1))", parameterNames = c("b0", "b1"))
```

**Anti-patterns**:
- Ignoring dependence above the chosen level, which can understate uncertainty
- Treating a cluster-count threshold as a license to permute labels
- Using a first-order delta approximation near a flat derivative or boundary
  without checking its validity

---

## 7. Identification

**Formal identification**: A parameter vector θ is identified if no two
distinct θ, θ' produce the same distribution of observables.

**Key concepts**:

- **Linear IV with valid moments**: after partialling out controls, at
  least as many excluded instruments as endogenous variables are necessary.
  Full column rank of the population instrument–regressor cross-moment is
  necessary and sufficient for uniqueness of the linear moment solution.
  For one of each, check conditional first-stage relevance after controls.
  Explain exclusion and orthogonality separately.
- **Identification at infinity** relies on limiting behavior, e.g. selection
  probability approaching one along an excluded variable. Check tail support.
- **Nonlinear identification**: full column rank of a smooth moment Jacobian
  at the truth suffices for local uniqueness. It does not establish global
  uniqueness. Look for observationally equivalent parameters and state any
  reliance on functional form. Optimizer convergence cannot prove identification.

**References**: Rothenberg (1971) Econometrica; Matzkin (2007) Handbook;
Lewbel (2019) JEL

---

## 8. Anti-Patterns in Structural Estimation

| Anti-Pattern | Why It's Wrong | Fix |
|-------------|----------------|-----|
| Estimating without convergence check | Silent failure → wrong estimates | Check gradient norm, eigenvalues of Hessian |
| Single starting value | Local optima contaminate results | Grid search or multi-start |
| Ad-hoc functional forms | Identification from functional form is fragile | Justify from theory; sensitivity-test to functional form |
| Unreported simulation count | Reader can't assess bias | Always report S (simulation draws) |
| Unseeded simulation | Non-reproducible | Seed each stream and document intentional reuse of draws |
| Ignoring boundary estimates | Interior inference may fail | Investigate; consider reparametrization |
| Using MLE for misspecified model without robustness check | May target a different parameter | Check the target. Sandwich errors cannot repair bias |
| Unexamined IIA in multinomial logit | Implausible substitution | Explain evidence and alternatives |
