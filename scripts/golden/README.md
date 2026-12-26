# scripts/golden: the golden corpus, from Python's models of pramana 1.3.0

`gen.py` writes what the port is held to, from Python's models of the frozen Rust pramana 1.3.0 in
[`rust-old/`](../../rust-old/) (ADR 010). Nothing builds or runs the Rust: the models are transcribed from
`rust-old/src`'s text, and `rust-old/` is read by path. It writes two kinds of output:
- **The golden corpus, `tests/golden/<module>.tsv`** (port plan §5 step 5). It has one row per call, with every float
  as its IEEE-754 bit pattern. The Cyrius parity harness (`tests/parity.tcyr`) replays every row against the port and
  checks it within its tolerance class. **It is generated, never committed** (`.gitignore`): about 100 MB, rebuilt in
  about three minutes.
- **The generated Cyrius sources**: `src/constants.cyr` and the harness's lookup `tests/constants_rows.cyr`. No value
  the port reads is typed by hand.

`validate.py` holds the models (`gen.py`'s emitters in `emit/` call them) and re-checks every row. It also writes the
correctly rounded rows, `tests/golden/<module>.cr.tsv`, and the T1 reference rows, `<module>.ref.tsv`, from MPFR
(`mpfr_ref.py`), and `json.map.tsv`.

```sh
python3 -I -B scripts/golden/gen.py .                         # write tests/golden/ and the generated Cyrius sources
python3 -I -B scripts/golden/gen.py . --only dist,json        # some modules
python3 -I -B scripts/golden/gen.py . --compare DIR           # compare every row with DIR's files; exit 1 on a difference
python3 -I -B scripts/golden/validate.py . --write-cr         # check every row; write the .cr, .ref and .map overlays
python3 -I -B scripts/golden/validate.py .                    # check every row and the overlays; exit 1 on a difference
python3 -I -B scripts/golden/mpfr_ref.py                      # MPFR binding self-checks
python3 -I -B scripts/golden/probe_tables.py .                # compile src/constants.cyr; every value against its row
```

Generating needs Python 3, glibc 2.44 on x86_64 (1.3.0's own bits are glibc's) and MPFR (libmpfr6, through ctypes).
CI runs both before the tests.

The format and the comparison rules are pravash's (`/home/macro/Repos/pravash`, at its tag 2.0.0, `scripts/oracle/`),
which are impetus's, kimiya's and tanmatra's: every port's harness reads the same files. This README records what is
specific to pramana.

## How the corpus was proven

Until ADR 010, a Rust generator linked against `rust-old/` wrote the corpus through 1.3.0's `oracle` hooks (the
private functions the corpus names, such as `sample_gamma_standard`). Before it was removed, `gen.py --compare`
matched its corpus on every row of every module: 329,431 rows, fn, class, inputs and outputs, a NaN's payload aside
(class A matches any NaN). After `validate.py --write-cr`, the overlays were byte-identical and the parity replay gave
the same result. The models are that proof's record: change one and its rows move.

## Rules

- **`rust-old/` is read, never built or edited.** A model is transcribed from its source text, in its operation order.
  A wrong 1.3.0 value is fixed in Rust as 1.3.x by the maintainer, its model updated, and the corpus regenerated. It is
  never patched in a `.tsv`.
- **No Rust** (ADR 010): no Cargo crate, no Rust script and no Rust toolchain. A new proof is a Python model, with
  MPFR, exact arithmetic or NIST StRD as the reference.
- **The output is deterministic.** Two runs give byte-identical files. Grids use only + − × ÷, `sqrt` (correctly
  rounded by IEEE 754), `floor`, decimal parsing, bit construction and seeded xorshift. Never a transcendental, a
  timestamp or a hash order.
- **The provenance is pinned.** Every header records `pramana 1.3.0's models in Python (scripts/golden), libm: glibc
  2.44 x86_64 fma`. `gen.py` refuses to run on another glibc, machine or a CPU without FMA, and `validate.py` refuses a
  corpus whose header names another, because the rows hold
  that glibc's bits.
