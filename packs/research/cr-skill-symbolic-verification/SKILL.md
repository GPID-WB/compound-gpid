---
name: cr-skill-symbolic-verification
description: "Symbolic and numerical verification of mathematical derivations against code implementation. Covers SymPy gradient/Hessian verification, moment condition checks, second-order condition verification, code-derivation mapping audits, and numerical verification harnesses."
metadata:
  derived-from: "GPID-WB/compound-gpid@4e9035eea1a49bac673e548c912a12edd77e4412:.github/skills/cr-skill-symbolic-verification/SKILL.md"
---

# Symbolic Verification

Reference skill for verifying that code correctly implements mathematical
derivations. Used by the `research.mathematical-verification` lens to catch code-math
mismatches (P0 error class per `cr-skill-research-integrity`).

---

## 1. SymPy Gradient Verification

**When to use**: Verify that the analytical gradient implemented in code
matches the symbolic derivative of the objective function.

```python
import sympy as sp

# --- Define symbolic objective ---
beta, y, x = sp.symbols('beta y x', real=True)
sigma2 = sp.symbols('sigma2', positive=True)

# Log-likelihood of normal linear model (per observation)
log_lik = -sp.Rational(1, 2) * sp.log(2 * sp.pi * sigma2) \
          - (y - beta * x)**2 / (2 * sigma2)

# --- Symbolic gradient ---
grad_beta   = sp.diff(log_lik, beta)    # x*(y - beta*x)/sigma2
grad_sigma2 = sp.diff(log_lik, sigma2)  # -1/(2*sigma2) + (y-beta*x)^2/(2*sigma2^2)

print("∂L/∂β  =", sp.simplify(grad_beta))
print("∂L/∂σ² =", sp.simplify(grad_sigma2))
```

**Verification workflow**:
1. Write the objective symbolically in SymPy using notation from the derivation file
2. Compute symbolic derivative with `sp.diff()`
3. Simplify with `sp.simplify()` or `sp.factor()`
4. Compare expression to the score function in code
5. If they match symbolically → document in variable mapping table
6. Check equivalent forms, parameter scales and optimizer signs. Flag a proved silent mismatch P0. Mark unsupported results and report unresolved checks and alternatives for the researcher's decision in the final report.

**Gradient check for vectorized objectives**:
```python
import numpy as np

def numerical_gradient(fn, theta, eps=1e-6):
    """Finite-difference gradient check."""
    theta = np.asarray(theta, dtype=float)
    n = len(theta)
    grad = np.zeros(n)
    e    = np.zeros(n)     # pre-allocate once; reset each iteration
    for k in range(n):
        e[k] = eps
        grad[k] = (fn(theta + e) - fn(theta - e)) / (2 * eps)
        e[k] = 0.0         # reset for next iteration
    return grad

# Compare analytical gradient to numerical gradient at test point
theta_test = np.array([1.0, 0.5])
np.testing.assert_allclose(analytical_gradient(theta_test),
                            numerical_gradient(objective, theta_test),
                            rtol=1e-5, atol=1e-8, equal_nan=False)
# Investigate discrepancies over multiple step sizes at interior points.
```

---

## 2. Hessian Verification

**When to use**: Verify that the information matrix or Hessian used for standard
errors matches the second derivative of the objective.

```python
# Symbolic Hessian
H = sp.hessian(log_lik, [beta, sigma2])
print("Hessian =", sp.simplify(H))

# Verify negative-definiteness by summing over observations
# (single-observation Hessian is not necessarily negative-definite)
H_numerical = sp.lambdify([beta, sigma2, y, x], H)

# Evaluate at the no-intercept normal MLE for the example
obs = [(2.0, 1.0), (3.0, 1.5), (0.5, 0.8), (1.0, 0.5)]
ys, xs = np.asarray(obs).T
b = xs @ ys / (xs @ xs)
v = np.mean((ys - b * xs)**2)
assert v > 0
H_sample = sum(H_numerical(b, v, yi, xi) for yi, xi in obs)
eigenvalues = np.linalg.eigvalsh(H_sample)
assert all(eigenvalues < 0), "Check curvature at the interior MLE"
```

