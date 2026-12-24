# Mata Matrix Operations

Each example starts with its own inputs. Use complete real matrices unless stated otherwise.

## Matrix Creation

```mata
// Constants and special matrices
A = J(3, 4, 0)                 // 3x4 zeros
B = J(2, 2, 1)                 // 2x2 ones
I3 = I(3)                      // 3x3 identity
D = diag((1, 2, 3, 4))        // Diagonal matrix

// Direct input
v = (1, 2, 3, 4)              // Row vector
w = (1 \ 2 \ 3 \ 4)           // Column vector
M = (1, 2, 3 \ 4, 5, 6)      // Matrix (\ = new row)

// Sequences and random
x = range(1, 10, 1)            // 1 to 10 step 1
y = range(0, 1, 0.1)           // 0 to 1 step 0.1
rseed(12345)                    // Set seed, above the first draw
U = runiform(3, 4)             // Uniform [0,1)
Z = rnormal(3, 4, 0, 1)       // Standard normal

// Extract diagonal
d = diagonal(M)
```

---

## Matrix Arithmetic

```mata
C = A + B                       // Addition
D = A - B                       // Subtraction
E = A * B                       // Matrix multiplication
F = A :* B                      // Element-wise multiply
G = A :/ 2                      // Element-wise divide
H = A :^ 2                      // Element-wise power
K = 2 * A                       // Scalar multiply
L = A :+ 10                     // Scalar add

// Conjugate transpose
At = A'
// Plain transpose
Ct = conj(C')
```

---

## Matrix Functions

### Dimensions

```mata
rows(A); cols(A); length(v)
```

### Element-wise Functions

```mata
sqrt(A); exp(A); log(A); abs(A); floor(A); ceil(A)
```

### Summary Functions

**Warning:** These functions do not all treat missing values alike, and none
warns. `sum()`, `colsum()` and `rowsum()` treat a missing value as zero (pass
`1` as the second argument to get missing instead). `mean()` and `variance()`
leave out every row that holds a missing value in any column. Filter first with
`select(X, rowmissing(X) :== 0)`.
See mata-data-access.md > "Critical: Missing Values in Mata" for details.

```mata
sum(A)                          // All elements (a missing counts as 0)
sum(A, 1)                       // All elements (. if any missing)
colsum(A); rowsum(A)            // Per column/row (a missing counts as 0)
mean(A)                         // Column means (rows with a missing left out)
variance(A)                     // Covariance matrix (rows with a missing left out)
min(A); max(A)
colmin(A); colmax(A)
```

### Manipulation

```mata
C = A \ B                       // Vertical concatenation
D = A, B                        // Horizontal concatenation
F = rowshape(E, 3)             // Reshape to 3 rows
M = colshape(v, 2)             // Reshape to 2 columns
```

---

## Eigenvalues and Eigenvectors

### Symmetric Matrices

```mata
// Full decomposition
symeigensystem(A, eigenvectors=., eigenvalues=.)
// Eigenvalues only
evals = symeigenvalues(A)       // Largest first (descending)

// Reconstruct: A = eigenvectors * diag(eigenvalues) * eigenvectors'
A_reconstructed = eigenvectors * diag(eigenvalues) * eigenvectors'
```

### General Matrices

```mata
eigensystem(A, eigenvectors=., eigenvalues=.)
evals = eigenvalues(A)          // May be complex
```

---

## Matrix Decompositions

### SVD

Use at least as many rows as columns. A tiny last singular value can give a large finite ratio even for a singular matrix.

```mata
svd(A, U=., s=., Vt=.)          // A = U * diag(s) * Vt
s = svdsv(A)                    // Singular values only

// Numerical rank with an illustrative relative threshold
tol = 1e-10 * s[1]
rank = sum(s :> tol)

// Condition number
cond = s[1] / s[length(s)]
```

### Cholesky (symmetric positive definite)

```mata
L = cholesky(A)                 // A = L * L' (lower triangular)
```