- **Where 1.3.0's transcendentals came from** (`nm -D` on 1.3.0's build, rustc 1.100.0), and so how the models compute
  them:

  | Source | Functions | Model |
  |---|---|---|
  | glibc's libm (dynamic) | `exp`, `log` (`ln`), `log1p` (`ln_1p`), `expm1` (`exp_m1`), `pow` (`powf`), `sin`, `cos`, `tan`, `atan`, `log2` | the same glibc function, through ctypes |
  | compiler_builtins (linked in) | `cbrt` | MPFR's correctly rounded cbrt, which every row matched |
  | inline code | `sqrt`, `abs`, `floor`, `fract`, `min`, `max`, `clamp`, `is_nan`, `is_finite`, `total_cmp`, `powi` with a literal exponent, the casts, the fdlibm word operations | exact, in Python |
- **Modules arrive with their milestone.** Each starts with its emitter, `emit/m_<module>.py` with the grid from the
  port plan §7, its models in `validate.py`, and its name in `gen.py`'s `MODULES`. A model is written from
  `rust-old/src` and checked against an independent reference where one exists (MPFR, exact rationals, NIST StRD).

## The modules

- **`fmt.tsv`** (M1 part d1, `emit/m_fmt.py`): serde_json 1.0.154's text for 25,200 doubles: every power of two and
  of ten with its neighbours, the integers to 1,000, short decimals, a log-uniform sweep across the form switches,
  and seeded bit patterns. pramana's JSON writes this text byte for byte (port plan D5). serde_json is a dependency
  here, pinned to `rust-old/Cargo.lock`'s version. `validate.py` rebuilds every row from Python's own shortest
  digits (`repr`, ties to even as serde_json's zmij), and 62 of the inputs are exact ties.
- **`json.tsv`** (M1 parts d3a, d3b and d4, `emit/m_json.py`; from M3 part a1, Normal's codec, from part a2, Uniform's,
  Exponential's and Bernoulli's, from a3, Cauchy's and Weibull's, from b1, Gamma's and ChiSquared's, from b2, Beta's,
  StudentT's and FDistribution's, from c1, Poisson's, from c2, Binomial's, and from d2, MultivariateNormal's, written
  with its cached fields and read without them), 9,392 rows. The reading rows are
  `serde_json::from_slice::<T>`, with `float_roundtrip` on, on 4,725 documents. T is one of:
  - each value type 1.3.0's serialized types are made of (`f64`, `u64`, `usize`, `bool`, `String`, `Vec<f64>`,
    `Vec<u64>`, `Vec<String>`, `Vec<Vec<f64>>`);
  - two test structs, `Pair` and `Shapes` (serde derive, with `serde` pinned to `rust-old/Cargo.lock`'s version), for
    derive's struct rules;
  - 1.3.0's two enums, `Kernel` (unit variants) and `PramanaError` (newtype variants).

  The input is the document's bytes (`s:`, which need not be UTF-8), and the output the value's tokens or
  `E:Deserialize`, serde_json's refusal. `validate.py` re-reads every document with its own model of serde_json's
  reading, written from serde_json's source.

  Part d4 adds:
  - **the error codec's reading** (`json::PramanaError::code`, 102 rows): the variant alone, the message dropped
    (ADR 007 row 8);
  - **the writing rows** (`json::write::<T>`, 1,382 rows): `serde_json::to_vec` of seeded values of every shape, the
    value's tokens in and serde_json's text out. `PramanaError`'s variants are written with an empty message, as
    pramana writes a code (ADR 007 row 8, amended). `validate.py` re-writes each with its own model of serde_json's
    writing: the escape table, the f64 text model it checks `fmt.tsv` with, and the struct and enum forms.
- **`debug.tsv`** (M1 part f, `emit/m_debug.py`): Rust's derived `Debug`, `{:?}` and `{:#?}` (D12), of 1.3.0's types
  as each milestone ports them: in M1, `SimpleRng` from 25 seeds and each `PramanaError` variant with an empty
  message; from M3 part a1, `Normal` at 24 parameter pairs, and `debug::f64`, Rust's `{:?}` of `fmt.tsv`'s 25,200
  doubles (an f64 field's form); from part a2, `Uniform`, `Exponential` and `Bernoulli` at up to 16 parameters
  each; from a3, `Cauchy` and `Weibull` at 16 each; from b1, `Gamma` and `ChiSquared` at 16 each; from b2, `Beta`,
  `StudentT` and `FDistribution` at 16 each; from c1, `Poisson` at 16 rates; from c2, `Binomial` at 16 (n, p); from d2,
  `MultivariateNormal` at the codec's 12 cases, its lists nested. The last input is 0 for `{:?}` and 1 for `{:#?}`.
  `validate.py` models the derive's struct and tuple text, and an f64's from Python's shortest digits, with an exact
  tie, which `repr` breaks to even, redone with Rust's upper choice.
- **`dist.tsv`** (M3, `emit/m_dist.py`): 1.3.0's distributions, named by Rust's path (`Normal::pdf`), and 1.3.0's
  `standard_normal` hook. Part a1, 12,882 rows: `Normal::new` on a 16-value grid of each parameter (the fields, or the
  error); the pdf and cdf of N(0, 1) at x = k/16 on [−40, 40], of eight more fixed (μ, σ) at z = k/4 on [−40, 40] and
  the specials, of 40 seeded pairs at z = −40 … 40 by 2.5, and at 1,000 seeded triples; the mean and variance; 10⁴ draws
  of N(0, 1) and 256 of each other fixed pair from three seeds; 1,024 Box–Muller variates from three seeds. The
  constructor, mean and variance are class A, the rest class C. Part a2, 44,739 rows: `Uniform`, `Exponential` and
  `Bernoulli` the same way, each constructor on a 20-value grid, the pdf and cdf across and beyond the support, at its
  edges and their neighbours, at the specials and at 1,000 seeded points, and 90 streams. All class A but Exponential's
  pdf, cdf and draws (class C: glibc's exp, expm1 and ln). Part a3, 33,360 rows: `Cauchy` and `Weibull` the same way,
  Cauchy's pdf at far z where z² overflows, and Weibull's mean and variance also at 221 shapes from 5e-324 to f64::MAX.
  Class C but the constructors and Cauchy's pdf, mean and variance. Part b1, 19,461 rows: `Gamma` and `ChiSquared` the
  same way, the pdf and cdf also around the mode, shapes from 5e-324 to f64::MAX (2e9 and 4e9 past T1's 10⁹), and
  `sample_gamma_standard`, 1.3.0's Marsaglia–Tsang hook. Class C but the constructors, means and variances. Part
  b2, 36,081 rows: `Beta`, `StudentT` and `FDistribution` the same way, and 1.3.0's Student-t and F tails
  (`student_t_two_tailed`, `student_t_cdf`, `f_cdf_sf`, both of the last's values) on their own grids. Class C but the
  constructors, means and variances. Part c1, 8,463 rows: `Poisson` the same way, the pmf and cdf at the integers, off
  them and around the mean, streams either side of the sampler's switch at λ = 30, and `sample_poisson_ptrs`, the
  1.3.0's PTRS hook. Part c2, 8,070 rows: `Binomial` the same way, n an `i:` token holding its u64 word (u64::MAX is
  `i:-1`), for n from 1 to u64::MAX, and streams either side of 64 trials. Part d2, 3,575 rows (`emit/m_mvn.py`):
  `MultivariateNormal`'s constructor (L and log det Σ through 1.3.0's `mvn_factor`, or the error), `log_pdf`,
  `pdf` and draws, the inputs `i:d`, the mean as `v:d`, the covariance's rows and columns as `i:` tokens and its
  entries as `v:rows·cols`, row-major. M3's gate gives 10⁴ draws a seed to the first case of each further sampling
  algorithm: Gamma's boost below α = 1, PTRS, Beta splitting and MultivariateNormal's vectors.
  `validate.py` models every row three ways, as `special`'s, and writes `dist.cr.tsv` (a glibc primitive's misround)
  and `dist.ref.tsv` (Normal's cdf on the T1 Φ; Weibull's moments and the gamma family's pdfs on the T1 lnΓ or ln B;
  their cdfs and the tails on the T1 incomplete gamma or beta).
- **`linalg.tsv`** (M3 part d1, `emit/m_linalg.py`): hisab 1.4.0's `cholesky` and `cholesky_solve`, which 1.3.0
  calls, through its `pub use hisab`. The factor on the empty matrix, 1×1 and 2×2 edges (every pivot class; singular,
  indefinite and non-symmetric matrices; NaN and ∞ off the diagonal), seeded SPD matrices to n = 64, the Hilbert
  matrices to n = 14 and Lehmer's and the [2, −1] tridiagonal, scaled; 13 of its 70 rows are hisab's refusal,
  `E:InvalidParameter`. The solve with every factor against unit, seeded, zero and NaN-bearing right sides, with hand
  factors (a zero diagonal, junk above it) and at n = 0: 612 rows. A matrix is `v:n²` and its entries row-major. All
  class A; `validate.py` recomputes each row in hisab's order.
- **`bridge.tsv`** (M1 part e3, `emit/m_bridge.py`): the eleven bridges on special-value grids, the 1e-15 floors and
  their neighbours, empty, single, mismatched and NaN-bearing slices, the fits' skipped records, and seeds. Class B,
  except the likelihood and the two fits (class C). A slice of pairs is `v:n` then each pair's `i:` and `f:` tokens;
  a tuple is its elements in order. `validate.py` models all eleven in Rust's operation order, through glibc and
  MPFR.
- **`combinatorics.tsv`** (M1 part e2, `emit/m_combinatorics.py`): `factorial`, `permutations` and `combinations` on
  probe P1's grid (n from 0 to 40, the u128 edge 130–133, 2³², 2⁶³, u64::MAX, each against an r grid, and 200 seeded
  pairs), and `stirling_approx` (class C) on 315 n. A u128 result is two `i:` tokens, its low word then its high
  word. `validate.py` recomputes the counts with exact integers in 1.3.0's checked loops, Stirling through glibc's
  pow, and its correctly rounded rows through MPFR's.
- **`rng.tsv`** (M1 part e1, `emit/m_rng.py`): 1.3.0's `SimpleRng`: the first 256 draws from 40 seeds, and 10⁶-draw
  FNV-1a digests from six. `validate.py` re-draws each with its own xorshift. `json.tsv` gains SimpleRng's codec
  rows in the same part.
- **`special.tsv`** (M2, `emit/m_special.py`): 1.3.0's `src/math.rs` through its `oracle` hooks, its rows named by
  Rust's path, `math::<fn>`. Part a1 records `erf` and `erfc` at every high word fdlibm branches on, with the five
  doubles either side and 24 seeded low words in the high word at and below it, both signs, then seeded sweeps of
  each branch, tiny and wide sweeps and k/32 on [−30, 30]; and `normal_cdf` and `normal_sf` on that grid times √2,
  k/16 on [−40, 40] and seeds. Part a2 records `ln_gamma` (its switch at ½, its 1e-300 cutoff near 0, the negative
  integers and half-integers, the roots, sweeps to ±10³⁰⁶), `stirling_error` (its switch at 10), `bd0` and
  `ln_gamma_kernel` on x = m·r and x = a·r for fixed ratios over seeded scales, and `ln_beta` on a pairwise shape grid
  from 10⁻³ to 10¹², seeds, and NaN, ±0 and negative shapes. Part a3 records `gamma_inc` (P and Q, two outputs) at
  its switches x = a + 1 and a = 10⁹, near the mode x = a ± j√a, on fixed ratios x = a·r over seeded shapes, for the
  χ² shapes k/2, for shapes from 10⁻³⁰⁰ to 10⁻⁸ (where the series' clamp binds), and where the prefactor underflows;
  and the two regularized wrappers on seeds. Part a4 records `beta_inc` (I and 1 − I from a, b, x and y) on a pairwise
  shape grid against eleven x, at its side switch, at the mean ± j standard deviations for two large shapes, in its
  callers' forms with x and y each computed exactly (Student's t, F), with a y that is not 1 − x, and for shapes from
  10⁻³⁰⁰; and `regularized_incomplete_beta` on seeds and out-of-range x. All class C. `validate.py` transcribes each function and re-derives
  every row through glibc's exp, ln, log1p and sin (and the correctly rounded cbrt, as Rust's compiler_builtins
  gives); `special.cr.tsv` holds the rows that move when they are correctly rounded.