**Information matrix equality** holds in expectation under regularity and
correct specification. A sample discrepancy has sampling variation. It is
neither a fixed-tolerance test nor a reason to change inference automatically.

```python
def information_discrepancy(scores, hessians):
    # One score vector and log-likelihood Hessian per observation
    scores = np.asarray(scores)
    n, p = scores.shape
    assert np.shape(hessians) == (n, p, p) and n > 0
    return scores.T @ scores / n + np.mean(hessians, axis=0)
```

## 3. Moment Condition Verification

**When to use**: Verify that GMM moment conditions $E[g(y, x, \theta)] = 0$
are correctly implemented in code.

```python
import sympy as sp

# Symbolic moment condition (e.g., IV: Z'(y - X*beta) = 0)
beta, y, x, z = sp.symbols('beta y x z', real=True)
moment = z * (y - beta * x)

# Derivative w.r.t. theta (Jacobian G = E[∂g/∂θ'])
G_sym = sp.diff(moment, beta)  # -z*x
print("G(β) =", G_sym)

# Compare individual contributions with an independent calculation.
# Here X and Z have one column each, with no intercept.
def verify_moment_conditions(theta, data, moment_fn):
    expected = np.array([[zi * (yi - theta * xi)] for yi, xi, zi in data])
    actual = np.asarray(moment_fn(theta, data))
    assert actual.shape == expected.shape and np.isfinite(actual).all()
    np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=1e-12)
```

At the true parameter the **population** moment vanishes. Compare sample
averages with their sampling uncertainty, or use constructed data whose
sample restrictions hold exactly.

## 4. SOC Verification (Second-Order Condition)

**When to use**: At a smooth interior stationary point, strict curvature
in the required direction suffices for a local optimum. Zero eigenvalues
leave this test inconclusive. Check feasible directions under constraints.

```python
soc = sp.diff(log_lik, beta, 2)  # -x^2/sigma2 <= 0
# With variance fixed the beta block -X'X/sigma2 is negative definite
# for full column rank. This does not imply joint global concavity.
def check_strict_curvature(hessian_fn, theta_hat, *, maximize):
    H = np.asarray(hessian_fn(theta_hat))
    assert H.ndim == 2 and H.shape[0] == H.shape[1] > 0
    assert np.isfinite(H).all() and np.allclose(H, H.T)
    eigenvalues = np.linalg.eigvalsh(H)
    return np.all(eigenvalues < 0) if maximize else np.all(eigenvalues > 0)
```

## 5. Code-Derivation Mapping Audit

**When to use**: Systematically audit a code file against a derivation file,
checking that every equation in the derivation has a corresponding line in
the code.

**Audit checklist**:

```markdown
## Code-Derivation Audit Checklist

**Derivation file**: `c-research/derivations/wage-mle.md`
**Code file**: `estimation.R` (line references from git blame)

| Eq. # | Math Expression | Code Line | Code Expression | Match? | Notes |
|-------|----------------|-----------|-----------------|--------|-------|
| (1)   | L(θ) = Σ log f | 45        | `ll <- sum(dnorm(..., log = TRUE))` | ✓ | |
| (2)   | ∂L/∂β = X'(y-Xβ)/σ² | 67 | `score_beta <- t(X) %*% (y - X %*% beta) / sigma2` | ✓ | |
| (3)   | ∂L/∂σ² = -n/(2σ²) + SSR/(2σ⁴) | 72 | `score_sigma2 <- -n/(2*sigma2) + ssr/(2*sigma2^2)` | ✓ | |
| (4)   | V(β̂) = σ²(X'X)⁻¹ | 89 | `vcov <- sigma2_hat * solve(t(X) %*% X)` | ✓ | |

**Sign conventions**: Code maximizes LL; optimizer minimizes -LL → sign flip at line 50
**Reparametrizations**: for a = log(σ), σ² = exp(2a) and score_a = 2σ² score_σ²
```

