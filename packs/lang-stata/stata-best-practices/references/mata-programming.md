# Mata Programming

## Functions

### Defining Functions

```mata
real scalar add_numbers(real scalar a, real scalar b) {
    return(a + b)
}

real matrix matrix_multiply(real matrix A, real matrix B) {
    if (cols(A) != rows(B)) _error(3200)  // conformability error
    return(A * B)
}

void display_message(string scalar msg) {
    printf("Message: %s\n", msg)
}
```

### Type Declarations

- `real scalar`, `real vector`, `real matrix`, `real rowvector`, `real colvector`
- `string scalar`, `string matrix`
- `pointer`, `transmorphic` (any type, default if unspecified)

### Statistical Function Example

```mata
real scalar compute_mean(real colvector x) {
    if (hasmissing(x) | rows(x) == 0) return(.)
    return(sum(x) / rows(x))
}

real scalar compute_variance(real colvector x) {
    real scalar n, m
    n = rows(x)
    if (hasmissing(x) | n <= 1) return(.)
    m = compute_mean(x)
    return(sum((x :- m):^2) / (n - 1))
}
```

---

## Flow Control

### If Statements

```mata
real scalar direction(real scalar x) {
    if (missing(x)) return(.)
    else if (x>0) return(1)
    else return(x<0 ? -1 : 0)
}
```

**Gotcha:** Conditions must evaluate to a single scalar. For matrices use `all()` or `any()`:

```mata
all(x :> 0 :& x :< .)
any(x :== 0)
```

### For Loops

```mata
for (i = 1; i <= 10; i++) {
    printf("%f\n", i)
}

// Prefer vectorized operations over element loops:
// Slow:  for (i...) result[i,j] = X[i,j] * factor
// Fast:  result = X :* factor
```

### While and Do-While

```mata
i = 0
while (i < 3) i++
```

### Loop Control

- `break` -- exit loop immediately
- `continue` -- skip to next iteration

---

## Pointers

```mata
x = 10
p = &x          // Address-of
*p              // Dereference: 10
*p = 20         // Modify through pointer

// Pointer to matrix
X = (1, 2 \ 3, 4)
p = &X
(*p)[2,2]       // Access element: 4

// Function pointers
real scalar square_value(real scalar x) { return(x^2); }
fp = &square_value()
(*fp)(5)         // 25

// Practical: generic function application
real scalar apply_op(real scalar x, real scalar y,
                              pointer(function) scalar op) {
    return((*op)(x, y))
}
real scalar add_pair(real scalar a, real scalar b) { return(a+b); }
result = apply_op(5, 3, &add_pair())
```

### Pointer Matrices

```mata
ptrs = J(3, 3, NULL)
a = 1
ptrs[1,1] = &a
*ptrs[1,1]      // 1
```

---

## Structures

```mata
struct point {
    real scalar x
    real scalar y
}

p = point()
p.x = 5.0
p.y = 3.0

// Functions with structures
struct point scalar create_point(real scalar x, real scalar y) {
    struct point scalar p
    p.x = x; p.y = y
    return(p)
}

real scalar distance(struct point scalar p1, struct point scalar p2) {
    return(sqrt((p2.x - p1.x)^2 + (p2.y - p1.y)^2))
}

// Nested structures
struct rectangle {
    struct point scalar top_left
    struct point scalar bottom_right
}
```

---

## Classes

See `help m2_class` for constructors and inheritance.

### Access Modifiers

- `public` -- accessible from anywhere
- `protected` -- accessible within class and derived classes
- `private` -- accessible only within the class
- `static` -- shared across all instances

---

## Mata Libraries

### Creating and Using

```stata
// After compiling add_numbers() above
mata: mata mlib create lmylib, replace
mata: mata mlib add lmylib add_numbers()
```

See `help mata_mlib` for library management.

---

## st_ Interface Functions

### Reading Data