### QR

```mata
qrd(A, Q=., R=.)               // A = Q * R
x = qrsolve(A, b)              // Least squares solution
```

### LU

Solving and inverting below require a nonsingular square matrix.

```mata
lud(A, L=., U=., p=.)          // A = L[p,.] * U
x = lusolve(A, b)              // Solve A*x = b
A_inv = luinv(A)                // Inverse via LU
```

---

## Solving Linear Systems

### Direct Methods

```mata
// Use symmetric positive definite A for this comparison
x_lu = lusolve(A, b)
x_chol = cholsolve(A, b)

// Multiple right-hand sides
X = lusolve(A, B)              // A*X = B
```

### Least Squares (overdetermined)

```mata
x = qrsolve(A, b)              // Minimizes ||Ax - b||
resid = b - A * x
SSR = sum(resid:^2, 1)    // propagate missing residuals
```

### Underdetermined (minimum norm)

```mata
A_pinv = pinv(A)
x = A_pinv * b                 // Minimum-norm solution
```

---

## Matrix Inversion

```mata
// Symmetric positive definite
A_sym = invsym(A)

// General nonsingular square matrix
A_inv = luinv(A)

// Pseudo-inverse (works for any matrix, including singular)
A_pinv = pinv(A)
// Properties: A * pinv(A) * A equals A up to rounding

// Determinant
d = det(A)
```

---

## Cross Products and Norms

### Cross Products

```mata
// Require the same complete rows in every product.
assert(!hasmissing((X, Y, w)) & rows(X)>1)
XtX = cross(X, X)              // X'X
XtY = cross(X, Y)              // X'Y

// Deviations from mean
S = crossdev(X, mean(X), X, mean(X))             // (X:-mean(X))'(X:-mean(X))
Cov = S / (rows(X) - 1)

// Weighted: X'*diag(w)*X
XwX = quadcross(X, w, X)
```

### Norms

```mata
norm(v, 2)                      // Euclidean (2-norm)
norm(v, 1)                      // Manhattan (1-norm)
norm(v, .)                      // Infinity (max absolute)
norm(A, 0)                         // Frobenius norm

// Normalized vector
assert(norm(v)>0 & !missing(norm(v)))
v_unit = v / norm(v)

// Euclidean distance
dist = norm(x - y)
```

---

## Applications

### Principal Component Analysis

```mata
X = select(X, rowmissing(X) :== 0)
assert(rows(X)>1)
X_centered = X :- mean(X)
Cov = cross(X_centered, X_centered) / (rows(X) - 1)
symeigensystem(Cov, V=., L=.)
scores = X_centered * V         // PC scores
// L gives each score’s variance, not its share of total variance
```

### Matrix Exponential (symmetric)

```mata
symeigensystem(A, V=., L=.)
expA = V * diag(exp(L)) * V'
```

### Condition Number and Stability

```mata
s = svdsv(A)
cond = s[1] / s[length(s)]
printf("Condition number: %g (missing if division by zero)\n", cond)
```

---

## Best Practices

### Choosing Decompositions

| Matrix Type | One method | Use Case |
|---|---|---|
| Symmetric positive definite | Cholesky | Full-rank covariance matrices |
| Tall/skinny, least squares | QR | Numerical stability |
| General square | LU | Multiple systems, determinants |
| General rectangular | SVD | Pseudo-inverse, rank, PCA |

### Performance Tips

```mata
// Here A is symmetric positive definite.
s = svdsv(A)                    // Not full svd() if only values needed
evals = symeigenvalues(A)       // Not full eigensystem()

// Average the two triangles to construct a symmetric matrix
B = (A + A') / 2

// Count singular values above a relative threshold
rank = sum(s :> 1e-10 * s[1])
```

## See Also

- [M-1] matrix -- Mata matrix functions reference
- [M-5] LAPACK -- Linear algebra routines
- [M-5] optimize() -- Optimization functions