**Check these differences for equivalence before flagging**:
- Sign error: code minimizes objective that should be maximized (negation missing)
- Transposition: code uses `X %*% beta` where derivation uses `beta' X'`
- Index shift: code loops from 0 where derivation starts from 1
- Reparametrization: code works in log-scale but derivation is in level
- Constant dropped: derivation includes a normalizing constant that code omits

---

## 6. Numerical Verification Harness

**When to use**: Run a comprehensive numerical verification of a structural
estimation routine against known analytical results (e.g., linear model with
analytical OLS formula).

```r
# R — verification harness for MLE implementation
verify_mle_implementation <- function(estimation_fn, n = 1000,
                                       seed = 42, tol = 1e-4) {
  set.seed(seed)

  # 1. Generate data from known DGP
  beta_true <- c(1.5, -0.8)
  sigma_true <- 1.2
  X <- cbind(1, rnorm(n))
  y <- X %*% beta_true + rnorm(n, sd = sigma_true)

  # 2. Run MLE implementation under test
  result <- estimation_fn(y, X)

  # 3. Compare to analytical MLE (true for normal linear model)
  beta_ols <- solve(t(X) %*% X) %*% t(X) %*% y
  sigma_mle <- sqrt(sum((y - X %*% beta_ols)^2) / n)  # MLE uses n, not n-2

  # 4. Assert results match within tolerance
  stopifnot(length(result$beta) == ncol(X), length(result$sigma) == 1,
    "Beta estimate mismatch" = max(abs(result$beta - beta_ols)) < tol,
    "Sigma estimate mismatch" = abs(result$sigma - sigma_mle) < tol
  )

  message("Verification PASSED: MLE matches OLS benchmark")
  invisible(TRUE)
}
```

**Python equivalent**:
```python
def verify_mle_implementation(estimation_fn, n=1000, seed=42, tol=1e-4):
    rng = np.random.default_rng(seed)
    beta_true = np.array([1.5, -0.8])
    X = np.column_stack([np.ones(n), rng.standard_normal(n)])
    y = X @ beta_true + 1.2 * rng.standard_normal(n)

    result = estimation_fn(y, X)
    beta_ols = np.linalg.lstsq(X, y, rcond=None)[0]

    sigma_mle = np.sqrt(np.mean((y - X @ beta_ols)**2))
    assert np.shape(result["beta"]) == beta_ols.shape and np.ndim(result["sigma"]) == 0
    np.testing.assert_allclose(result["beta"], beta_ols, rtol=0, atol=tol)
    np.testing.assert_allclose(result["sigma"], sigma_mle, rtol=0, atol=tol)
    print("Verification PASSED")
```

---

## 7. Anti-Patterns

| Anti-Pattern | Why It's Wrong | Fix |
|-------------|----------------|-----|
| No gradient check | Code may silently use wrong formula | Always compare analytical ↔ numerical gradient |
| Verifying at only one test point | Local agreement ≠ global correctness | Test at multiple parameter values and edge cases |
| Comparing floats with `==` | Floating-point equality fails | Use `np.testing.assert_allclose(rtol=1e-5)` or R's `all.equal()` |
| Skipping SOC check | Stationary point may be a saddle | Check Hessian eigenvalues at solution |
| Auditing code against prose, not equations | Prose may be imprecise | Always audit against numbered LaTeX equations |
| Reporting "matches" without tolerance | Ambiguous; reviewer cannot verify | State tolerance explicitly: "matches to rtol=1e-5" |
| Not documenting sign conventions | Common source of mismatch | Add sign convention comment at top of estimation file |