- **`descriptive.tsv`** (M4, `emit/m_descriptive.py`): 1.3.0's `descriptive.rs`. Part a1, the fourteen statistics
  on empty, special, constant, overflowing and non-finite slices, probe P6's zero-heavy slices (the stable rule's zero
  sign, ADR 007 row 14) and long sorted, reversed and tie-heavy ones; a2, `KernelDensity::evaluate_grid` (34 data sets,
  four kernels, eight bandwidths and Silverman's) and `correlation_matrix`; a3, `pca`; c, NIST StRD's nine univariate
  sets. The statistics class A, the KDE and PCA class C. Its models are validate.py's `DESC`.
- **`hypothesis.tsv`** (M4, `emit/m_hypothesis.py`): 1.3.0's `hypothesis.rs`. Part b1, the six tests on seeded, tie-
  and ±0-heavy, overflowing and non-finite samples, every refusal and the levels at (0, 1)'s ends; the one-sample KS
  test's CDF is an `e:Cdf.<Name>` token (validate.py's `KS_CDFS`, the harness's twins); b2, the private `t_quantile`
  and `z_quantile` and the three intervals; c, NIST StRD's eleven ANOVA sets. Class C; the models are `HYP` and
  `HYP_B2`. `linalg.tsv` gains hisab's `eigen_symmetric` (part a3), modelled by `LINALG_C`.
- **NIST StRD** (M4 part c, `strd.py`): the univariate, ANOVA and linear least squares sets, NIST's files committed
  in `strd.tar.xz` (12 KB; NIST's server refuses GitHub's runners) and unpacked into `build/strd/` when missing, each
  pinned by sha256. `python3 -I -B scripts/golden/strd.py .` prints each certified
  value's LRE from the models, which the replay proves equal to the port (port-parity §10.3).
- **`json.map.tsv`** (ADR 007 row 16), written by `validate.py --write-cr`. These are the rows serde_json reads only
  by skipping a member that nests past 128 levels, which bayan refuses whole. `validate.py` finds them by counting
  the document's depth itself. They map to `E:Deserialize` and pass as accepted (ADR 7). Until 2.0.3 the overlay also
  held the rows whose skipped member has a duplicate key or a lone surrogate (381 rows in all), which the port reads
  now.
- **The constants come from the source** (`emit/m_constants.py`, on `validate.py`'s `python_constants`).
  - **Why from the source:** pramana's constants are private, so no API exposes them. The extractor reads every
    `const` item in the library code, function-local tables included, parses each literal as Rust does (correctly
    rounded decimal), and proves the list complete against a plain count.
  - **The proofs:** the models compute with the extracted values, so every row that uses a constant checks it: the
    fdlibm table through `erf` and `erfc`; Lanczos, `G` and `LN_SQRT_2PI` through `ln_gamma`; Acklam, `P_LOW` and
    `P_HIGH` through `z_quantile`; the KS constants through `kolmogorov_sf`; the two sampler thresholds through the
    draws. All of them matched the Rust corpus.
  - **Two more checks:** `probe_tables.py` compiles `src/constants.cyr` and checks each value's bits, and
    `scripts/crverify/consts.py` proves the port's own derived constants from MPFR.
- **`special.ref.tsv`** (M2 part b, ADR 009's T1), written by `validate.py --write-cr`: for each `special` row a T1
  function moves, its true value (MPFR), or downstream Rust's formula on the T1 functions' values as the port computes
  them, and correctly rounded primitives. `validate.py` models every row three ways (glibc, correctly rounded primitives, and the
  reference) and writes a moved row to `.cr.tsv` when only a primitive's rounding moves it, else here. The harness
  compares a reference row under the function's `_par_c_bound`, ADR 009's bound for a T1 function (0 for erf and
  erfc, from part b1; 1 for Φ and 1 − Φ, from part b2, whose true values are `mpfr_ref.py`'s `ncdf` and `nsf`:
  ½·erfc(∓z/√2) at 1,024 bits, rounded once; 2 for lnΓ, from part b3, mixed for x < 0 through `_par_c_mixed`).
  A row downstream of a T1 function is Rust's formula on the T1 function's own value (ADR 009 as amended
  2026-11-16), so `validate.py` models the T1 functions that aren't correctly rounded as the port computes them:
  - `t1_ln_gamma`, P9's lnΓ on MPFR's double-double logarithms (`mpfr_ref.ln_dd`) and libm 0.2.16's coefficients;
  - `t1_gamma_inc` (part b4), src/gammainc.cyr step for step, on kimiya's Dekker product, MPFR's double-double
    logarithms and exponentials (`mpfr_ref.ln_dd`, `mpfr_ref.exp_dd`, with the exp core's exponent taken as the port
    takes it) and MPFR's γ and ζ(k) (`mpfr_ref.zeta_table`). It feeds the two regularized wrappers;
  - `t1_beta_inc` (part b5), src/betainc.cyr step for step on the same toolkit, with Rust's form (`sp_beta_inc`) past
    max(a, b) = 1e9. It equals the port on all 6,219 golden inputs in T1's range, and feeds
    `regularized_incomplete_beta`.

  The incomplete gamma's own rows (part b4) take their true P and Q from `mpfr_ref.gamma_pq`: check.c's 320-bit
  series or continued fraction through ctypes, wider below a = 2^-10. A row at a = 1e9 takes about 10 s, so
  `validate.py` runs them in a process pool and caches them in `build/golden/`, under a hash of the reference's source
  and the MPFR version. The first run takes a few minutes; later ones read the cache. The harness's bound for them is
  `_par_c_gamma_bound`: 4 ulp for a in [1e-3, 1e5], 0 for the edges and the Wilson–Hilferty rows past 1e9.

  The incomplete beta's own rows (part b5) take their true I and 1 − I from `mpfr_ref.beta_ic`: check.c's continued
  fraction through ctypes, with x and y held exactly (the smaller as given, the other as 1 − it) and the precision grown
  for a tiny complement. `validate.py` pools and caches them as for `gamma_inc` (5,714 inputs, about 50 s). The
  harness's bound is `_par_c_beta_bound`: 8 ulp for a and b in [1e-3, 1e5], 0 for the edges, an infinite shape and the
  rows past 1e9, where Rust's form stays. In between, as for `gamma_inc` outside its domain, `_par_c_vs_rust` holds each
  output to 1.3.0's own error.

| Module | Milestone | Golden rows | Golden emitter | Generated Cyrius / correctly rounded rows |
|---|---|---|---|---|
| `constants` | M0 | 112 | `emit/m_constants.py` | `src/constants.cyr` and the harness's lookup `tests/constants_rows.cyr` |
| `math` | M0 | 35,597 | `emit/m_math.py` | `math.cr.tsv`, 76 rows |
| `fmt` | M1 d1 | 25,200 | `emit/m_fmt.py` | — |
| `json` | M1 d3a–d4, e1, M3 a1–d2, M4 a2–b2, M5 a–c, M6 a–b, M7 a–b | 11,533 | `emit/m_json.py` | `json.map.tsv`, 114 rows (ADR 007 row 16) |
| `rng` | M1 e1 | 46 | `emit/m_rng.py` | — |
| `bridge` | M1 e3 | 5,553 | `emit/m_bridge.py` | `bridge.cr.tsv`, 0 rows (glibc's exp, ln and log2 are correctly rounded on every input) |
| `debug` | M1 f, M3 a1–d2, M4 a2–b2, M5 a–c, M6 a–b, M7 a–b | 25,992 | `emit/m_debug.py` | — |
| `dist` | M3 a1–e | 166,631 | `emit/m_dist.py`, `emit/m_mvn.py` | `dist.cr.tsv`, 1,283 rows (glibc's exp, expm1, ln, ln_1p, cos, tan or pow misrounded in a pdf or cdf value, a moment or a draw); `dist.ref.tsv`, 31,437 rows (Normal's cdf on the T1 Φ, 2,699; Weibull's moments on the T1 lnΓ, 1,100; the gamma family's and the discrete distributions' pdfs on the T1 lnΓ or ln B, 9,947; their cdfs and the Student-t and F tails on the T1 incomplete gamma or beta, 17,691) |
| `linalg` | M3 d1, M4 a3 | 805 | `emit/m_linalg.py` | `linalg.cr.tsv`, 9 rows (a glibc misround of atan, cos or sin moving the Jacobi) |
| `descriptive` | M4 a1–a3, c | 24,497 | `emit/m_descriptive.py` | `descriptive.cr.tsv`, 6 rows (the KDE's exp, the PCA's Jacobi) |
| `regression` | M5 a, d | 571 | `emit/m_regression.py` | `regression.cr.tsv`, 1 row (a logistic fit's exp) |
| `timeseries` | M5 b, d | 1,331 | `emit/m_timeseries.py` | — |
| `bayesian` | M5 c | 2,005 | `emit/m_bayesian.py` | — |
| `ai` | M7 b | 2,721 | `emit/m_ai.py` | `ai.ref.tsv`, 13 rows (the t-test tool's p-value on the T1 incomplete beta) |
| `soorat` | M7 a | 363 | `emit/m_soorat.py` | `soorat.cr.tsv`, 0 rows (arithmetic only) |
| `monte_carlo` | M6 b | 1,608 | `emit/m_monte_carlo.py` | `monte_carlo.cr.tsv`, 19 rows (a glibc misround of ln, cos or exp moving a chain) |
| `markov` | M6 a | 2,884 | `emit/m_markov.py` | `markov.cr.tsv`, 0 rows (glibc's ln is correctly rounded on every log-likelihood and Viterbi input) |
| `hypothesis` | M4 b1–b2, c | 1,608 | `emit/m_hypothesis.py` | `hypothesis.ref.tsv`, 414 rows (the p-values and intervals on the T1 incomplete beta and gamma and Φ); `hypothesis.cr.tsv`, 2 rows |
| `combinatorics` | M1 e2 | 2,405 | `emit/m_combinatorics.py` | `combinatorics.cr.tsv`, 0 rows (glibc's pow is correctly rounded on every Stirling input) |
| `special` | M2 a1–a4, b1–b5 | 58,101 | `emit/m_special.py` | `special.ref.tsv`, 20,621 rows (b1: erf and erfc at their true values, 1,074; b2: Φ and 1 − Φ at theirs, 5,574; b3: lnΓ at its, 2,441; b4: the incomplete gamma's P and Q at theirs, 3,669; b5: the incomplete beta's I and 1 − I at theirs, 4,834; and the rows downstream of them on T1's values, 3,029, among them gamma_inc's 510 Wilson–Hilferty rows and the three wrappers' 777); `special.cr.tsv`, 91 rows (glibc's log1p, exp or ln misrounded in bd0, the kernel and ln B, 87; two `beta_inc` rows whose true value is Rust's form on correctly rounded primitives; one Wilson–Hilferty `gamma_inc` row; and part a1's last erfc row, where fdlibm on a correctly rounded exp already gives the true erfc) |

## Format 1

Five header lines, then one row per call:

```text
fn <TAB> class <TAB> inputs <TAB> outputs <TAB> note
```

- **Header:**
  1. `# pramana golden corpus, format 1: <module>`
  2. `# oracle: <provenance>. Generated by scripts/golden; do not edit.` (the word `oracle` is the format's)
  3. the regenerate command
  4. the column legend
  5. `# rows: <n>`

  A `.cr.tsv` file (the siblings' correction format, which `tests/parity_core.cyr` reads) also has five header lines,
  naming the provenance of the rows it corrects and MPFR. Its rows have four columns: `fn <TAB> inputs <TAB> outputs
  <TAB> note`. The fn and inputs are the golden row's, byte for byte, and are the key.
- **Tokens** (space-separated; `-` when a list is empty):
  - `f:<16 hex>`: an f64 as its bit pattern, lowercase;
  - `i:<decimal>`: an integer, or a boolean as 0 / 1. A 64-bit word ≥ 2⁶³ (a u64, or `as usize` of a huge value) reads
    negative;
  - `e:<Enum>.<Variant>`: an enum variant;
  - `s:<percent-encoded UTF-8>`: a string (every byte outside printable ASCII, and `%`, as `%XX`);
  - `n:`: `None`;
  - `E:<Variant>`: `Err(PramanaError::<Variant>)`, with the payload not compared. `E:Deserialize` is serde_json's own
    refusal, which pramana reports as `PMN_ERR_DESERIALIZE` (port plan D6);
  - `v:<len>`: a sequence, whose element tokens follow;
  - a u128 is two `i:` tokens, its low word then its high word.
- **Classes** (port plan §6):
  - **A** exact (NaN matches any NaN);
  - **B** ≤ 2 ulp, expected 0;
  - **C** transcendental: 0 ulp against the `.cr.tsv` row where one exists, otherwise against this row, with a
    zero's sign compared too (from M3 part a3: +0 and −0 are 0 ulp apart);
  - **D** relative ≤ 1e-12, or a bound set before the first comparison;
  - **S** streams and **R** references arrive with their modules.
- **The note** is a human rendering of the same call, for review only; the harness ignores it. A `.cr.tsv` note
  also says how far off glibc was.

## validate.py

Standard library plus ctypes (glibc's libm and MPFR). It holds the models `gen.py` writes with, and re-checks a corpus
independently of how it was written:
- it parses every file (header, row count, five fields, classes, tokens), and checks that `modules.txt` lists
  exactly the generator's files;
- it recomputes every class-A/B `math` row in Python, in Rust's operation order. That includes LLVM's
  square-and-multiply `powi`, Rust's `fract`, and the saturating `as usize`;
- it recomputes every glibc class-C row by calling the same glibc function through ctypes;
- it proves every `cbrt` row correctly rounded with MPFR;
- it rebuilds every `fmt` row from Python's shortest digits, and reads every `json` document with a model of
  serde_json 1.0.154's reading (its strict grammar, `-0` as a float, Rust's `as f64`, surrogate pairing, UTF-8 by
  Python's strict decoder, every float by Python's correctly rounded `float`);
- it computes the correctly rounded value of every class-C row with MPFR, and writes (`--write-cr`) or checks the
  rows where glibc's differs.

**Tamper checks (2026-11-15):**
- a one-bit change to an `exp` row fails it;
- an edited `.cr.tsv` row fails it;
- a header naming glibc 2.45 is refused with a `PROVENANCE` line.