```mata
// Copy data (independent matrix)
X = st_data(., ("mpg", "weight", "price"))
X = st_data((1::10), ("mpg", "weight"))
X = st_data(., "mpg", "foreign")     // With selection

// View (no copy, changes affect Stata data)
st_view(X, ., ("mpg", "weight", "price"))
X[1,1] = 999                            // Modifies Stata data!

// String data
S = st_sdata(., "make")
```

**st_data() vs st_view():** `st_data()` copies (safe, more memory). `st_view()` references (fast, memory-efficient, changes propagate).

### Writing Data

```mata
st_store(., "varname", Y)               // Store to existing var
idx = st_addvar("double", "predicted")  // Create new var
st_store(., idx, Y)
st_addvar("float", ("var1", "var2"))    // Multiple vars
```

### Variables, Macros, Scalars, Matrices

```mata
// Variable info
st_varindex("mpg")
st_varname(1)
st_nvar()
st_nobs()

// Macros
varlist = st_local("varlist")
st_local("result", "success")
path = st_global("S_ADO")

// Scalars
n = st_numscalar("r(N)")
st_numscalar("r(mean)", mean_value)

// Matrices
M = st_matrix("e(V)")
st_matrix("mymatrix", M)
```

---

## Optimization

### Efficient Coding

```mata
st_view(X=., ., vars)
Y = X :* 2
result = sum(Y)
```

### Mata Optimizer

```mata
// Define objective function
void myeval(todo, p, y, g, H) {
    y = -(p[1]^2 + p[2]^2)     // Negative for maximization
    if (todo >= 1) {
        g = J(1, 2, .)
        g[1] = -2*p[1]
        g[2] = -2*p[2]
    }
}

S = optimize_init()
optimize_init_evaluator(S, &myeval())
optimize_init_evaluatortype(S, "d1")    // d0, d1, d2, v0
optimize_init_params(S, (0, 0))
p = optimize(S)

optimize_result_value(S)
optimize_result_iterations(S)
```

**Evaluator types:** `d0` (numeric derivatives), `d1` (gradient provided), `d2` (gradient + Hessian), `v0` (one contribution per observation, numeric derivatives).

**Algorithms:** `optimize_init_technique(S, "nr")` (Newton-Raphson), `"dfp"`, `"bfgs"`, `"nm"` (Nelder-Mead, derivative-free).

### Complete MLE Example

```mata
void normal_ll(todo, theta, y, lnf, g, H) {
    real scalar mu, sigma2, n
    mu = theta[1]; sigma2 = exp(theta[2]); n = rows(y)
    resid = y :- mu
    lnf = -n/2*log(2*pi()) - n/2*log(sigma2) - sum(resid:^2)/(2*sigma2)
    if (todo >= 1) {
        g = J(1, 2, .)
        g[1] = sum(resid) / sigma2
        g[2] = -n/2 + sum(resid:^2)/(2*sigma2)
    }
}

real rowvector estimate_normal(string scalar varname) {
    y = st_data(., varname)
    y = select(y, y :< .)
    if (rows(y)<2 | variance(y)<=0) _error(3300)
    S = optimize_init()
    optimize_init_evaluator(S, &normal_ll())
    optimize_init_evaluatortype(S, "d1")
    optimize_init_params(S, (mean(y), log(variance(y))))
    optimize_init_argument(S, 1, y)
    optimize_init_which(S, "max")
    p = optimize(S)
    return((p[1], exp(p[2])))   // mean and variance
}
```

---

## Compiling and Managing

```stata
mata: mata describe
mata: mata clear
```

## Sources

- [Stata Mata documentation](https://www.stata.com/mata/)
- [SSCC Wisconsin: Introduction to Mata](https://sscc.wisc.edu/sscc/pubs/4-26.htm)
- [Stata Blog: Mata 101](https://blog.stata.com/2015/12/15/programming-an-estimation-command-in-stata-mata-101/)
