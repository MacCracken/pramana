# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

## [2.0.3] - 2026-12-24

The toolchain moves from cyrius 6.7.18 to 6.7.24, whose stdlib (with ganita 1.5.1 and bayan 1.11.7) has what ten of
pramana's sixteen stand-ins were waiting for. Their code is gone, about 3,500 lines of `src/`, and the library's own
functions are called in its place. No public function changes. Every number the golden corpus holds comes out with
2.0.2's bits. What changes: 267 of its rows, JSON documents that 1.3.0 reads and 2.0.2 refused, match now, and so do two
kinds of NaN argument that the corpus doesn't have (**Fixed**). The measurements are in
[`port-parity.md`](docs/development/port-parity.md) §15.

A program that builds with pramana's bundle needs cyrius 6.7.23 or later (`f64_fma`, `lib/float_text.cyr`), and
`cyrius deps` vendors two more stdlib leaves, `float_text` and `sort`. **Vendors of pramana's source:** read the last
section of this entry before moving your tag.

### Changed
- **cyrius 6.7.24** (`cyrius.cyml`, `cyrius.lock`, `lib/`).
- **The stand-ins are the libraries' own functions now** (ledger L1–L3 and L10–L16, port plan §10):
  - exp, ln, exp_m1, ln_1p, powf, sin, cos, tan, atan and log2 are ganita's correctly rounded tier,
    `ganita_f64_<f>_cr`, from the same sources as the copies they replace. `src/mathx.cyr` is the one place that calls
    it;
  - min, max, clamp, the trunc-based fract, `u64 as f64`, `as usize`, `total_cmp` and `is_nan` are the stdlib's, and so
    are NaN, ±∞ and ε (`F64_NAN` and its like);
  - the sorts are `lib/sort.cyr`'s. The order statistics keep Rust's values and the input order of ±0 (ADR 007 row 14);
  - f64 text, serde_json's, `{:?}`'s, `{}`'s and `{:.4}`'s, is `lib/float_text.cyr`'s;
  - JSON is bayan's tree, with its options that keep duplicate keys and out-of-range numbers, and no pass over the text
    before it. Only a text that bayan refuses is looked at again, for strings that are not text. A document past 512 MiB
    is no longer refused by its length, only when memory runs out or an array holds more than 2²⁸ elements;
  - erf and erfc use the stdlib's `f64_fma`, where an exact fma was built from products and sums.
- **What stays, and why** (ledger): the double-double ln and exp cores under the special functions (L8: ganita has them
  in scope for later); 1.3.0's Cholesky pair, whose summation order ganita declined (L4); the JSON readers, whose
  verdicts `#derive` doesn't give (L7). hisab 3.6.0's polynomial fit and eigensolver (L5, L6) and hoosh 2.13.2's client
  bundle (L9) would move results or add features, so they are on the roadmap for 2.1.0.
- **A `src/` file has no includes.** Seven named another module for `cyrius lint`, which resolves `[lib]` itself now.
- **CI installs the toolchain from a downloaded script.** The setup action piped `curl` into `sh`, which runs half a
  script when the connection drops. It downloads the installer whole, with retries, then runs it.
- **CI's test step asks for the parity replay's summary line.** wine ends a program with status 0 when its server goes
  away, so a PE replay that stopped halfway would pass.
- **The LICENSE notice says version 3 only**, as the manifest always did.

### Fixed
- **A JSON document that 1.3.0 reads by skipping a member unread is read in two more cases** (ADR 007 rows 16 and 19).
  2.0.2 refused the whole document when a member the type doesn't have, or MVN's cached factor, held a duplicate key or
  a lone surrogate. Such a member is skipped now, as serde_json skips it, and a lone surrogate in a field that is read is
  still refused: 267 golden rows go from an accepted refusal to a match, and none the other way. A document nested past
  128 levels is still refused whole (114 rows).
- **A repeated key keeps its last value**, as 1.3.0's `HashMap` and `Value` keep it, in a `QueryResult`'s `values` and in
  an AI tool's arguments. 2.0.2 refused the document. `PmnQueryResult_new` still refuses two equal keys.
- **`cbrt` of a signaling NaN is that NaN, quiet**, as in 1.3.0. It came back as it was; ganita quiets it now.
- **`powf` of two NaNs is the base's, quiet, on every target.** On aarch64 a signaling exponent came back before a quiet
  base, so the bits differed between targets.
- **The parity replay's digests see a sign.** Their fold carried a word's top bit only upward, out of the word, so a sign
  flipped in an even number of results left a digest as it was. A right shift follows each multiply now. 2.0.2's code
  and this one were compared under the new fold: 19 of the 20 modules give the same digest over every result word, and
  the twentieth, json, differs only by the documents now read. No golden value was re-recorded: `json.map.tsv`, the list
  of accepted refusals, is the one corpus file whose sha256 moved.
- **The docs promised the same bits on every target without an exception.** There is one, in 2.0.2 as well: a NaN that
  the arithmetic makes (∞ − ∞, 0/0) has the hardware's sign, set on x86_64 and clear on aarch64. The README,
  SECURITY.md, the migration guide and ADR 007 row 11 say so.

### Added
- Tests for what the conversions leave to pramana (`cyrius test` runs 2,149 checks, 2.0.2's 1,987):
  - `tests/json.tcyr`: which strings are text, by Rust's rules, byte by byte and escape by escape, in a member that is
    skipped and in one that is read; the text beside such a string, for each of the 65,536 code units, for the pairs at
    the surrogates' edges and for 4,368 strings pieced together from escapes and bytes; what a `Value` refuses; the
    nesting bound whatever bayan's default is; the tree's arena past its first size, and a builder that can't grow; what
    a refused document leaves behind; a type of ten fields;
  - `tests/ai.tcyr`: repeated keys, a name that is not text, the order of the values and of the summary's columns for
    every three of fifteen names, the bounds of `{:.p}`, and what is written to a pool slot beyond a claim;
  - `tests/mathx.tcyr`: nine NaNs, signaling and quiet, through all ten transcendentals, cbrt and both sides of powf,
    and each function where it is exact;
  - `tests/descriptive.tcyr`: the sort and the mode against their definitions on 3,000 short slices of zeros and ties,
    the mode where the sort's scratch behind its copy looks like one more element, the selection on two inputs that
    spend its budget of partitions, which no test reached (what is left to sort ends before the copy's end in one and
    with it in the other), and that nothing is read past the data or written past the scratch.
- `scripts/upstream_ledger.py --check` fails when a request that a closed row names doesn't exist, as it did for open
  rows.

### Performance
2.0.2 on cyrius 6.7.18 against 2.0.3 on 6.7.24, the same benches interleaved and pinned to one core of a busy shared
host, the least of two to five rounds each. Over the 169 rows the median is 0.70 of 2.0.2's time, most of it the
compiler's: rows whose source did not change moved as much. Every result the benches print is unchanged. By the clock 19
rows read slower, on a host whose load was climbing; counted in CPU cycles they take 0.62 to 0.84 of 2.0.2's
([`benchmarks-rust-v-cyrius.md`](docs/benchmarks-rust-v-cyrius.md), its last section).
- **erf and erfc** 1.19 → 0.26 µs a call and, for x ≥ 2.857, 4.85 → 0.85 µs; **Φ** 2.76 → 0.64 µs.
- **ln Γ** 362 → 173 ns; **the incomplete gamma** 15.2 → 8.9 µs and **beta** 40.3 → 21.1 µs, for shapes up to 10.
- **JSON:** 100 f64s read in 157 → 66 µs and written in 694 → 230 µs.
- **`pmn_mode`** of 10,000 values 1.55 → 0.84 ms; **`pmn_ks_two_sample`** of 1,000 and 1,000, 458 → 246 µs.
- **Binary size.** With `[build] dce`, the example programs go from 595,968–1,628,184 B to 70,960–210,264 B, and the
  skeleton from 407,872 to 16,896 B: the compiler drops the constant data that no code reaches, too.

### Removed
- `src/crmath_ext.cyr`, `src/fmtf.cyr` and `scripts/vendor_fmtf.py`, with CI's step for the last.
- About 150 internal functions and constants, none of them public.

### For the vendors of pramana's source
- **`src/crmath.cyr` and `src/crmath_data.cyr` are the double-double kernel only:** `_pmn_km_two_sum`, `_fast_two_sum`,
  `_two_prod`, `_ro_sum`, `_rn3`, `_cr_pow2`, `_exp_core` and `_ln_core`, with two tables (32,768 B) and 17 scalars.
  Every `_pmn_km_cr_*` function but `_pmn_km_cr_pow2` is gone, and so are `_pmn_cr_log1p`, `_pmn_cr_tan`,
  `_pmn_cr_log2` and the accurate cores. A copier of those (ganita, sangha, jantu and jivanu have copied from 2.0.1 or
  2.0.2) keeps its tag, or calls `ganita_f64_<f>_cr` from cyrius 6.7.19's stdlib or later.
- **`src/crerf.cyr` calls `f64_fma`** (cyrius 6.7.23 or later) in place of `_pmn_cm_fma` and `_pmn_cm_fma_tiny`, and
  `_pmn_exp` in Φ's helper. Its values are 2.0.2's. brahmanda (erfc) and khanij (erf, erfc) copy it at 2.0.2.
- **`src/special.cyr`, `src/gammainc.cyr` and `src/dd.cyr`** call the stdlib's `f64_min`, `f64_max`, `f64_clamp` and
  `f64_to_u64_sat` and read its `F64_NAN` and `F64_INFINITY` (cyrius 6.7.21 or later) where they used pramana's own.
- **`src/json.cyr` has no pass over the text before bayan's, and `src/pool.cyr` no `_pmn_copy_words`** (the stdlib's
  `memcpy` moves words since cyrius 6.7.19). bodh took parts of both from 2.0.1, and jantu parts of the first.

## [2.0.2] - 2026-12-08

A patch that re-vendors kimiya 2.0.2's correctly rounded primitives, so that sangha 2.0.2, which copies kimiya's set
from pramana's tag, can follow. No public function changes. Every result is bit-identical to 2.0.1's except a NaN's
bits on the NaN inputs named under **Fixed**: the golden replay (315,210 rows ok and 54,353 accepted, on x86_64 ELF,
PE and aarch64) passes as before, with every module's digest of every result word equal to 2.0.1's on each target.
The measurements are in [`port-parity.md`](docs/development/port-parity.md) §14. Vendors of pramana's source: read the
last section of this entry before re-vendoring.

### Changed
- **The vendored tables are `const` string literals** (crmath; ledger L1). `scripts/vendor_crmath.py` copies from
  kimiya's tag 2.0.2 (`a4e70e2`). It now gathers the `const` items of kimiya's `src/mathx_data.cyr` as well as its
  `var`s: the 8 tables pramana reads, 53,152 B (`_PMN_KM_CR_EXP_T`, `_EXP_ACC`, `_LN_T`, `_LN_ACC`, `_SC_T`, `_TWOPI`,
  `_ATAN_T`, `_ATAN_ACC`), are each one `const NAME = "\xHH…";   #skip-lint` line, and the 51 scalars stay `var`s.
  Each line is kimiya's byte for byte, with only its name renamed. Word i of table T is `load64(T + 8·i)`, read
  without `&`, which cyrius 6.7.18 refuses on a const.
  - pramana's own reads: `_pmn_log1p_td` (`src/crmath_ext.cyr`) drops its six `&`. The 58 vendored functions come back
    from the tag already fixed.
  - Static data, a program that includes only `dist/pramana.cyr` with its stdlib leaves (`size -A`): `.bss` 97,728 →
    44,528 B on x86_64 ELF and 97,472 → 44,320 B on aarch64. The tables' bytes move to `.rodata`, which the
    compiler's `large static data` advisory (past 131,072 B) does not count. The compiler stores identical literals
    once, so kimiya's copy, pramana's and every other vendor's copy of a table share one stored copy in a program.
    Checked: a program that includes `dist/pramana.cyr` and kimiya 2.0.2's `src/mathx_data.cyr` resolves each of
    pramana's eight names to kimiya's address. The `[lib.ai]` consumer with `lib/sandhi.cyr`: 215,408 → 162,208 B,
    still past the advisory, which sandhi's stdlib leaves (about 127 KB) fill alone (ledger §10).
  - `scripts/golden/validate.py` reads the exp table from the literal (its model of the exp core). It reads the same
    2,048 words as 2.0.1's parser did, and `validate.py --write-cr` writes the same overlays (`gen.py --digests`).
- **The conversion ledger** (port plan §10). Ten of its requests were resolved upstream after 2.0.1 and archived, and
  `upstream_ledger.py --check` failed on their old paths: ganita 1.3.0 (L1, L4, L8), bayan 1.11.2 (L10's bayan
  request, L11's three, and two filed with no stand-in) and sandhi 1.14.0 (the `Host` header). The ledger names their
  archived paths and resolutions. Every row stays open: the cyrius 6.7.18 stdlib that pramana is pinned to carries
  ganita 1.2.15 and bayan 1.11.1, so the stand-ins convert at the toolchain update, with their parity rows re-run.

### Fixed
- **A signaling NaN argument gives a quiet NaN** (crmath, mathx). kimiya 2.0.2's NaN branches return `x + x`, or
  `x + y` for pow and atan2: the NaN quieted, with its sign and payload kept, as glibc 2.44 gives it, so as 1.3.0's
  `f64::exp` and the rest do. pramana's own log1p and tan (`src/crmath_ext.cyr`) returned the argument itself, so
  `f64::ln_1p` and `f64::tan` passed a signaling NaN through. They now return `x + x` too. log2 is on kimiya's ln
  ladder and atan on its atan2, so both follow.
  - **The extension functions quiet it, every entry point:** `_pmn_cr_log1p`, `_pmn_cr_tan` and `_pmn_cr_log2`, each
    with its `_fast` (the quieted NaN, flagged 1) and `_acc` paths. Their only NaN branches are
    `_pmn_log1p_special` and `_pmn_tan_special`, now `x + x`, and kimiya's `_pmn_km_ln_special`, which log2 calls. No
    other branch in `src/crmath_ext.cyr` returns a NaN argument, and none of it reads a table with `&` any more.
  - `powf(sNaN, ±0)` and `powf(+1, sNaN)` are a quiet NaN, where 2.0.1 gave 1. C99 Annex F and IEEE 754-2019 §9.2.1
    give 1 for a quiet NaN only, and so do glibc and 1.3.0. This closes the roadmap's "`pow` on a signaling NaN" item
    by matching 1.3.0. `powf(qNaN, +0)` and `powf(+1, qNaN)` are still 1.
  - With two NaN operands, which one `x + y` keeps is the hardware's choice, as in glibc. `atan2` of two quiet NaNs now
    returns its second argument's NaN where 2.0.1 returned the first's, on every target. With one quiet and one
    signaling operand, x86 keeps the first operand and aarch64 the first signaling one. Those inputs alone now give
    different bits on the two targets, as glibc's pow and atan2 do. The decision is on the roadmap.
  - Unchanged: `f64::cbrt` is the stdlib's `ganita_f64_cbrt`, which still returns a signaling NaN as it is (roadmap).
    `min`, `max`, `powi` and the library's own `is_nan` returns keep 1.3.0's semantics.
  - Over a seeded probe of about 11.4 million calls a target to the 31 vendored and own entry points, 2.0.1 returned
    2,257 signaling NaNs and 2.0.2 returns 55, all from cbrt. Over every call whose inputs hold no signaling NaN, the
    results are 2.0.1's bit for bit for 30 of the 31 on each of the three targets, and atan2's differ only where both
    arguments are NaN.
  - The golden corpus holds no signaling NaN outside two `is_nan` and `is_finite` rows, and no row expects one back.
    No local workaround existed to retire.

### Added
- `tests/mathx.tcyr`, "2.0.2: a signaling NaN argument gives a quiet NaN": exp, exp_m1, ln, ln_1p, log2, sin, cos,
  tan, atan and powf, each compared bit for bit on a positive and a negative signaling NaN with payloads, and on
  powf's two rules; and a quiet NaN's bits kept by ln_1p and tan, and powf's rules for a quiet NaN. 14 checks.
- `tests/mathx.tcyr`, "2.0.2: pramana's own log1p, tan and log2 entries quiet a signaling NaN": all nine entry points
  the copiers call by name (`_pmn_cr_log1p`, `_pmn_cr_tan` and `_pmn_cr_log2`, each with `_fast` and `_acc`). Each is
  compared bit for bit, so sign, payload and quiet bit together, on five signaling NaNs (the least and greatest
  payloads, both signs) and four quiet ones, and each `_fast` flag must be 1. 9 checks; 56 in the file.
- Mutation-checked: on 2.0.1's code the 21 checks that a signaling NaN reaches fail, and the two quiet-NaN checks
  pass. Reverting only pramana's two branches fails exactly ln_1p, tan and their six entry checks. Both groups pass on
  x86_64 ELF, PE and aarch64.

### Performance
- No change. `tests/crmath.bcyr`, the 2.0.1 tag's tree and this one interleaved, three rounds each, pinned to one core
  of a shared host (load average 6.7–7.0). Medians in ns a call, 2.0.1 → 2.0.2: exp 54 → 54, ln 62 → 62, exp_m1
  58 → 57, powf 148 → 148, sin 104 → 102, cos 99 → 98, atan 135 → 132, ln_1p 108 → 105 (58 → 56 near 0), tan
  217 → 210, log2 121 → 115. That is within the noise: 2.0.1's slowest rounds ran 50–60% over its medians. Every
  result line the benches print (208 sums and digests) is 2.0.1's.

### For the vendors of pramana's source
pramana 2.0.2 is the tag to copy from. What changed for each:
- **sangha** (`scripts/vendor_crmath.py`, which copies `src/crmath_data.cyr`, `src/crmath.cyr` and
  `src/crmath_ext.cyr` from pramana's tag):
  1. its `items(texts[DATA], "var")` over pramana's data file must take the consts too:
     `{**items(texts[DATA], "var"), **items(texts[DATA], "const")}`. Without it the closure stops at the first table:
     "… reads _PMN_KM_CR_…, which pramana 2.0.2 doesn't define";
  2. its check for generated lines over 120 characters must skip a line that holds `#skip-lint`. Each table is one
     line, up to 65,577 characters, and lint exempts it by that marker;
  3. its `scripts/oracle/crmath_tables.py` matches only `^var` items (the tables as `{…}` arrays). It must read each
     table from its literal's `\xHH` bytes, little-endian 64-bit words, and count the consts among the declared
     names;
  4. the rename `_PMN_KM_` → `_SNG_KM_` keeps the line's length, and the literal must stay byte for byte, so its
     copy shares the stored bytes with every other;
  5. `_sng_log1p_td` comes back without `&`, and the copied log1p quiets a signaling NaN.
- **The copiers of `src/crmath_ext.cyr`**, all at pramana's tag 2.0.1 today. Its `_pmn_log1p_td` reads
  `&_PMN_KM_CR_LN_ACC`, which stops compiling against kimiya 2.0.2's consts. Each moves its pramana tag to 2.0.2. Every
  name and signature is unchanged; the copied text differs only in the six reads without `&`, the two NaN branches
  (`x + x`) and comments. A test of a copy that expects a signaling NaN back unchanged must expect it quieted.
  - **jivanu**, `scripts/vendor_mathx.py`: `PRAMANA_TAG = "2.0.2"`. Its `LOG1P` list (the six log1p functions) comes
    back with `_jvn_pmn_log1p_td` reading its table without `&` and `_jvn_pmn_log1p_special` quieting.
  - **jantu**, `scripts/vendor_crmath.py`: `PRAMANA_TAG = "2.0.2"`. Its `PMN_ROOTS` (`_pmn_cr_log1p` with `_fast` and
    `_acc`, and `_pmn_log1p_td`) and their closure come back the same way, `_jnt_pmn_log1p_td` without `&`.
  - **bodh**, `scripts/vendor_crmath.py`: `PRAMANA = ("pramana", "2.0.2")`. Its `P_FNS` (log1p's six functions and
    log2's four) come back with `_bdh_log1p_td` without `&`. Its log2 quiets through kimiya's ln ladder, which bodh
    takes from kimiya 2.0.2. `_bdh_expm1_td` is not pramana's, so its `&` reads stay bodh's to drop.
  - **sangha**: the five steps above.
  - **ganita's correctly rounded tier**, `scripts/vendor_crmath.py`: its pramana source moves to `("pramana",
    "2.0.2", …)`. It takes log1p, tan and log2, and its parser reads `src/crmath_data.cyr`'s consts already.
- **bhava** takes kimiya's set from pramana only through sangha. Once sangha re-vendors, its copies of pramana's eight
  tables share their bytes with every other copy in bhava's binary and add nothing to its static data.

## [2.0.1] - 2026-11-17

The P(-1) bug audit and hardening sweep after the port. Seven parallel reviews read `src/` against
`rust-old/src/`, CLAUDE.md's rules and ADR 007/009, and built repros for what they found. Every fix below has a test
that fails without it (each was mutation-checked by reverting the fix). Values are unchanged everywhere outside the
inputs named: the golden replay (315,210 rows on x86_64 ELF, PE and aarch64) passes as before.

### Breaking

- **`pmn_ai_sandhi_transport` fills 32 bytes of `resp`, not 24** (the `[lib.ai]` bundle; the maintainer's choice to
  ship in a patch, with the leak fixed below). The fourth word is 1: the body is a freelist block of its own, which
  the caller frees with `fl_free`. `StatQuery.query` passes a 32-byte `resp` and frees it, so code that only hands the
  transport to `PmnStatQuery_new` is unaffected, as is a custom transport (one that leaves the fourth word alone keeps
  its body). **Migration:** a caller of the transport itself makes `resp` 32 bytes and frees the body when the fourth
  word is 1.

### Fixed

- **Memory safety: output buffers that overlap their inputs.** CLAUDE.md requires every buffer parameter to be checked
  for aliasing; these weren't, and each is now refused with `PMN_ERR_INVALID_PARAMETER`, writing nothing:
  - `pmn_correlation_matrix`: `out` over the `vars` records. The diagonal's store overwrote a record's pointer, then
    dereferenced it (SIGSEGV).
  - `PmnKernelDensity.evaluate_grid`: `out` over the KDE or its data. Later points read data already overwritten
    (`out[3]` 0.1058 where `evaluate(3)` is 0.1748), and `out` over the struct crashed (SIGBUS).
  - `PmnMultivariateNormal.sample`: `out` over the model (SIGSEGV) or over the generator's state (other draws than an
    unaliased generator's). `PmnMultivariateNormal_clone`: `out` inside the source's block, which overwrote its mean.
  - `PmnMarkovChain.simulate`: a null `rng` (SIGSEGV in `step`), and `out` over the generator's state.
  - `pmn_exponential_smoothing`, `pmn_residuals` and `pmn_residuals_poly`: `out` partly over an input (or the model,
    or its coefficients) gave wrong values silently. Exactly in place stays allowed, as documented.
- **Scratch sizes that could wrap.** Logistic regression's 2·dim² and ARIMA's 2·p² words wrapped past 2⁶³ for rows of
  2³⁰ features or an order of 2³⁰, and claimed a few bytes. They go through checked helpers (`_pmn_sz_mul`,
  `_pmn_sz_add` in `src/pool.cyr`) and are refused as `PMN_ERR_OUT_OF_MEMORY`, where Rust's `vec!` aborts. The Jacobi,
  the least squares and the PCA size the same way.
- **Caps 1.3.0 doesn't have** (hisab 1.4.0 has none): `pmn_pca` refused more than 4,096 variables, as
  `COMPUTATION_ERROR`, and `pmn_polynomial_regression` more than 2²⁶ points. Both now take any size whose words can
  exist. The least squares also compared `degree + 1` with m after computing it, which wrapped at 2⁶³ − 1.
- **lnΓ** (`src/lgamma.cyr`): the 414 doubles from `0x7F5754D9278B51A8` to `0x7F5754D9278B5345` (about 2.56·10³⁰⁵)
  gave NaN, its sign differing by target, where MPFR and 1.3.0 give +∞. Past ph = f64::MAX, the final two-sum's error
  was −∞. Gamma's and χ²'s pdf there were NaN where 1.3.0's are 0.
- **Error codes 1.3.0 returns** (ADR 007 row 18, amended; the maintainer's choice). A count at or past 2⁶³ that
  1.3.0's own checks refuse now gets 1.3.0's variant, in its order: `PMN_ERR_INVALID_SAMPLE` for
  `polynomial_regression`'s degree (1.3.0's `polynomial_huge_degree_does_not_overflow`), `difference`'s and
  `integrate`'s d and `arima_fit`'s p and d; `autocorrelation`'s lag and `arima_forecast`'s steps refuse as 1.3.0's
  checks do; Baum–Welch checks the observations, then refuses an impossible sequence with `COMPUTATION_ERROR`. Each
  was `INVALID_PARAMETER` before any work. That stays only for the runs 1.3.0 would start and never finish.
- **A reservation 1.3.0 refuses is `INVALID_PARAMETER`, not `OUT_OF_MEMORY`**: Metropolis–Hastings' and Gibbs'
  chain block (1.3.0's `try_reserve_exact`, "cannot be allocated") and `arima_forecast`'s scratch (its
  `try_reserve(steps)`, "too large to allocate").
- **JSON** (`src/json.cyr`):
  - A number token with an exponent of 7 or more significant digits read wrong: the stdlib's `_f64_parse_n` drops the
    digits past six. `0.` + 999,700 zeros + `1e1000000`, exactly 1e299, read as 0.0, and its mirror (1e-300) was
    refused; serde_json reads both exactly. The pre-pass rewrites such a token to the same value with a small
    exponent (`_pmn_json_big_exp`, conversion ledger L16;
    `cyrius:docs/development/issues/2026-11-17-f64-parse-drops-exponent-digits-past-six.md`).
  - The L13 size guard assumed a vec can reach `VEC_CAP_MAX` exactly, which only holds when the cap is 16·2ᵏ (the
    default). A consumer's cap of 100 let a 70-element array end the process. The guard now uses the largest such
    power at or below the cap.
- **AI tools** (`src/ai.cyr`): an argument out of f64's range (`{"mu": 1e400}`) was read as ±∞ and then dropped, so
  the t-test ran at mu = 0. serde_json refuses the whole arguments document there ("number out of range"), so the
  port now refuses it with `PMN_ERR_DESERIALIZE` before the tool is looked up (`_pmn_json_all_finite`).
- **Drops clear every pointer into their freed block**, so a field read after a drop finds 0, not freed memory:
  `PmnPcaResult`, `PmnMcmcResult`, `PmnQueryResult`, `PmnStatQuery` and soorat's `PmnDistributionCurve`,
  `PmnMcmcTrace`, `PmnHistogramData` and `PmnCorrelationMatrix`. The accessors already checked `buf`. This is the
  class of the HMM's drop bug fixed at M8 part e.
- **The double-double helpers' edges** (`src/dd.cyr`, `src/mathx.cyr`; no caller reaches them today):
  - `_pmn_dd_expm1` past ln(f64::MAX) gave NaN or −1, because 2^e wrapped at e = 1024. It now gives +∞, and
    MPFR's values just below, where 2^1024 is scaled in two steps.
  - `_pmn_dd_scale` states its exponent range.
  - `_pmn_fract(±∞)` gives x86's default NaN on every target (ADR 007 row 17's choice), not the hardware's.

### Changed

- **The AI client.**
  - **The leak.** `pmn_ai_sandhi_transport` runs the whole exchange in an arena claimed from the scratch pool,
    through sandhi's allocator-taking POST. Before, each answered query left more than 256 KiB on the consumer's bump
    heap (sandhi's 262,145-byte receive buffer and the rest), and each refused call 464 bytes. A refused call now
    leaves 0, and an answered one about 424 bytes, sandhi's `Host` header for a non-default port
    (`sandhi:docs/development/issues/2026-11-17-arena-post-still-allocates-host-header-on-the-default-heap.md`). A
    loopback test now makes real exchanges with a one-shot server (`tests/ai_sandhi.tcyr`).
  - **Inputs.** `PmnStatQuery_new` refuses a base or model that isn't UTF-8 (a Rust `String` can't hold one). The
    transport refuses a URL with a NUL byte, which its C string would have cut short (reqwest refuses such a URL).
  - **HTTP rules, documented** (ADR 007 row 9, amended; the maintainer's choice). Any reply outside 2xx is refused,
    no redirect is followed and a reply is capped at 262,144 bytes. reqwest refuses 4xx and 5xx only, follows 10
    redirects and has no cap.
  - **Duplicate keys** in a map the port reads (a `QueryResult`'s values, a tool's arguments) are refused, where
    serde keeps the last (ADR 007 row 19, new; converted with row 16 when bayan ships its opt-in).
- **CI** (`.github/workflows/ci.yml`). The single 21-step serial job is now four parallel jobs, and each task runs once:
  - **Checks:** fmt, lint, docs, vet, `deps --locked`, the build, the bundle, the examples, the fuzz harness, the
    three ledgers and the vendored-source checks;
  - **Golden corpus:** generated once, then handed to the tests as an artifact;
  - **Test:** `cyrius test` and `cyrius test --bounds`, side by side;
  - **Benchmarks:** these read no corpus, so they start at once.

  **What ran more than once.** The plain suite ran twice: in `cyrius test`, then again in `cyrius audit`'s tests
  stage, beside `cyrius test --bounds`. CI now runs audit's stages as its own steps, so the plain suite runs once.
  `cyrius deps` rewrote `lib/` before `deps --locked` checked it. Now `--locked` alone checks the committed `lib/`.
  The toolchain install, copied into both workflows, is a local action, `.github/actions/setup-cyrius`.

  **Measured.** The last serial run took 11 min 14 s on GitHub (run 44135964005): 211 s of corpus, 63 s and 65 s of
  tests, and 300 s of audit. Replayed step by step from the new YAML, in `ubuntu:26.04` containers at 4 CPUs each,
  with a cold MPFR cache, every job passed:
  - checks: 35 s;
  - corpus: 316 s, 293 s of it validation;
  - tests: 114 s plain and 116 s bounds-checked, side by side;
  - bench: 363 s, alongside.

  Corpus then tests, the critical path, took 7 min 48 s of wall time, container setup included. On GitHub the first
  run took **5 min 17 s** (run 44144747609, cold cache): checks 46 s, corpus 225 s (validation 186 s), tests 85 s plain
  and 64 s bounds-checked, benchmarks 306 s.

  **Cross-target parity in CI.** The test matrix adds the parity replay on aarch64 (qemu-user) and PE (wine, through a
  binfmt entry for the MZ magic), as the local release gate runs it: the same inputs must give the same bits on every
  target (ADR 007 row 11). Locally, aarch64 took 96 s and PE 14 s.

  **A coverage gate.** `cyrius coverage --min 100` in the checks job: every public function of `src/` is referenced by
  a test. It is instant and runs nothing, so the suite still runs once. Execution coverage (`--exec`) agrees: 174 of
  174, after the three `_clone` functions no test reached (`PmnQueryResult`, `PmnLogisticModel`,
  `PmnRegressionFit`) got tests.

  **New gates.**
  - **Warning-free.** `cyrius test` and `cyrius bench` fail on any compiler `warning:`, as CLAUDE.md requires.
  - **Generated constants current.** `src/constants.cyr` and `tests/constants_rows.cyr` must be what `gen.py`
    writes. Before, the replay ran on the regenerated files, so a stale committed copy passed.
  - **The local gate's other checks.** `cyrius vet`, and fmt and lint over `docs/examples/`.
  - **Benches must run.** A bench that fails to build or run fails CI. Audit ignored its bench stage's result, and its
    timings are still not gated.

  **The MPFR cache.** validate.py's MPFR reference pairs (`build/golden/`, each file named by a hash of its reference
  function and MPFR's version) are cached across runs. Any change to `validate.py` or `mpfr_ref.py` starts the cache
  empty. Validation took 5:15 without the cache and 3:18 with it, on 4 cores.

  **Concurrency.** A newer push to a pull request cancels its older run. Runs on main always finish, so every commit on
  main gets a result the release can reuse.
- **Release** (`.github/workflows/release.yml`). The tag's version check now runs first, in seconds. Before, it ran
  after an 11-minute CI gate. The release then reuses the tagged commit's passing CI run on main, found through the
  GitHub API, rather than running CI again: the 2.0.0 release re-ran all of CI on `2a1e358`, which CI had already
  passed. It waits for a run still going, up to 45 minutes, and runs the full CI itself only when no passing run
  exists.
- **Roadmap** (`docs/development/roadmap.md`). Done items are removed; they are in this changelog. 2.0.x finishes the
  port: the release's loose ends, the threat model, the verification CI doesn't do yet, and the §10 stand-ins as their
  libraries ship. 2.1.0 takes the accuracy findings, D4's StRD shortfalls and the AI client's tools. 2.2.0–2.7.0 take
  the 1.x feature sections, restated for Cyrius, and the rest of 2.x is unscheduled.
- **Docs.** ADR 007 rows 9 and 18 amended and row 19 added (above); the conversion ledger's L16, and the sandhi request
  with no stand-in (port plan §10); `state.md` and the roadmap.

### Performance

Measured pinned to one core, old against new; on the shared box, unchanged rows moved by up to ±4%, and the `ln_beta`
rows (no code change) by up to 31%. Elsewhere nothing got slower: an interleaved A/B of the special-function,
descriptive and Bayesian benches (31 rows, the faster of two rounds each, pinned) gives a median new/old of 0.995, and
the rows a single post-review pass showed at 1.4–1.9× (`ln_gamma`, `mode_10000`, `naive_bayes`) came in at 0.99–1.01.

| Row | 2.0.0 | 2.0.1 | |
|---|---|---|---|
| `beta_inc`, a ∈ [0.005, 0.015), b = 1, x ∈ [0.1, 0.5) | 5.457 ms | 12.6 µs | 432× |
| `gamma_inc` at x = a, a ∈ [10, 1000) | 38.5 µs | 21.1 µs | 1.8× |
| `PmnQueryResult_new`, 10,000 keys in descending order | 986 ms | 2.54 ms | 389× |

- **The incomplete beta's complement series** (`_pmn_bi_comp`) ran its whole 99,999-step budget when b = 1 (every
  term is 0) or x was subnormal (the terms underflow), since its stop test compared against a limit that was 0 too.
  The same held for the incomplete gamma's φ series at x = a (198 steps). Both now stop at a zero term. The skipped
  terms were exact zeros, so the 28 bench rows' value digests are identical, and MPFR's values match to the bit
  (`tests/special.tcyr`'s 2.0.1 group). Two bench rows record it (`tests/special.bcyr`).
- **`PmnQueryResult_new`** sorted its values by insertion: a model's reply of a few MB, with its keys in descending
  order, took hours to decode (26 s at 40,000 keys). A bottom-up merge sort replaces it; the order and the
  duplicate refusal are unchanged. A bench row records it (`tests/ai.bcyr`).

## [2.0.0] - 2026-11-17

### Breaking

2.0.0 is pramana 1.3.0 ported from Rust to Cyrius. Its values are 1.3.0's, row by row (the golden corpus, 369,563
rows on three targets), but it is a new library: a Rust project stays on `pramana = "1"` (crates.io keeps 1.3.x)
or moves with [`docs/guides/migration-2.0.md`](docs/guides/migration-2.0.md), which takes each change in turn. In
brief ([ADR 007](docs/decisions/007-port-api-divergences.md)):
- **Names:** `pmn_<fn>`, `Pmn<Type>`, `PMN_<CONSTANT>`.
- **Errors:** `PMN_ERR_*` codes in a value-form `Result`, without detail strings. `OUT_OF_MEMORY` and `DESERIALIZE`
  are new.
- **Memory:** constructors fill caller storage, length-known results go into caller buffers `(out, cap)`, and owned
  results are freed by their `_drop`.
- **Arguments:** slices are a pointer and a count; matrices are flat row-major arrays with their shape; closures are
  a function pointer and a context.
- **RNGs and integers:** RNGs are generic over `PmnRng`, and the combinatorics write a `PmnU128`.
- **Text:** JSON is `to_json` and `_from_json`, with serde_json's text byte for byte. Debug is `debug(sb, alternate)`.
- **Ordering:** HashMaps become lists sorted by key, and the order statistics' sorts are stable.
- **Features:** the cargo features are gone. soorat is in the core bundle, and the AI client is the `[lib.ai]` bundle,
  whose consumer includes sandhi.
- **Large counts:** a count at or past 2⁶³ is refused.
- **Accuracy:** every elementary function is correctly rounded, the special functions meet ADR 009's bounds, and the
  bits are the same on every target. A value 1.3.0 got wrong by glibc's misrounding, or by its own special functions'
  error, is now right, so it differs from 1.3.0 by those ulps (`*.cr.tsv` and `*.ref.tsv` list every such golden row).

### Added

- **Cyrius port plan**: `docs/development/pramana-port-plan.md`, the plan of record for porting 1.3.0 to Cyrius 6.7.18 as 2.0.0, drawn from the tanmatra, kimiya and pravash ports and a review of ganita. Every decision was taken on 2026-11-15, among them D3: correctly rounded erf/erfc, and fixed accuracy bounds for `normal_cdf` (≤ 1 ulp), `ln_gamma` (≤ 2), `gamma_inc` (≤ 4) and `beta_inc` (≤ 8)
- **Accuracy baseline tool**: `scripts/port-baseline/` measures 1.3.0's special functions and the glibc primitives against MPFR 4.2.2 (and exact rationals for the integer-shape incomplete beta). Max error in ulps:
  - glibc primitives: 0.75 or less;
  - `erf` 0.82, `erfc` 2.49;
  - `normal_cdf` tails 1,590;
  - `ln_gamma` 1.2×10⁶ on [0.5, 10], and 4.3×10¹³ beside its roots at 1 and 2;
  - `gamma_inc` 246;
  - `beta_inc` 583.

  The tool is not part of the crate.
- **`oracle` feature** (hidden, read-only, never published): hooks that expose the private special functions, samplers, quantiles, HMM forward pass, KDE kernels and `MultivariateNormal` factorization to the port's golden-value generator. They live in child modules, so each audited source gains only a `mod oracle;` declaration. `tests/oracle.rs` (11 tests) proves each hook is the public code path, bit for bit, and draws the same uniforms; it is mutation-checked six ways. Without the feature, nothing changes: every per-feature test count equals 1.3.0's

- **The semantics probe** (port plan M0 step 4; `scripts/probes/`, results in `docs/development/port-parity.md` §1).
  - **What it compares:** every f64 and u64 operation 1.3.0 uses, bit for bit against a release-built Rust twin on
    rustc 1.100.0 and glibc 2.44: 125 cases in 155 rows.
  - **Exact as they are:** 136 rows, plus 4 identical NaNs. Among them are `powi` in LLVM's order, the xorshift RNG,
    the `total_cmp` keys and every positional exponent literal.
  - **Needs a helper:**
    - `f64_min` / `f64_max` with a NaN second operand;
    - `fract`, because the stdlib's `f64_fract` is floor-based;
    - `u64 → f64` at or above 2⁶³, because `f64_from` is signed;
    - saturating `as usize`.
  - **A rule:** f64 sums start at −0.0, as Rust's do.
  - **Transcendentals:** 5 of 47 rows differ by 1 ulp. MPFR shows glibc misrounds three of them, and the stdlib and
    ganita two.

- **The golden-value generator** (port plan M0 step 5; `scripts/golden/`, adapted from pravash's).
  - **The corpus:** `tests/golden/math.tsv`, 35,597 rows in 31 functions. Every std f64 operation 1.3.0 calls, plus
    the casts and word operations the probe flagged, recorded on rustc 1.100.0 and glibc 2.44.
  - **The independent re-check:** `validate.py` re-checks every row without the oracle. It uses Python for the exact
    rows, glibc through ctypes for the transcendentals, and MPFR to prove every `cbrt` row correctly rounded.
  - **The correctly rounded rows:** `tests/golden/math.cr.tsv`, the 76 rows where glibc misrounds, each by 1 ulp.
    `exp_m1` misrounds on 52 of 1,010 (5.1%).
  - **Guarantees:** the output is deterministic; a run under another glibc or rustc is refused; tampering is caught.

- **`src/constants.cyr`** (port plan M0 step 6), generated from the oracle's 112 constants: the fdlibm, Lanczos,
  Acklam and KS tables, the thresholds and tolerances, and the Rust std float constants.
  - **Proven bit for bit** by recomputing `erf`, `erfc`, `ln_gamma`, `z_quantile` and `kolmogorov_sf` with the
    extracted values (3,000–5,000 cases each), and the sampler thresholds by their draws.
  - **Cross-checked** by a second, Python extractor and by compiling every value back
    (`scripts/golden/probe_tables.py`).
  - **Mutation-checked:** 11 of 15 one-ulp nudges are caught. Two are invisible in every output, and two are
    extraction-only by design.

- **The parity harness** (port plan M0 step 7): `tests/parity.tcyr` replays the golden corpus against the port.
  - **The parts:** it is built on pravash's `parity_core.cyr` and `ulp.cyr`, adapted to ADR 009's correctly rounded
    rows and ADR 007's mapped rows, with two print-length bugs fixed. A generated lookup (`tests/constants_rows.cyr`)
    serves the constants rows.
  - **First run:** 2 modules, 0 failing. 3,963 rows ok (every constant, sqrt, abs, floor, the fdlibm word
    operations), 24,669 transcendental rows measured, and 7,077 pending for M1's helpers. Warning-free, and the same
    under `--bounds`.
  - **Mutation-checked** four ways. It runs in `cyrius test` and `cyrius audit`.

- **Cross-target baselines** (port plan M0 step 8). The parity harness prints a digest per function.
  - **Identical on all three targets:** every dispatched function gives identical bits on x86_64 ELF, x86_64 PE
    (wine) and aarch64 (qemu). The native x87 builtins differ on aarch64, where they equal the polyfills, which
    confirms the polyfill choice.
  - **The bounds:** class-C bounds are set at K = 2 for the interim primitives and 0 for `cbrt`; `powf` stays
    measured, because of ganita's open `pow(−1, huge)` defect.
  - **Gated result:** 0 failing, 24,162 ok, on all three targets.
  - **Mutation-checked** at the bounds' edges.

- **Probes, part 9a** (port plan M0 step 9; `scripts/probes/`, Rust twins in `scripts/probes/rust/`).
  - **P1, integers:** 3,736 cases are bit-identical to the oracle: 10⁶ RNG draws from each of five seeds, and a
    two-word u128 prototype under `factorial`, `permutations` and `combinations` across the u64 range.
  - **P5, linear algebra:** ganita's Cholesky, solve, eigensolver and least squares, and hisab 3.5's eigensolver,
    differ from hisab 1.4.0 by up to 40, 18, 14 and 13,619 ulp, and each call leaks. All four will be transcribed.
  - **P6, sort and select:** Rust's unstable selection leaks the sign of a zero into `median` and `percentile` on
    9,393 of 180,000 zero-heavy inputs. Decided: the port selects from a stable sort, and the rows where Rust's zero
    differs are mapped (ADR 007 row 14).

- **Probes, part 9b** (port plan M0 step 9; `scripts/probes/p{2,3,4}_*.bcyr`, run by `cyrius bench`; results in
  `docs/development/port-parity.md` §6.2). Pinned, three interleaved runs, x86_64.
  - **P2, dispatch:** a direct call, a static generic and `callptr(&f, …)` cost about the same. A `dyn` call costs
    about 3 ns more: 15 against 12 ns per RNG draw, and 64 against 57 ns per pdf with exp. So D7 was amended: the RNG
    is generic over `R: PmnRng`, as Rust's `impl Rng`, with `dyn` only for Gibbs' conditionals (ADR 007 row 6).
  - **P3, callbacks:** a function pointer plus context and closures (with or without captures) are within 1–3 ns of a
    direct call. Every form gives the same bits, and calls allocate nothing. Found:
    - a captured f64 is an untyped word in arithmetic, so `k * x` computes 0 for 3.0 × 0.25 (with a warning);
    - `cyrius lint` refuses a capturing closure unless the file includes `lib/alloc.cyr`;
    - a 4-parameter capturing closure is a compile error on Windows. D7's function pointer plus context needs no
      capture.
  - **P4, the flat heap:** D11's conventions prototyped, among them a work-table pool that grows on the freelist and
    frees what it outgrew. Every soak leaves the bump heap, the freelist and the mapped size unchanged: 10⁶ pdf/cdf
    calls, 10⁵ MVN pdfs, 10⁶ MH samples, 10³ Baum–Welch iterations, 10 medians of 10⁶, and pool overflow.

- **Probes, part 9c** (port plan M0 step 9; `scripts/probes/p7_json.cyr` with `p7_compare.py` and the Rust twin
  `rust/src/bin/p7_json.rs`, and `p8_bundle.sh` with `p8_bundle/`; results in `docs/development/port-parity.md`
  §6.3).
  - **P7, JSON:** serde_json 1.0.154 wrote 1,495 documents for nine types covering every serialized shape.
    - **bayan's value tree alone** reads 1,325 as serde_json does. It differs on integers at or above 2^63 (13 of 35
      saved RNG states are refused), on `-0` and on raw control bytes in strings.
    - **A stand-in pre-pass** brings agreement to 1,460, with every value read bit-exact. The 35 left are documents
      serde_json accepts only because it skips a member unchecked.
    - **Text:** impetus's `fmtf.cyr` writes serde_json's text on all 596 documents both sides read. bayan's Grisu2
      matches on 566, and differs on 9,714 of 280,562 doubles.
    - **Decided:** D5 is amended to write serde_json's text through `fmtf.cyr` (ADR 007 row 7), and ADR 007 row 16
      accepts the 35.
  - **P8, the bundle:** a one-function consumer is the size of an empty one (411,928 bytes on x86_64), and a core
    consumer never compiles sandhi. `ai` adds 839 KB. Listing sandhi in `[deps] stdlib` would make every pramana
    compile 0.8 s slower (build 1.30 s against 0.49 s). So D8 is a `[lib.ai]` profile with sandhi kept out of
    `[deps]`, and the `ai` test includes it itself. On PE and aarch64, dead code is NOPed, not compacted.

- **Probes, part 9d-1: P9's `ln_gamma` prototype** (port plan M0 step 9; `scripts/probes/p9_lgamma*.{cyr,bcyr,sh}`,
  with fdlibm's coefficients generated by `p9_fdlibm_consts.py`; results in `docs/development/port-parity.md` §6.4).
  - **The design:** fdlibm's `e_lgamma_r` layout on correctly rounded ln, with double-double logarithms and products,
    an exact sin(πx) reduction for x < 0, and one rounding.
  - **Accuracy, against MPFR 4.2.2 at 1,024 bits** on 1,675,000 rows:
    - **x > 0:** at most 1.31 ulp, mean 0.26, against ADR 009's fixed ≤ 2. Rust 1.3.0's Lanczos form reaches
      1.2×10⁶ ulp on (0.5, 10) and 4.3×10¹³ beside 1 and 2;
    - **x < 0:** at most 1.40 ulp of max(|lnΓ|, 1), against ≤ 2. Rust reaches 1,583.
  - **Targets:** the same bits on x86_64, PE and aarch64.
  - **Cost:** 72–192 ns a call for x > 0, against 168 ns for Rust's form on correctly rounded primitives.
  - **Found:** Rust 1.3.0's `ln_gamma` returns +∞ for 0 < x < about 3.2e-301, where lnΓ ≈ 690.
  - `scripts/port-baseline/check.c` measures a name ending `_mixed` in ulps of max(|value|, 1).

- **Probes, part 9d-2: P9's `gamma_inc` prototype** (port plan M0 step 9; `scripts/probes/p9_gamma*`, and the ζ(k)
  table generated by `p9_zeta_table.c`; results in `docs/development/port-parity.md` §6.5).
  - **The design:**
    - a double-double prefactor exponent: lnΓ from a ζ series below a = 10, and an exact u − ln(1 + u) above;
    - the series and the continued fraction in double-double;
    - the split at x = a, with a direct small-shape Q instead of 1 − P.
  - **Accuracy:** checked against a 320-bit MPFR series and continued fraction (`check.c`'s `gref`, which agrees with
    `mpfr_gamma_inc` to 6×10⁻⁷⁵ ulp), on 360,400 rows over a ∈ [10⁻³, 10⁵]. T1 is within 1.0 ulp, mean ≤ 0.25,
    against ADR 009's fixed ≤ 4.
  - **Rust 1.3.0 is worse than §3.2 recorded:**
    - on its own 20,000 pairs it reaches 97 ulp on P and 485 on Q;
    - in the deep lower tail it reaches 2.9×10⁹ on P, from u = (x − a)/a ≈ −1;
    - for small shapes it reaches 2.8×10⁴ on Q.
  - **Targets:** the same bits on x86_64, PE and aarch64.
  - **Cost:** 2.5–64 µs a call, 10–17× Rust's form on correctly rounded primitives. The same prototype with Rust's
    plain-double loops misses the bound (up to 79 ulp), so the cost belongs to the loops. M2 part b measures cheaper
    algorithms for the two slow regions.

- **Probes, part 9d-3: P9's `beta_inc` prototype** (port plan M0 step 9; `scripts/probes/p9_beta*`, with
  `p9_beta_exact.py`; results in `docs/development/port-parity.md` §6.6).
  - **The design:**
    - the smaller of x and y taken as exact;
    - a double-double prefactor, with lnΓ a double-double at every argument;
    - the continued fraction in double-double;
    - TOMS 708's power series for a complement below 2⁻⁶.
  - **Accuracy:** checked against a 320-bit continued fraction (`check.c`'s `bref`, which agrees with exact rationals
    to 4×10⁻⁷⁸ ulp), on 214,744 rows over a, b ∈ [10⁻³, 10⁵]. T1 is within 0.51 ulp, mean ≤ 0.25, against ADR 009's
    fixed ≤ 8.
  - **Rust 1.3.0** reaches 550 / 583 ulp on §3.2's integer shapes, and 1.7×10⁵ near the mean with one large shape.
  - **Defects reworked in T1 on the way:**
    - a prefactor zeroed near the subnormal range;
    - a complement by the far side's slow continued fraction (3.6×10¹⁰ ulp);
    - Stirling's correction in plain double on a + b's high part (5.3 ulp).
  - **Targets:** the same bits on x86_64, PE and aarch64.
  - **Cost:** 7.5–71 µs a call, 10–17× Rust's form on correctly rounded primitives.

- **Probes, part 9e: correctly rounded erf and erfc, CORE-MATH's without FMA** (port plan M0 step 9;
  `scripts/probes/p9_erf*`, `p9_coremath_tables.py` and the C helpers in `p9_erf_c/`; results in
  `docs/development/port-parity.md` §6.7).
  - **The port:** CORE-MATH's binary64 `erf.c` and `erfc.c` (MIT; fetched, never committed), function for function,
    with the 17 tables (3,929 words) generated from the sources and their notice kept.
  - **No FMA:** of the 59 fma sites, 2 are Dekker products and 57 run as an exact fma (Dekker's product, then
    Boldo and Melquiond's round-to-odd three-term sum). The one product that can be subnormal, at the end of erf's
    tiny path, is rounded once on the subnormal grid instead.
  - **Stage 1, in C:** the emulation matches hardware fma on 10⁸ triples, and CORE-MATH built with it matches its own
    hardware-FMA build on all 369,190 worst cases (both signs) and 4×10⁷ arguments.
  - **Accuracy:** the Cyrius port gives CORE-MATH's own bits on 2,568,534 rows, and MPFR 4.2.2 at 1,024 bits finds
    every one of the 2,768,518 non-NaN rows correctly rounded, 100,000 through each accurate path alone included.
    Rust 1.3.0 is at 0.82 ulp on erf and 2.49 on erfc (§3.2).
  - **Targets:** the same bits on x86_64, PE and aarch64.
  - **Cost:** 508–675 ns a call on the main ranges and 2.3 µs on erfc's asymptotic range, 18–31× glibc. Most of it
    is the emulated fma (6.5–20× CORE-MATH's cost in C), so a scalar fma is requested from cyrius (ledger L12).
  - **D3 = C holds:** the port verified inside its slot, so the ≤ 1 ulp fallback is not needed.

- **Probes, part 9d-4: P9's `normal_cdf` prototype** (port plan M0 step 9; `scripts/probes/p9_ncdf*`; results in
  `docs/development/port-parity.md` §6.8).
  - **The design:** −z/√2 as a double-double h + l. The first-order correction for l is applied to CORE-MATH's
    double-double erfc(h) before it rounds, and the ½ is folded into that one rounding, exact on the subnormal grid
    too. The double-double comes from CORE-MATH's fast path where its proven bound is under 2⁻⁶⁰ relative, and from
    its accurate paths otherwise. That makes the error provably at most 0.5 + 2⁻⁷ ulp.
  - **Accuracy:** checked against MPFR 4.2.2 at 1,024 bits on 2,506,918 rows, including §3.2's sets, the deep tail's
    subnormal results, the decimal grid z = k/1000 and `cr_erfc`'s branch points. T1 is within 0.5 ulp on all
    1,246,809 of its rows, correctly rounded on all but 4, against ADR 009's fixed ≤ 1. `normal_sf(z)` is
    `normal_cdf(−z)` bit for bit, so it is covered too.
  - **What the steps buy:**
    - Rust 1.3.0 reaches 1,590 ulp on §3.2's rows and 1,688 in the deep tail;
    - the correctly rounded erfc on Rust's rounded argument reaches the same 1,688: the argument's rounding is the
      error;
    - the plan's sketch, which rounds twice, reaches exactly 1.0 ulp and misrounds up to 25% of a set. The plan's
      §3.4 now gives T1's form.
  - **Targets:** the same bits on x86_64, PE and aarch64.
  - **Cost:** 1.3–4.6 µs a call against Rust's form's 0.15–0.24 µs on correctly rounded exp (8–20×). Most of the
    core's share is CORE-MATH's accurate path for z in (−4.07, −2.96). A looser fast bound of 2⁻⁵⁶ keeps the
    error under 0.625 ulp and takes 30% off the core; M2 part b chooses.
  - **`check.c`** counts the zero and subnormal results of probe P9's erf, erfc and `normal_cdf` rows in units of
    2⁻¹⁰⁷⁴ (ADR 009). `scripts/port-baseline/merge.py` merges its reports from interleaved chunks, so a slow MPFR check
    runs on ten cores.

- **Upstream requests and the conversion ledger** (port plan M0 step 10, §10; ADR 008).
  - **Filed in the owning repos' `docs/development/issues/`**, with pramana's probe numbers:
    - **cyrius:** a captured f64 is an untyped word in closure arithmetic; `cyrius lint` refuses a capturing closure
      the build accepts; no scalar fma (L12; the vector `f64v_fmadd` rounds twice on x86_64 and once on aarch64);
    - **ganita:** `cholesky_solve` allocates 8n bytes per call, and the factor sums in another order than hisab 1.4.0
      (L4); the special functions' scope (L8);
    - **hisab:** no polynomial least squares (L5); `eigen_symmetric` has no tolerance, budget or caller scratch (L6);
    - **hoosh:** a client bundle for tool calling, which agnosai and selah each carry their own of (L9).
  - **Joined, as a consumer with its own numbers:**
    - **cyrius:** the f64 surface, adding a trunc-based fract and an unsigned u64 → f64 (L2); stable sort and `vec`'s
      aborts (L3); the derive's shapes, adding a validation hook, matrices and u64 (L7); `Debug` and the shortest
      printer (L10); the freelist's large blocks;
    - **ganita:** the correctly rounded tier, as its sixth consumer, adding log1p, tan and log2, with each counterpart's
      misrounds on the golden corpus (exp 264 of 3,274, tan 82 of 2,010; L1);
    - **bayan:** the u64, `-0` and raw-control-byte issues (L11), the serde_json printer (L10), and the unread-member
      opt-in and nesting cap (ADR 007 row 16).
  - **Repros:** five (four in cyrius, one in ganita), each run from its repo's root on cyrius 6.7.18 and showing its
    gap.
  - **The ledger:** §10's table in pravash's shape (status, stand-in, gap, request, conversion, rows to re-run), read
    by `scripts/upstream_ledger.py --check` (pravash's, extended to check the requests filed with no stand-in), now a
    CI step. Its first run caught `src/constants.cyr`'s typed std constants unmarked; the generator now writes their
    `UPSTREAM(L2)` note, and the rest of its output is unchanged. 12 rows, 1 note, 0 failures.
  - **The M0 gate passes:** build, `test` (warning-free), `test --bounds`, `bench`, `fmt --check`, `lint`, `vet`,
    `deps --locked`, `audit` and the ledger.

- **M1 part a: the error codes** (`src/error.cyr`; port plan D6, ADR 007 row 1). `PMN_ERR_*`: the five Rust
  variants in their order, then the Cyrius-only `OUT_OF_MEMORY` and `DESERIALIZE`, append-only. `pmn_err_name` and
  `pmn_err_message` give the variant's name and thiserror's message up to its field. `tests/error.tcyr` pins them (30
  checks). `[lib]` starts, so `dist/pramana.cyr` is written, and `distlib --check` joins CI.
- **M1 part b1: the correctly rounded primitives** (`src/crmath_data.cyr`, `src/crmath.cyr`; port plan D2, ADR 009;
  ledger L1, L12; results in `docs/development/port-parity.md` §7.2).
  - **Vendored** from kimiya 2.0.1's tag by `scripts/vendor_crmath.py` (after soorat's): exp, expm1, ln, pow, sin, cos
    and atan2, with the double-double ln and exp cores and the exact two-sum, Dekker product and round-to-odd sum.
    That is 58 functions and 59 tables, renamed `_pmn_km_`. `--check` runs in CI.
  - **The golden rows:** exp, ln, exp_m1, powf, sin, cos and atan (atan2(x, 1)) are at 0 ulp on all 18,326 of their
    rows, with their bounds at 0. The 76 MPFR-corrected rows are all accepted, and ganita's `pow(-1, DBL_MAX)` = +∞
    outlier is gone. The same digests on x86_64, PE and aarch64.
  - **Against MPFR:** correctly rounded on all 7.7M seeded rows (`scripts/crverify/`, about 1.1M per function),
    overflow, subnormal and NaN results included. `check.c` gained `atan`, `log2` and the `cr:` rows, which count
    those cases instead of skipping them.
  - **Cost:** 46–136 ns a call, 8.0–14.1× glibc's (`tests/crmath.bcyr` against the Rust twin
    `scripts/probes/rust/src/bin/m1_primitives.rs`; `docs/benchmarks-rust-v-cyrius.md`, new).
- **M1 part b2: a correctly rounded log1p** (`src/crmath_ext.cyr`, `_pmn_cr_log1p`; port plan D2; ledger L1; results
  in `docs/development/port-parity.md` §7.3). No sibling has one, so it is new, on kimiya's ln:
  - **|x| < 2⁻¹⁰:** ln's own core on its c = 1 interval, with r = x exactly;
  - **otherwise:** ln s plus log1p(τ) on the exact split 1 + x = s + t, with τ = t/s;
  - **the accurate path:** both in triple-double, rounded once;
  - **accuracy:** `ln_1p` is at 0 ulp on all 1,013 golden rows, including the 6 where glibc misrounds. It is correctly
    rounded on 1,300,000 MPFR rows on three targets, 200,000 of them through the accurate path alone;
  - **fixed on the way:** the accurate path's Dekker product overflowed past 2⁹⁹⁶ (NaN, with its sign differing
    between x86 and ARM). It now scales s and t by 2⁻⁵¹² first;
  - **cost:** 51–96 ns a call, 9.4–13.9× glibc.
- **M1 part b3: a correctly rounded tan** (`src/crmath_ext.cyr`, `_pmn_cr_tan`; port plan D2; ledger L1; results in
  `docs/development/port-parity.md` §7.4). New, on kimiya's sin and cos:
  - **the fast path:** one reduction, the fast evaluations of sin|x| and cos|x|, each renormalised exactly, and a
    double-double quotient with a bound composed from theirs;
  - **the accurate path:** both in triple-double, a triple-double division, rounded once;
  - **accuracy:** `tan` is at 0 ulp on all 2,010 golden rows, including the 7 where glibc misrounds. It is correctly
    rounded on 1,300,000 MPFR rows on three targets, 200,000 of them through the accurate path alone, including
    ±4 ulps of k·π/2 and Payne–Hanek arguments;
  - **fixed on the way:** the first version divided kimiya's unnormalised fast pair as if normalised. Its bound was
    then wrong, and the golden rows caught 1,803 misrounded rows before MPFR ran;
  - **cost:** 188–190 ns a call, 17.4× glibc, about one sin plus one cos.
- **M1 part b4: a correctly rounded log2** (`src/crmath_ext.cyr`, `_pmn_cr_log2`; port plan D2; ledger L1; results in
  `docs/development/port-parity.md` §7.5). New, on kimiya's ln, with the exponent kept exact (log2 x = E + ln(m)/ln 2):
  - **exact cases:** the powers of two give E exactly, and they are the only ones;
  - **the constant:** 1/ln 2 as three bit patterns, checked against 90-digit decimal arithmetic by
    `scripts/crverify/consts.py`, in CI;
  - **accuracy:** `log2` is at 0 ulp on all 2,510 golden rows. It is correctly rounded on 1,318,874 MPFR rows on three
    targets: every power of two and its neighbours, and 200,000 through the accurate path alone;
  - **cost:** 104–109 ns a call, 20.6× glibc.
- **The primitives are complete** (M1 part b): every transcendental Rust 1.3.0 calls is correctly rounded, and every
  class-C math row of the golden corpus is gated at 0 ulp (28,556 rows ok, nothing measured), identically on x86_64,
  PE and aarch64. The ten functions are correctly rounded on 11.6M MPFR rows, at 8–21× glibc's cost.
- **M1 part c: the Rust f64 surface** (`src/mathx.cyr`; port plan §8.1; ledger L2; results in
  `docs/development/port-parity.md` §7.6). Every std f64 operation Rust 1.3.0 calls, with Rust's semantics:
  - **NaN-ignoring** min, max and clamp;
  - **fract** as x − trunc(x);
  - **conversions:** an unsigned `u64 as f64` and a saturating `as usize`;
  - **predicates and order:** is_nan, is_finite and total_cmp;
  - **powi** by square-and-multiply in LLVM's order;
  - **the transcendentals' names**, over the correctly rounded functions.

  The 7,077 golden rows that waited on them all pass (the powi rows at 0 ulp), so the whole corpus is gated: 35,633
  rows ok and 76 accepted, with nothing failed, measured or pending, on x86_64, PE and aarch64. `tests/mathx.tcyr`
  adds 30 checks; `tests/mathx.bcyr` and its Rust twin record the costs.
- **M1 part d1: serde_json's f64 text** (`src/fmtf.cyr`; port plan D5, ADR 007 row 7; ledger L10; results in
  `docs/development/port-parity.md` §7.7):
  - **the printer:** impetus 2.0.0's serde_json form, vendored from its tag by `scripts/vendor_fmtf.py` (15 items;
    `--check` in CI). It gives the shortest round-trip digits, ties to even, in serde_json's form;
  - **a new golden module, `fmt.tsv`:** serde_json's own text for 25,200 doubles, from the generator, which now
    depends on serde_json 1.0.154 as `rust-old/` does. `validate.py` rebuilds every row from Python's `repr`;
  - **the result:** all 25,200 rows match byte for byte on x86_64, PE and aarch64, and the replay is three modules,
    60,833 rows ok. Switching the printer to Rust's round-up tie rule fails 37 rows, so the 62 exact ties in the
    inputs are exercised;
  - **cost:** 2.8–13.9 µs a value, 135–650× serde_json's (`tests/fmtf.bcyr` and its Rust twin). The exact bignum
    search is slow, and no hot path writes JSON; the printer that L10 asks for upstream would replace it.
- **M1 part d2: the work-table pool** (`src/pool.cyr`; port plan D11 and §8.5, kimiya ADR 0007; results in
  `docs/development/port-parity.md` §7.8). It was moved forward from part f, because the JSON reader's value tree
  needs it:
  - **the pool:** eight slots claimed and released by compare-and-swap. A slot grows on the freelist and frees what it
    outgrew; a claim past the eighth slot is a freelist block of its own, freed on release;
  - **a bump allocator over a claim**, a stdlib Allocator for bayan's `_a` calls, kept in the caller's storage;
  - **the harness:** the parity replay now fails a module that leaves a slot claimed (mutation-checked);
  - **tests:** `tests/pool.tcyr` (21 checks) and `tests/pool_threads.tcyr`, in which four threads race twelve claims
    for eight slots and read back 15.8M tagged words, on x86_64, PE and aarch64. `thread` joins the test-only stdlib
    leaves;
  - **fixed before it shipped:** the threaded test's first run found a growth race. A slot won in the claim's second
    scan doubled even when it already fitted, so slots reached 64 GB and 1,323 claims failed. kimiya's pool has the
    check; P4's prototype had lost it. No slot now exceeds twice the largest claim;
  - **cost:** a claim and its release take 18–19 ns, where Rust allocates and drops a 256-byte `Vec` in 8.5–8.7 ns
    (`tests/pool.bcyr` and its Rust twin).

- **M1 part d3a: the JSON read core for values** (`src/json.cyr`; port plan D5 and §8.3; ledger L7, L11 and L13;
  results in `docs/development/port-parity.md` §7.9):
  - **the pre-pass**, probe P7's stand-in for bayan's three gaps (integers at or above 2⁶³, `-0`, raw control bytes in
    strings);
  - **the tree** in a bump allocator over a pool claim. The claim starts at 24 bytes per byte of text and doubles while
    the allocator refuses, since a tree can reach 88 times its text. `_pmn_json_decode` closes the document on every
    path;
  - **the readers** for f64, u64 and usize, bool, String (UTF-8 checked when read, as serde_json does), Vec<f64>,
    Vec<u64>, Vec<String> and Vec<Vec<f64>> (with its shape, ragged or not);
  - **a size guard** (ledger L13): `vec_push_a` ends the process one element past `VEC_CAP_MAX`, and bayan pushes
    every array element through it, so a document that could hold such an array (2·`VEC_CAP_MAX` bytes, 512 MiB by
    default) is refused unread as `OUT_OF_MEMORY`. pramana's numbers were added to the open cyrius vec issue;
  - **a golden `json` module:** serde_json's reading of 3,886 documents with `float_roundtrip`. They cover every
    number and string form, 120 exact float midpoints with their neighbours, and seeded floats, strings, vectors and
    matrices. `validate.py` re-reads every one with its own model of serde_json, written from serde_json's source. All
    3,886 match on x86_64, PE and aarch64. Seven mutation checks each fail their rows, or show the arena's doubling
    carries every document from a 1× start;
  - **tests:** `tests/json.tcyr` has 77 checks;
  - **the pool:** a claim over 1 MiB now takes no slot, so no slot holds more than 2 MiB. The bump allocator counts
    its refusals, so the reader can tell an exhausted arena from a parse error;
  - **cost:** 7–22× serde_json per document (`tests/json.bcyr` and its Rust twin, on byte-identical documents). For
    example, a Vec of 100 f64s takes 66–67 µs against 3.9–4.0 µs. The pre-pass's rewrite cut each decode by about
    10%. The rest is recorded as a finding.

- **M1 part d3b: serde's struct rules and the two enum forms** (`src/json.cyr`; port plan D5 and §8.3; ADR 007 row
  16; results in `docs/development/port-parity.md` §7.10):
  - **`_pmn_json_struct`:** serde derive's rules. An unknown member is skipped unread; a field named twice or never
    refuses; every key must be UTF-8, as serde_json parses each one; the sequence form takes exactly the field count;
  - **`_pmn_json_unit_variant` and `_pmn_json_newtype_variant`:** the externally tagged forms of 1.3.0's two enums.
    A unit variant is `"Name"` or `{"Name": null}`, and a newtype is `{"Name": value}`;
  - **839 more golden rows** (4,725 in all): serde_json's reading of two derive test structs (`Normal`'s fields, and
    one field of every kind 1.3.0's types hold) and of 1.3.0's `Kernel` and `PramanaError`. They cover every field
    missing, named twice and set to each form of its kind, unknown members of every kind, the sequence form at every
    length, both enum forms, and seeded values;
  - **the mapped rows** (`tests/golden/json.map.tsv`, ADR 007 row 16): 20 documents serde_json reads only by
    skipping a member unchecked, which bayan refuses whole: a duplicate key, nesting past 128 levels, or a lone
    surrogate. `validate.py` finds them with its own model of bayan, beside its serde model, which now also follows
    serde's ignore path. All 4,725 rows pass on x86_64, PE and aarch64, 20 of them accepted under ADR 7;
  - **checks:** seven mutation checks each fail their rows; `tests/json.tcyr` grows to 104 checks;
  - **cost:** a `Normal` document decodes in 1.65–1.68 µs against serde_json's 79–81 ns (21×), and a `Kernel` in
    518–523 ns against 35 ns (15×).

- **M1 part d4: the JSON write core and the error codec** (`src/json.cyr`; port plan D5 and §8.3; ADR 007 rows 7
  and 8; ledger L14; results in `docs/development/port-parity.md` §7.11):
  - **the writers** append serde_json's compact text to the caller's builder: fmtf's f64s (`null` for NaN and ±∞),
    unsigned decimals, strings with serde_json's escape table, vectors, row-major matrices, struct members in field
    order, and both enum forms. Each returns `OUT_OF_MEMORY` when the builder can't grow, never aborting;
  - **a guard** (ledger L14): five stdlib builder writers end the process on a failed grow, and `putc` and
    `add_json_str` have no form that returns −1. pramana reserves the room first, 32 bytes per f64 and the exact
    escaped length per string, so they never grow. pramana's numbers were added to the open cyrius str_builder
    issue;
  - **the error codec:** `pmn_err_to_json(code, sb)` writes 1.3.0's variant with an empty message
    (`{"InvalidParameter":""}`) and refuses `NONE`, `OUT_OF_MEMORY` and `DESERIALIZE`, which no 1.3.0 reader takes.
    `pmn_err_from_json(buf, len)` returns `Ok(code)`, reading the message and dropping it. ADR 007 row 8 is amended
    with the maintainer's choice;
  - **1,484 more golden rows** (6,209 in all): 1,382 `serde_json::to_vec` writes of every shape and 102 code-only
    error reads. `validate.py` re-writes each with its own model of serde_json's writing. All match on x86_64, PE and
    aarch64;
  - **checks:** five mutation checks each fail their rows. `tests/json.tcyr` grows to 137 checks, with round trips of
    6,300 seeded values;
  - **cost:** writing 100 f64s takes 291 µs against serde_json's 1.9 µs, fmtf's exact printer (ledger L10). A `Normal`
    takes 1.2 µs (19×), a string 0.7 µs (22×), an error code 0.22 µs (13×).

- **M1 part e1: the RNG and its codec** (`src/rng.cyr`; port plan D7 as amended, ADR 007 row 6; results in
  `docs/development/port-parity.md` §7.12):
  - **the trait and the generator:** `PmnRng`, Rust's `Rng`, which a consumer implements to bring their own
    generator, and `PmnSimpleRng`, 1.3.0's xorshift64. `PmnSimpleRng_new(out, seed)` maps a seed of 0 to 1;
  - **its JSON codec:** `g.to_json(sb)` and `PmnSimpleRng_from_json(out, buf, len)`. A saved state of 0 reads as 1,
    as 1.3.0's repr does;
  - **a golden `rng` module:** 40 seeds × 256 draws, and 10⁶-draw digests from six seeds, re-drawn independently by
    `validate.py`. There are also 190 serde_json codec rows, 10 of them ADR 007 row 16 mappings. All match on x86_64,
    PE and aarch64, drawn through a bounded generic as pramana's APIs draw;
  - **tests:** `tests/rng.tcyr` has 26 checks, among them a consumer's own generator through the trait, and a
    stream saved and resumed bit for bit;
  - **cost:** 7 ns a draw direct and 10 ns through the generic, against 1.7 ns for Rust's inlined draw
    (`tests/rng.bcyr` and its twin, the same stream).

- **M1 part e2: combinatorics with `PmnU128`** (`src/combinatorics.cyr`; port plan D10, ADR 007 row 4; results in
  `docs/development/port-parity.md` §7.13):
  - **the counting functions:** `pmn_factorial`, `pmn_permutations` and `pmn_combinations` return 1.3.0's
    `Result<u128>` as a code, with the value in a caller's `PmnU128 { lo, hi }`, written only on success. Their checked
    arithmetic is 1.3.0's step for step, every u64 compared unsigned, and C(130, 65) refuses on its intermediate
    overflow as Rust does;
  - **`pmn_stirling_approx`**, through the correctly rounded powf;
  - **the arithmetic** is probe P1's 128 × 64 multiply with overflow detection and its 128 / 64 division, which gains
    a 32-bit-limb fast path for divisors below 2³¹;
  - **a golden `combinatorics` module:** 2,405 rows on P1's grid and seeded pairs, with Stirling class C.
    `validate.py` re-checks them with exact integers and glibc's pow. `combinatorics.cr.tsv` has 0 rows, because
    glibc's pow is correctly rounded on all 315 inputs. All match on x86_64, PE and aarch64;
  - **tests:** `tests/combinatorics.tcyr` has 40 checks, among them 20,000 seeded fast-path divisions checked by
    multiplying back.

- **M1 part e3: the bridges** (`src/bridge.cyr`; results in `docs/development/port-parity.md` §7.14):
  - **the functions:** 1.3.0's eleven conversions for badal, kimiya, ushma and bodh, in Rust's operation order. Sums
    start at −0.0 as Rust's do, counts convert unsigned, and the fits keep their points in a pool claim;
  - **two conventions** (port plan §8.3): a returned tuple fills the caller's `out` array, with a code for the
    caller's own errors, and a slice of pairs is 16-byte records;
  - **a golden `bridge` module:** 5,553 rows of special-value grids, the 1e-15 floors and their neighbours, empty and
    NaN-bearing slices, the fits' skipped records, and seeds. 1,073 are class C. `validate.py` models all eleven
    through glibc and MPFR, and `bridge.cr.tsv` has 0 rows. Every output matches at 0 ulp on x86_64, PE and aarch64;
  - **tests:** `tests/bridge.tcyr` has 44 checks, all 19 of 1.3.0's tests among them, and the −0.0 sums, which class B's tolerance can't see;
  - **cost:** 4–8.5× 1.3.0 (`tests/bridge.bcyr` and its twin, the same outputs).

- **M1 part f: the gate, and M1 complete** (results in `docs/development/port-parity.md` §7.15):
  - **Debug (D12):** `src/debug.cyr`'s builders for the derive's struct and tuple shapes, `g.debug(sb, alternate)` for
    `PmnSimpleRng`, and `pmn_err_debug(code, sb, alternate)` (the variant with an empty message, refusing the codes
    1.3.0 has no variant for, as the JSON writer does). A golden `debug` module records Rust's own `{:?}` and `{:#?}`,
    60 rows, all matching;
  - **surface parity:** `scripts/surface_parity.py --check`, in CI, maps every public item of a ported 1.3.0 module
    to the Cyrius symbols `src/` defines. That is 30 items in error, rng, combinatorics and bridge, all ported;
  - **the soak:** `tests/soak.tcyr` runs 10⁴ rounds of every allocating M1 path. The bump heap, the freelist's arena
    and the mapped size stay unchanged, and nothing is left claimed;
  - **the audit:** `src/` checked against the library rules. The four functions whose result a caller must read are
    now `#must_use`, and the three test sites that ignored one now assert it;
  - **M1's result:** eight golden modules, 75,266 rows ok and 106 accepted, on x86_64, PE and aarch64, warning-free.

- **M2 part a1: erf, erfc, Φ and 1 − Φ, T0** (`src/special.cyr`; port plan D3 = C, ADR 009; results in
  `docs/development/port-parity.md` §8.1):
  - **the functions:** 1.3.0's fdlibm `erf` and `erfc`, and `normal_cdf` and `normal_sf` on erfc, in Rust's
    operation order on the correctly rounded exp, with the generated fdlibm coefficients. They are crate-private in
    1.3.0, so they are `_pmn_` here and outside the surface check;
  - **a golden `special` module:** 28,290 rows through the `oracle` hooks, named `math::<fn>`: every high word fdlibm
    branches on, with its neighbours and 24 seeded low words at and below it, both signs; seeded sweeps of each
    branch; tiny and wide sweeps; and k/32 and k/16 grids. `validate.py` transcribes the four functions and re-derives
    every row through glibc's exp. `special.cr.tsv` holds the 10 rows that move by 1 ulp when exp is correctly
    rounded (erfc near 10⁻⁶⁴ and 10⁻¹³⁸, and Φ and 1 − Φ there). Every row matches at 0 ulp on x86_64, PE and aarch64;
  - **mutation checks:** all eleven non-equivalent mutants fail rows. Each operation-order change fails 838–4,176,
    and each moved branch point 2–48. The first grid missed a moved RA/RB boundary, so seeded low words were added
    at every branch point;
  - **tests:** `tests/special.tcyr` has 25 checks, all six of 1.3.0's erf and Φ tests among them, and what a class-C
    replay can't see: erf(−0) = −0, a NaN's payload kept, and erf's odd symmetry bit for bit;
  - **cost:** 7–7.5× 1.3.0 in the tails, which call the correctly rounded exp twice; 10.6–13× in the small
    rationals, which is the compiler's f64 code (`tests/special.bcyr` and its twin `m2_special.rs`, the same sums).
    The Horner steps are written out, because `#inline` declines a three-argument step: that took 18–38 ns off
    every row. pramana's numbers were added to cyrius's open `#inline` issue.

- **M2 part a2: lnΓ and its relatives, T0** (`src/special.cyr`; port plan D3 = C, ADR 009; results in
  `docs/development/port-parity.md` §8.2):
  - **the functions:** 1.3.0's Lanczos `ln_gamma` (g = 7, n = 9, the reflection below ½), `stirling_error`, Loader's
    `bd0`, `ln_gamma_kernel` and `ln_beta` (R's lbeta scheme), in Rust's operation order on the correctly rounded ln,
    ln_1p and sin. 1.3.0's own edges are kept for T1 to change: lnΓ is +∞ for |x| ≲ 3.2·10⁻³⁰¹, finite at the
    negative integers, and NaN at +∞; ln B reads a NaN shape through Rust's NaN-ignoring min and max;
  - **golden rows:** 16,780 more in `special` (45,070 in all): lnΓ's switch at ½ and its 1e-300 cutoff, the negative
    integers and half-integers, the switches at 10, bd0 and the kernel on fixed ratios over seeded scales from 10⁻³ to
    10¹², and ln B on a pairwise shape grid and seeds. `validate.py` transcribes all five. `special.cr.tsv` gains 92
    rows: glibc's log1p misrounds on them (ln on one), and cancellation carries that to 13 ulp in bd0 and 101 in the
    kernel. Every row matches at 0 ulp on x86_64, PE and aarch64;
  - **mutation checks:** all fifteen mutants fail rows (2–5,853) or crash the replay. The first grid let a reordered
    ln B correction through, so 1,000 both-large pairs were added;
  - **tests:** `tests/special.tcyr` has 41 checks: 1.3.0's four tests for these functions, the poles and cutoff,
    bd0's identities (1.3.0 never tested bd0), and ln B's NaN reading and symmetry bit for bit;
  - **cost:** 5–8× 1.3.0 where ln and sin lead, 11–12× where the correctly rounded log1p does (`bd0`, the
    large-shape kernel, the both-large ln B); all 21 bench rows give the same sums as the twin.

- **M2 part a3: the regularized incomplete gamma, T0** (`src/special.cyr`; port plan D3 = C, ADR 009; results in
  `docs/development/port-parity.md` §8.3):
  - **the functions:** 1.3.0's `gamma_inc` (P and Q as two values: the series below x = a + 1, Lentz's continued
    fraction above, Wilson–Hilferty past a = 10⁹), its `iteration_budget` (min(200 + 20√a, 10⁶), truncated as Rust's
    `as usize`), and the two regularized wrappers, in Rust's operation order on the correctly rounded primitives.
    Probe P9's T0 transcription had no Wilson–Hilferty branch, so the port follows Rust's source;
  - **golden rows:** 6,771 more in `special` (51,841 in all): the switches at x = a + 1 and a = 10⁹, the mode
    x = a ± j√a, fixed ratios over seeded shapes from 10⁻³ to 10¹², the χ² shapes, the prefactor's underflow, and
    shapes down to 10⁻³⁰⁰, where 1.3.0's series overshoots 1 before its clamp. `validate.py` transcribes the loops.
    `special.cr.tsv` gains 36 rows (log1p 26, exp 10), up to 1,417 ulp in the deep tails, where exp turns the
    kernel's absolute rounding into relative error. Every row matches at 0 ulp on x86_64, PE and aarch64;
  - **mutation checks:** eleven mutants fail rows (14–1,114). The clamp mutant passed until the tiny-shape rows were
    added. The three that pass are code no reachable input runs: the budget's base (the loops take at most 8.16√a
    iterations, measured) and the continued fraction's two 1e-300 guards;
  - **tests:** `tests/special.tcyr` has 62 checks: 1.3.0's four incomplete-gamma tests, the budget's values, the
    edges, the wrappers bit for bit, and P(1, x) = 1 − e^-x. Its 1e-13 bound was widened from my first 1e-14, after
    MPFR showed 1.3.0's own algorithm is 1.4·10⁻¹⁴ off at x = 300 on correctly rounded primitives;
  - **cost:** 4.5–5.4× 1.3.0; all 24 bench rows give the same sums as the twin. The harness pads names to 44
    columns, for the wrappers' 41-character names.

- **M2 part a4: the regularized incomplete beta, T0; T0 complete** (`src/special.cyr`; port plan D3 = C, ADR 009;
  results in `docs/development/port-parity.md` §8.4):
  - **the functions:** 1.3.0's `beta_inc(a, b, x, y)` (I and 1 − I, with the caller's exact y), its Lentz `beta_cf`
    (TOMS 708's brcomp prefactor for two shapes ≥ 10, else logs on the precise side; even and odd steps), and
    `regularized_incomplete_beta`, in Rust's operation order on the correctly rounded primitives;
  - **golden rows:** 6,260 more in `special` (58,101 in all): a pairwise shape grid against eleven x, the side
    switch, the mean ± j standard deviations for two large shapes, the t and F callers' exact x and y, a y that is
    not 1 − x, and shapes from 10⁻³⁰⁰. `validate.py` transcribes both functions. `special.cr.tsv` gains 88 rows
    (log1p 82, exp 6, up to 751 ulp). Every row matches at 0 ulp on x86_64, PE and aarch64;
  - **a finding:** for an infinite or f64::MAX shape the prefactor is NaN, not 0, so 1.3.0 runs its whole
    10⁶-iteration budget before returning NaN (6 golden rows). The port does the same; T1 can refuse such arguments
    first;
  - **mutation checks:** eleven of eighteen mutants fail rows (8–2,508). The seven that pass are the budget and the
    five 1e-300 guards: counted on every row whose result depends on the loop, it uses at most 14.4% of its budget
    and no |d| or |c| falls below 10⁻⁷;
  - **tests:** `tests/special.tcyr` has 75 checks: 1.3.0's four incomplete-beta tests, the edges, the infinite
    shape's NaN, I_x(a, b) = 1 − I_y(b, a) bit for bit, and the wrapper;
  - **cost:** 3.8–5.2× 1.3.0. The small-shape bench row's sum differs from the twin's: the Python model re-creates
    its 4,096 arguments and gives Rust's sum through glibc and the port's through correctly rounded primitives (144
    arguments differ, glibc's log1p misrounding at the mean);
  - **T0 is complete:** the fourteen functions of 1.3.0's math.rs its `oracle` hooks expose, on 58,101 golden rows,
    226 of them corrected under ADR 009.

- **M2 part b1: erf and erfc correctly rounded (T1)** (`src/crerf.cyr`, `src/crerf_data.cyr`; port plan D3 = C, ADR
  009; ledger L8, L12; results in `docs/development/port-parity.md` §8.5):
  - **the functions:** erf and erfc are CORE-MATH's binary64 algorithms, ported without FMA by probe P9 and moved
    into `src/` unchanged but for names. 1.3.0's fdlibm transcription is retired. Φ, 1 − Φ and gamma_inc's
    Wilson–Hilferty branch keep Rust's formulas, now on the correctly rounded erfc;
  - **the tables:** generated by a new `scripts/vendor_coremath.py` from CORE-MATH's sources (fetched into
    `build/coremath/`, sha256-pinned, never committed). Its `--check`, in CI, also verifies every hex word typed
    inline in the port against the C literal it cites; its first run found three without a citation;
  - **correct rounding, proven:** `scripts/crverify/run.sh erf` (a new set) runs P9's 2,768,534 arguments, CORE-MATH's
    184,595 worst cases in both signs among them. Every row is correctly rounded against MPFR at 1,024 bits, the
    three targets' outputs are identical, and 0 rows differ from CORE-MATH's own C build;
  - **reference rows:** `validate.py` models every special row three ways and writes `special.ref.tsv`: 3,546 rows a
    T1 function moves (erf 226 and erfc 848 to MPFR's values, up to 2 ulp from 1.3.0; Φ 1,110, 1 − Φ 1,133 and
    gamma_inc 229 through Rust's formulas on them). The parity harness loads it as a third table, compared under the
    function's ADR 009 bound (0 for erf and erfc). Every row passes on x86_64, PE and aarch64;
  - **mutation checks:** a two-rounding fma fails 1,386 rows and an erfc that skips its accurate path 343; a tampered
    and a stale reference row each fail. An erf that skips its accurate path passes the replay (no golden erf row
    needs it) and fails 32,658 of `crverify`'s worst-case rows;
  - **tests:** `tests/special.tcyr` has 79 checks, with erf and erfc at CORE-MATH's hard cases, erfc's subnormal
    exception and its underflow edge;
  - **cost:** 542 ns to 2.4 µs a call, 28–157× Rust's fdlibm: correct rounding with the fma emulated exactly (a
    scalar fma, ledger L12, would remove most of it). The bench rows now also print an FNV-1a digest of their results'
    bits, which a sum of 10⁶ values can't stand in for. All 26 rows' digests are explained by `validate.py`'s models
    (Rust's through glibc, the port's through the reference), and the earlier parts' "sums agree" are corrected in
    the benchmark record.

- **M2 part b2: Φ and 1 − Φ within 1 ulp (T1)** (`src/crerf.cyr`, `src/special.cyr`; port plan D3 = C, ADR 009;
  results in `docs/development/port-parity.md` §8.6):
  - **the functions:** `normal_cdf` is probe P9's T1 form. −z/√2 is carried as a double-double, the low part's
    first-order correction is applied to CORE-MATH's unrounded double-double erfc, and the ½ is folded into one
    rounding, so the result is proven within 0.5 + 2⁻⁷ ulp. `normal_sf(z)` is `normal_cdf(−z)` bit for bit, as in
    1.3.0. The fast-path bound stays P9's verified 2⁻⁶⁰; 2⁻⁵⁶ would be about 30% faster in the core and is
    recorded as the option;
  - **constants:** the double-double 1/√2 is checked by `scripts/crverify/consts.py`, extended to double-doubles and
    `src/crerf.cyr`;
  - **verified:** `scripts/crverify/run.sh ncdf` (a new set) runs P9's nine seeded sets, 1,146,809 arguments. Its
    output equals P9's byte for byte and is identical on three targets. Against MPFR's ½·erfc(−z/√2) at 1,024 bits
    every row is within 0.5 ulp, and all but 4 are correctly rounded;
  - **reference rows:** `mpfr_ref.py` gains the true Φ and 1 − Φ, rounded once from 1,024 bits. `special.ref.tsv`
    grows to 7,158 rows (Φ 2,781 and 1 − Φ 2,793 where 1.3.0's value isn't the correctly rounded one, and 510
    Wilson–Hilferty `gamma_inc` rows). Every Φ and 1 − Φ golden row is correctly rounded, against ADR 009's 1-ulp
    bound, on x86_64, PE and aarch64;
  - **mutation checks:** dropping the correction fails 4,799 rows (to 759 ulp), dropping 1/√2's low word 5,266, and
    1 − Φ by subtraction 2,891. A second rounding for the ½ stays within the bound (30 rows at 1 ulp, shown in the
    histogram), and so does a looser fast bound (5 of `crverify`'s rows misrounded);
  - **tests:** `tests/special.tcyr` has 87 checks: Φ at points in the core, the tail and the subnormal tail, a point
    the fast path can't prove, Φ(±0), the 1 − Φ symmetry over 400 points, and NaNs;
  - **cost:** 1.37–1.40 µs in the core and 2.44–2.53 µs in the tails, 70–106× Rust's Φ and 8–30% over b1's Φ on
    the correctly rounded erfc; the bench's digests show the port's Φ equal to MPFR's on all 12,288 arguments.

- **M2 part b3: lnΓ within 2 ulp (T1)** (`src/lgamma.cyr`, `src/lgamma_data.cyr`, `src/special.cyr`; port plan D3 =
  C, ADR 009, amended; ledger L8; results in `docs/development/port-parity.md` §8.7):
  - **the function:** `ln_gamma` is probe P9's T1 form: fdlibm's `e_lgamma_r` layout with kimiya's double-double ln
    core for every logarithm, double-double products, an exact reflection for x < 0, and one final rounding. 1.3.0's
    Lanczos form is retired. Stirling's remainder, the kernel, ln B, `gamma_inc` and `beta_inc` keep Rust's formulas
    on it;
  - **changed edges, as part a2 recorded T1 would:** −ln x below 2⁻⁷⁰, where 1.3.0 returned +∞ below about
    3.2·10⁻³⁰¹; +∞ at the negative integers, where 1.3.0 gave finite values; +∞ at +∞, where 1.3.0 gave NaN;
  - **a fix to P9's form:** past lnΓ's overflow (about 2.556·10³⁰⁵) its double-double x·(ln x − 1) made ∞ − ∞ and
    returned NaN; two golden rows found it, past the end of P9's sets. T1 now returns +∞ there;
  - **the coefficients:** generated by a new `scripts/vendor_lgamma.py` from the libm crate 0.2.16's `lgamma_r.rs`,
    sha256-pinned, each checked against the bits in its comment. Its `--check`, in CI, also proves every word the
    port types inline: powers of two its comments cite, and thresholds as they occur in libm;
  - **verified:** `scripts/crverify/run.sh lgamma` (a new set) runs 1,000,000 arguments, P9's six sets 2.5 times
    over, with the large set carried to f64::MAX. Against MPFR's lgamma at 1,024 bits: max 1.27 ulp for x > 0 and
    1.26 ulp of max(|lnΓ|, 1) for x < 0, against ADR 009's 2. The three targets' outputs are identical;
  - **gating downstream rows (ADR 009 amended):** fed T1's lnΓ, 1.3.0's formulas land up to 1,024 ulp from the same
    formulas fed the true lnΓ. A row downstream of a T1 function is now gated, at 0 ulp, on Rust's formula fed the
    port's T1 value. `validate.py` models T1's lnΓ in the port's operation order with exact double-double steps, and
    every downstream row matches it at 0 ulp. Each T1 function's own rows stay gated against MPFR at its bound;
  - **reference rows:** `mpfr_ref.py` gains MPFR's lgamma. `special.ref.tsv` grows to 14,299 rows: lnΓ 2,441 and
    5,210 downstream (Stirling 328, the kernel 909, ln B 505, `gamma_inc` 1,515, `beta_inc` 1,571, the wrappers 382).
    The harness gives `ln_gamma` ADR 009's 2 ulp and, for x < 0, the mixed bound by a new `_par_c_mixed` hook. Every
    lnΓ row is within its bound (3,250 at 0 ulp, 100 at 1, 13 at 2, and 14 on the mixed bound), every downstream row
    is at 0, on x86_64, PE and aarch64;
  - **mutation checks:** six mutants each fail rows, from 2 (the overflow guard dropped) to 5,213 (−ln x's low part
    dropped). A plain-double product on [3, 8) keeps every lnΓ row within 2 ulp, and fails 31 downstream rows;
  - **tests:** `tests/special.tcyr` has 92 checks. The three that held 1.3.0's edges now hold T1's. New checks cover
    the roots, ½ and 10 within 2 ulp, −2.5 on the mixed bound, and the overflow from both sides;
  - **cost:** 153–179 ns for x > 0 and 555–562 ns reflected, 5.6–11× Rust's Lanczos form and 12–39% over T0's
    (P9: 72–192 and 570 ns). Downstream, Stirling's remainder and the small-shape kernel cost 26–28% more, ln B with a
    small shape 3–7%, the incomplete functions within the noise. The bench's 26 digests are all explained by the
    models, the lnΓ and downstream rows by the T1 model.

- **M2 part b4: the incomplete gamma within 4 ulp (T1)** (`src/gammainc.cyr`, `src/dd.cyr`, `src/zeta_data.cyr`;
  port plan D3 = C, ADR 009; ledger L8; results in `docs/development/port-parity.md` §8.8):
  - **the function:** `gamma_inc` up to a = 10⁹ is probe P9's T1 form: Rust's series and continued fraction with a
    double-double prefactor (lnΓ below a = 10 from a ζ series), double-double loops, the split at x = a, and Q taken
    directly for small shapes. Rust's Wilson–Hilferty form past 10⁹ stays, on T1's Φ. 1.3.0's double-precision loops
    are retired. The two regularized wrappers keep Rust's projections;
  - **three fixes to P9's form,** found past its sets:
    - the series now stops on a bound of its tail, not on its last term, which left 7 ulp at a = 10⁹;
    - below a = 2⁻⁵¹² the series' Σ/a is scaled by 2⁶⁰⁰, as Dekker's split overflowed into a NaN P at a = 10⁻³⁰⁰;
    - past x = 2⁹⁹⁰ the result is (1, 0), as the kernel overflowed the same way at x = f64::MAX, a golden row;
  - **shared double-double arithmetic:** `src/dd.cyr`, which `src/lgamma.cyr` now uses too, with its bits unchanged;
  - **the ζ(k) table:** generated by a new `scripts/gen_zeta.py` from MPFR, equal to P9's. Its `--check`, in CI, also
    proves the hex words typed inline in `src/dd.cyr` and `src/gammainc.cyr`;
  - **verified:** `scripts/crverify/run.sh gamma` (a new set) checks 148,000 rows against a 320-bit reference: P9's
    five sets, plus shapes from 10⁵ to 10⁹ and down to the least subnormal. The maximum is 1.0 ulp (2 units of 2⁻¹⁰⁷⁴
    for subnormal Q), against ADR 009's 4, and the three targets' outputs are identical. The reference now sums the
    series below x = 1 too, where the continued fraction hung for tiny shapes, and widens its precision below
    a = 2⁻¹⁰. `check.c` now counts a NaN gamma result as a failure, rather than skipping it;
  - **reference rows:** `mpfr_ref.py` gains `gamma_pq`, the true P and Q. `validate.py` computes them in a process
    pool, cached in `build/golden/`, and gains `t1_gamma_inc`, the port step for step, which equals the port on all
    3,799 golden rows with a ≤ 10⁵. `special.ref.tsv` grows to 17,230 rows: `gamma_inc` 3,669 at the truth (and part b2's
    510 Wilson–Hilferty rows), and the wrappers 534 on T1's values;
  - **the harness:** `gamma_inc` is gated at 4 ulp for a ∈ [10⁻³, 10⁵]. Outside that domain a new `_par_c_vs_rust` hook
    applies ADR 009's "no row less accurate than Rust" row by row, with 1.3.0's own error as each output's bound. On
    every golden row the port is within 1 ulp and never worse than 1.3.0, which reaches 872,342 ulp;
  - **mutation checks:** eight of eleven mutants fail rows (2 to 1,481). The exact downstream gate alone catches the
    dropped low words of ζ(k) and γ. Two pass within the bound, and P9's last-term stop is caught by `crverify` and a
    unit test;
  - **tests:** `tests/special.tcyr` has 105 checks. P(1, x) and Q(1, x) are now held within 4 ulp of the correctly
    rounded 1 − e⁻ˣ and e⁻ˣ, and 13 new points are checked against MPFR;
  - **cost:** 7.24–7.50 µs a call for small shapes and 5.82–5.97 µs for large ones, 48–61× Rust and 10–13× T0 (P9:
    10–17×). Every series and continued-fraction step is double-double, which P9 showed the bound needs. The bench's
    26 digests are all explained, the T1 rows by the T1 model.
- **M2 part b5: the incomplete beta within 8 ulp (T1)** (`src/betainc.cyr`; port plan D3 = C, ADR 009; ledger L8;
  results in `docs/development/port-parity.md` §8.9):
  - **the function:** `beta_inc` up to max(a, b) = 10⁹ is probe P9's T1 form: Rust's continued fraction on the side
    x < (a + 1)/(a + b + 2), the smaller of x and y taken as exact, a double-double prefactor and fraction, and TOMS
    708's power series for a complement below 2⁻⁶. It runs on `src/dd.cyr`, gammainc's lnΓ below 20 and the ζ table.
    Past 10⁹ Rust's form stays, as for `gamma_inc` (the maintainer's choice): near the switch the fraction costs 5 ms a
    call at 10⁹ and 130 ms at 10¹⁵. Rust's form is off by 10³–10⁶ ulp there near the mean, a finding for 2.1. An
    infinite shape returns Rust's (NaN, NaN) before the loop, not after its 10⁶-step budget. The wrapper keeps Rust's
    projection;
  - **five fixes to P9's form,** found past its sets:
    - the power series' ln(a·B(a, b)) is lnΓ(1 + a) − [lnΓ(a + b) − lnΓ(b)], with the difference in a form whose
      every term is proportional to a (Stirling's from b = 20, the ζ series term by term below). P9's sum of lnΓ lost
      the a/(a + b) of two tiny shapes entirely (1 − I = 6.7·10⁻³¹⁹ for 2.4·10⁻³³), and left 118 ulp at b = 6.1·10⁸;
    - a subnormal numerator is scaled by 2⁶⁰⁰ in the double-double quotient a/b, which kept 27 bits of it;
    - the prefactor takes TOMS 708's brcomp form for two shapes of 20 or more, and the Stirling difference for ln B
      with one: P9's sum cancelled from a + b down to O(1), leaving 2–3 ulp near 10⁹;
    - the side is chosen on the x the computation uses (1 − y when y is the smaller), not the caller's x: on 1.3.0's
      rows that pass a y that isn't 1 − x, P9's form returned (0, 1) for (1, 0);
  - **verified:** `scripts/crverify/run.sh beta` (a new set) checks 140,098 rows against `bref`. They are P9's five sets,
    reproduced byte for byte before the fixes, and sets out to shapes of 10⁹ (the switch included) and down to the least
    subnormal, with x and y at 2⁻¹⁰⁷⁴, 2⁻¹⁰²², 2⁻⁵³ and the switch. The maximum is 1.0 ulp (one unit of 2⁻¹⁰⁷⁴ on two
    subnormal results), against ADR 009's 8; the three targets' outputs are identical. `bref` holds x and y exactly,
    grows its precision for a tiny complement (P9's fixed 320 bits keep none of a 2⁻¹⁰⁰⁰ one), and now agrees with the
    exact rationals to 2.3×10⁻⁹⁷ ulp. `check.c` now counts a NaN `bref` result as a failure, rather than skipping it;
  - **reference rows:** `mpfr_ref.py` gains `beta_ic`, the true I and 1 − I. `validate.py` pools and caches them (5,714
    inputs, 50 s) and gains `t1_beta_inc`, the port step for step, which equals it on all 6,219 golden inputs in T1's
    range. `special.ref.tsv` grows to 20,621 rows: `beta_inc` 4,834 at the truth and the wrapper 243 on T1's value.
    `special.cr.tsv` falls to 91;
  - **the harness:** `beta_inc` is gated at 8 ulp for a, b ∈ [10⁻³, 10⁵], and outside that domain, up to 10⁹, by
    `_par_c_vs_rust`. Every golden row is within 1 ulp and none is less accurate than 1.3.0, which reaches 59,059 ulp on
    the domain and 151,644 past it, and returns NaN for tiny shapes;
  - **mutation checks:** 17 of 21 mutants fail the replay, a unit test or both. Several of the fixes only show past the
    golden rows, so each is pinned by a unit test from the `crverify` row where its mutant is worst (2×10¹⁴ ulp for
    lnΓ(1 + a) as lnΓ(a) + ln a, 50,109 for the brcomp prefactor dropped). Two survivors cost 1 ulp on 1 and 4
    `crverify` rows, and two are equivalent;
  - **tests:** `tests/special.tcyr` has 126 checks: §3.2's worst rows, P9's defects and every b5 fix against MPFR, the
    switch on a y that isn't 1 − x, and Rust's form past 10⁹ bit for bit;
  - **cost:** 17.78–18.46 µs a call on small shapes and 33.41–36.20 µs on large ones, both at the mean, 72× and 56× Rust
    and 14–15× T0 (P9: 10–17×). Every continued-fraction step is double-double, which P9 showed the bound needs. The
    bench's 26 digests are all explained, the T1 rows by the T1 model.
- **M2 part c: M2's gate** (port plan §7; results in `docs/development/port-parity.md` §8.10). **M2 is complete:**
  - **§3.2's sets, re-measured on the port:** `scripts/port-baseline/run.sh` now measures both sides on identical rows.
    A new `scripts/port-baseline/port.cyr` reads the Rust baseline's outputs and writes them back with the port's
    results, and the Rust side reproduces the plan's §3.2 table exactly. Against MPFR, or the exact rationals for the
    integer-shape incomplete beta:

    | Function | Rust 1.3.0, max | The port, max | ADR 009's bound |
    |---|---|---|---|
    | the primitives, `erf`, `erfc` | 2.49 ulp (`erfc`) | 0.5 ulp, 0% not CR | correctly rounded |
    | `normal_cdf`, z ∈ [−38, 8] | 1,590 ulp | 0.5 ulp, 0% not CR | 1 ulp |
    | `ln_gamma` on [0.5, 10]; beside 1 and 2 | 1.2×10⁶; 4.3×10¹³ ulp | 1.25; 0.98 ulp | 2 ulp |
    | `ln_gamma` for x < 0, in ulps of max(\|lnΓ\|, 1) | 1,583 | 0.93 | 2 |
    | `gamma_inc` P and Q, all 20,000 pairs | 97 and 485 ulp | 0.60 and 0.64 ulp | 4 ulp |
    | `beta_inc` I and 1 − I, integer shapes | 550 and 583 ulp | 0.50 and 0.50 ulp | 8 ulp |

  - **the rows T1 moves:** all of `special`'s 58,101 are gated, with nothing pending: 37,389 at 1.3.0's own bits, 91
    corrected for a primitive, 17,592 at a T1 function's true value and 3,029 downstream of one. Only the distributions
    and hypothesis tests call math.rs besides, and their rows will be recorded against T1 from the start;
  - **the audit of M2's sources:** no aborts, no allocation, every transcendental correctly rounded, every inline hex
    word proven by a `--check`, every name prefixed. `#must_use` now marks 58 pure helpers of the T1 files that lacked
    it; the `crverify` generators compile to byte-identical binaries before and after;
  - **the soak:** `tests/soak.tcyr` gains 10⁴ rounds of all fourteen of math.rs's functions across their branches.
    The bump heap, the freelist, the mapped size and the pool are unchanged on all three targets (13 checks).
- **M3 part a1: the distributions begin — the trait, Box–Muller and Normal** (`src/dist.cyr`, `src/dist_cont.cyr`;
  port plan §7, whose M3 parts are set; D5, D7 as amended, D11, D12; results in `docs/development/port-parity.md` §9.1):
  - **`PmnDistribution`,** 1.3.0's `Distribution`: `pdf`, `cdf`, `mean`, `variance`, and `sample<R: PmnRng>`, generic
    over the caller's generator; Rust's three parameter checks; `standard_normal`, Box–Muller's cosine branch;
  - **`PmnNormal`:** `PmnNormal_new(out, mean, std_dev)` fills caller storage or refuses as 1.3.0 does, writing
    nothing; the pdf and the draw in Rust's operation order on the correctly rounded exp, ln and cos, and the cdf on the
    T1 Φ; serde_json's text byte for byte, and reading through serde's struct rules and the constructor, whose refusal
    is a deserialization error; the derived Debug in both forms;
  - **Debug's f64 form** (`_pmn_dbg_f64`): Rust's `{:?}`, the shortest digits with the upper choice on an exact tie,
    pravash's form on impetus's digit core, pinned against Rust on 25,200 doubles;
  - **golden rows:** a new `dist` module of 12,882 rows (the constructor's grid, the pdf and cdf over z ∈ [−40, 40],
    10⁴-draw streams from three seeds), 231 codec rows and 25,248 Debug rows; `validate.py` models every one, and writes
    `dist.cr.tsv` (14 rows where glibc misrounds) and `dist.ref.tsv` (2,699 cdf rows on the T1 Φ). Every row passes on
    the first replay, at 0 ulp, warning-free, on x86_64 ELF, PE and aarch64;
  - **tests and checks:** `tests/dist.tcyr`, 61 checks (1.3.0's Normal tests, the refusals, the identities bit for bit,
    a consumer's own generator, the codec's and Debug's text); 15 of 16 mutants caught, the other equivalent; surface
    parity takes `distribution` as a module in progress (17 items mapped, 144 pending);
  - **cost:** 86–90 ns a pdf (3.4× Rust), 1.37–2.58 µs a cdf (51–84×: the T1 Φ), 227–235 ns a draw (8×), 8.7–9.7 µs a
    JSON round trip (48×) and 6.3–6.4 µs a Debug (23.5×: the exact printer, ledger L10), with every bench digest
    explained by the models.
- **M3 part a2: Uniform, Exponential and Bernoulli** (`src/dist_cont.cyr`, and `src/dist_disc.cyr`, new; port plan
  §7; D5, D7 as amended, D11, D12; results in `docs/development/port-parity.md` §9.2):
  - **`PmnUniform`, `PmnExponential`, `PmnBernoulli`:** each constructor fills caller storage or refuses as 1.3.0
    does (Uniform's three checks: finite bounds, min < max, a finite width), writing nothing; the five trait methods in
    Rust's operation order, Exponential's on the correctly rounded exp, expm1 and ln; serde_json's text byte for byte,
    read through each constructor; the derived Debug in both forms;
  - **golden rows:** 44,739 more `dist` rows (57,621: each constructor's grid, the pdf and cdf across and beyond each
    support and at its edges, 90 streams), 640 codec rows and 92 Debug rows. `validate.py` models every one, and
    `dist.cr.tsv` gains 255 rows where glibc's exp, expm1 or ln misrounds (up to 2 ulp). Every row passes on the first
    replay, at 0 ulp, warning-free, on x86_64 ELF, PE and aarch64;
  - **tests and checks:** `tests/dist.tcyr`, 162 checks (101 new: 1.3.0's tests of the three, each refusal, the
    edges, the draws bit for bit, each codec's and Debug's text); all 24 mutants fail, one through two Uniform pairs
    added for it (a mean that overflows, subnormal bounds); surface parity maps 33 more items (111 pending);
  - **cost:** 27–83 ns a pdf or cdf and 35–115 ns a draw, 5.9–10.8× Rust. Most of a
    simple row is the constructor's checks, uninlined calls (24 ns of Uniform's 38), a finding to measure across M3's
    constructors; every bench digest is explained by the models.
- **M3 part a3: Cauchy and Weibull** (`src/dist_cont.cyr`; port plan §7; D5, D7 as amended, D11, D12; results in
  `docs/development/port-parity.md` §9.3):
  - **`PmnCauchy`, `PmnWeibull`:** each constructor refuses as 1.3.0 does, writing nothing; the five trait methods in
    Rust's operation order, on the correctly rounded atan, tan, pow, exp, expm1 and ln, and Weibull's mean and
    variance on the T1 lnΓ; serde_json's text byte for byte, read through each constructor; the derived Debug;
  - **golden rows:** 33,360 more `dist` rows (90,981: each constructor's grid, the pdf and cdf across each support,
    its edges and far tails, Weibull's moments at 221 shapes, 78 streams), 461 codec rows and 64 Debug rows.
    `validate.py` models every one; `dist.cr.tsv` gains 603 rows where glibc misrounds, and `dist.ref.tsv` 1,100
    Weibull moments on the T1 lnΓ. Every row passes on the first replay, at 0 ulp, warning-free, on x86_64 ELF, PE
    and aarch64;
  - **accuracy:** against MPFR at 1,024 bits, Weibull's mean is within 433 ulp where Γ is finite (1.3.0: 1,268) and
    correctly rounded on 535 of 857 rows (1.3.0: 134); Weibull(2, 1)'s is the correctly rounded √π/2 (1.3.0: 2 ulp
    off). The variance cancels for large k in both, and Γ's overflow makes some finite means +∞: findings for 2.1;
  - **tests and checks:** `tests/dist.tcyr`, 256 checks (94 new); all 24 mutants fail; one, a wrong-signed zero at
    x = −0.0, first passed the replay, whose class-C comparison put +0 and −0 0 ulp apart: the harness now compares a
    zero's sign in classes C and S (no row in the corpus changes); surface parity maps 22 more items
    (89 pending);
  - **cost:** 44–45 ns Cauchy's pdf (5.8× Rust), 163–237 ns Cauchy's cdf and draws (10–11×: the
    correctly rounded atan and tan), 235–375 ns Weibull's pdf, cdf and draws (7–10×: two correctly rounded pows and an
    exp at most), 186–188 ns Weibull's mean (4.8×: the T1 lnΓ); every bench digest is explained by the models.
- **M3 part b1: Gamma, ChiSquared and Marsaglia–Tsang** (`src/dist_gamma.cyr`, new, and `src/dist.cyr`; port plan
  §7; D5, D7 as amended, D11, D12; results in `docs/development/port-parity.md` §9.4):
  - **`_pmn_sample_gamma_standard`:** 1.3.0's Marsaglia–Tsang sampler with the Ahrens–Dieter boost below α = 1, in
    Rust's operation order, beside Box–Muller for the samplers to come;
  - **`PmnGamma`, `PmnChiSquared`:** each constructor refuses as 1.3.0 does, writing nothing; the pdf on the T1 lnΓ
    and the cdf on the T1 incomplete gamma, in Rust's operation order; serde_json's text byte for byte, read through
    each constructor; the derived Debug;
  - **golden rows:** 19,461 more `dist` rows (110,442: each constructor's grid, the pdf and cdf across each support and
    around its mode, shapes from 5e-324 to f64::MAX, 96 streams, and the oracle's `sample_gamma_standard` hook), 436
    codec rows and 64 Debug rows. `validate.py` models every one; `dist.ref.tsv` gains 7,847 rows that the T1
    functions move, and `dist.cr.tsv` 25. Every row passes on the first replay, at 0 ulp, warning-free, on x86_64 ELF,
    PE and aarch64;
  - **accuracy:** against MPFR, the cdf is within 1 ulp on every row with α ≤ 10⁵ (1.3.0: up to 2.8×10¹³ ulp
    in the deep left tail, and 0 where P is 1 at α = 5e-324); the pdf keeps Rust's form, exp of a sum whose terms
    reach |α·ln x|, up to 1.36×10⁶ ulp in both at α = 10⁵ (a finding for 2.1: T1's incomplete gamma already holds
    that prefactor in double-double);
  - **tests and checks:** `tests/dist.tcyr`, 334 checks (78 new); all 24 non-equivalent mutants fail (two squeeze
    mutants are equivalent: the squeeze is a fast path the full test agrees with); surface parity maps 22 more items
    (67 pending);
  - **cost:** 291–296 ns a Gamma pdf (6.2× Rust), 13.0–13.2 µs a Gamma or χ² cdf (98–101×: the T1
    incomplete gamma, 12.9 µs of it), 275–297 ns a draw (7.8–7.9×: Marsaglia–Tsang on the correctly rounded ln, cos and
    pow); every bench digest is explained by the models.
- **M3 part b2: Beta, StudentT, FDistribution and their tails** (`src/dist_gamma.cyr`; port plan §7; D5, D7 as
  amended, D11, D12; results in `docs/development/port-parity.md` §9.5):
  - **`PmnBeta`, `PmnStudentT`, `PmnFDistribution`:** each constructor refuses as 1.3.0 does, writing nothing; the
    pdfs on ln B or lnΓ and the cdfs on the T1 incomplete beta, in Rust's operation order; the draws from
    Marsaglia–Tsang and Box–Muller in Rust's order; serde_json's text byte for byte, read through each constructor;
    the derived Debug;
  - **the tails:** `_pmn_student_t_two_tailed`, `_pmn_student_t_cdf` and `_pmn_f_cdf_sf`, Rust's cancellation-free
    Student-t and F tails, which M4's hypothesis tests share, gated on the oracle's hooks;
  - **golden rows:** 36,081 more `dist` rows (146,523: each constructor's grid, the pdf and cdf across each support,
    the t pdf's switch at df = 20, 147 streams, 4,072 tail rows), 665 codec rows and 96 Debug rows. `validate.py`
    models every one; `dist.ref.tsv` gains 16,556 rows that the T1 functions move, and `dist.cr.tsv` 157. Every row
    passes the replay, at 0 ulp, warning-free, on x86_64 ELF, PE and aarch64;
  - **the model's exp core** (`scripts/golden/validate.py`): kimiya's double-double exp core is now transcribed in
    place of MPFR's double-double, which differed from the port at an exact tie (12 F(2, 2) and Beta rows, 1 ulp).
    `special.ref.tsv` and `special.cr.tsv` are unchanged;
  - **accuracy:** against MPFR, Beta's cdf is within 1 ulp on all 4,178 golden rows with shapes ≤ 10⁵ (4,175 exact),
    never less accurate than 1.3.0, which gives NaN or 0 at the 5e-324 edges;
  - **tests and checks:** `tests/dist.tcyr`, 440 checks (106 new); all 24 non-equivalent mutants fail (the t tail's
    clamp is a guard no input reaches); surface parity maps 33 more items (34 pending);
  - **cost:** 430–893 ns a pdf (6.2–8.2× Rust), 3.6 µs a Beta cdf and 17.7–21.9 µs a t or F cdf
    (23–114×: the T1 incomplete beta), 490–562 ns a draw (6.9–7.7×); every bench digest is explained by the models.
- **M3 part c1: Poisson, Knuth's sampler and PTRS** (`src/dist_disc.cyr`; port plan §7; D5, D7 as amended, D11, D12;
  results in `docs/development/port-parity.md` §9.6):
  - **`PmnPoisson`:** the constructor refuses as 1.3.0 does, writing nothing; the pmf by Loader's kernel on the T1 lnΓ
    and the cdf Q(⌊x⌋ + 1, λ) on the T1 incomplete gamma, both O(1) or O(√λ) in k; Knuth's sampler up to λ = 30 and
    Hörmann's PTRS above it, `_pmn_sample_poisson_ptrs`, in Rust's operation order; serde_json's text byte for byte,
    read through the constructor; the derived Debug;
  - **golden rows:** 8,463 more `dist` rows (154,986: the constructor's grid, the pmf and cdf at the integers, off them
    and around the mean, 48 streams either side of the switch, and 27 of the oracle's `sample_poisson_ptrs` hook), 207
    codec rows and 32 Debug rows. `validate.py` models every one; `dist.ref.tsv` gains 1,493 rows that the T1
    functions move, and `dist.cr.tsv` 81. Every row passes on the first replay, at 0 ulp, warning-free, on x86_64
    ELF, PE and aarch64, and every stream equals 1.3.0's;
  - **accuracy:** against MPFR, the cdf is within 1 ulp on all 2,937 golden rows with λ and k ≤ 10⁵ (1.3.0: up to
    1,525 ulp); the pmf keeps Loader's kernel, which loses about 16 bits at k ≫ λ (1.96×10⁶ ulp at λ = 10⁻³, k = 57,
    in both): a finding for 2.1;
  - **tests and checks:** `tests/dist.tcyr`, 490 checks (50 new); all 15 non-equivalent mutants fail (three are
    equivalent: Knuth's `<` and PTRS's shortcuts, which the full test agrees with); surface parity maps 11 more items
    (23 pending);
  - **cost:** 364–370 ns a pmf (8.5× Rust), 2.55–2.62 µs a cdf (29×: the T1 incomplete gamma),
    225–230 ns a Knuth draw (4.2×) and 298–306 ns a PTRS draw (8.5×); every bench digest is explained by the models.
- **M3 part c2: Binomial** (`src/dist_disc.cyr`; port plan §7; D5, D7 as amended, D11, D12; results in
  `docs/development/port-parity.md` §9.7):
  - **`PmnBinomial`:** n a u64 held as its word, every comparison, halving and conversion of it unsigned, so
    u64::MAX trials work end to end; the constructor refuses as 1.3.0 does, writing nothing; Loader's saddle-point pmf,
    the cdf I_(1−p)(n − k, k + 1) on the T1 incomplete beta with both arguments exact, and exact draws, simulated up
    to 64 trials and Beta-split in O(log n) above, all in Rust's operation order; serde_json's text byte for byte, n
    an integer, read through the constructor; the derived Debug;
  - **golden rows:** 8,070 more `dist` rows (163,056: the constructor on eleven n by 23 p, the pmf and cdf for n from 1
    to u64::MAX, 51 streams), 226 codec rows and 32 Debug rows. `validate.py` models every one; `dist.ref.tsv` gains
    1,742 rows that the T1 functions move, and `dist.cr.tsv` 135. Every row passes on the first replay, at 0 ulp,
    warning-free, on x86_64 ELF, PE and aarch64, and every stream equals 1.3.0's;
  - **accuracy:** against MPFR, the cdf is within 1 ulp on all 2,363 golden rows with n ≤ 10⁵ (1.3.0: NaN on 13
    where it is 1); the pmf keeps Rust's saddle point, up to 4,877 ulp in the tails, and 1.3.0's NaN at p = 5e-324
    (bd0's u overflows): a finding for 2.1;
  - **tests and checks:** `tests/dist.tcyr`, 550 checks (60 new); all 21 mutants fail (two only at exact ties, which
    unit tests force with consumer generators); surface parity maps 11 more items (12 pending, MultivariateNormal's);
  - **cost:** 681–708 ns a pmf (8.3× Rust), 7.15–7.28 µs a cdf (39×: the T1 incomplete beta), 605–622 ns
    a simulated draw of 50 trials (2.6×) and 7.9–8.1 µs a Beta-split draw of 10⁶ (5.9×); every bench digest is explained
    by the models.
- **M3 part d1: the Cholesky factor and solve** (`src/linalg.cyr`; port plan §7, §8.2, ledger L4; D11; ADR 008;
  results in `docs/development/port-parity.md` §9.8):
  - **`_pmn_cholesky` and `_pmn_cholesky_solve`:** hisab 1.4.0's `cholesky` and `cholesky_solve`, which 1.3.0 calls
    for MultivariateNormal, ARIMA and the logistic regression, transcribed term for term in hisab's order on flat
    row-major caller buffers, allocating nothing (hisab returns a fresh `Vec<Vec<f64>>`, and ganita's solve leaves 8n
    bytes a call). The solve may run in place. hisab's InvalidInput is `PMN_ERR_INVALID_PARAMETER` (a pivot ≤ 0, an
    empty matrix), and so are null buffers and overlaps;
  - **golden rows:** a new module, `linalg`, 682 rows (the factor's pivot classes, singular, indefinite and
    non-symmetric matrices, seeded SPD matrices to n = 64, Hilbert's to n = 14, Lehmer's and scaled tridiagonals; the
    solves against unit, seeded, zero and NaN-bearing right sides), modelled by `validate.py` in hisab's order. Every
    row passes at 0 ulp, warning-free, on x86_64 ELF, PE and aarch64;
  - **tests and checks:** `tests/linalg.tcyr`, 43 checks (hisab's five tests among them); `tests/soak.tcyr` adds 10⁴
    factorizations and solves that take nothing (18 checks); all 13 mutants fail (five, a reordered sum or a
    reciprocal, only through the golden rows; three, the buffer rules, only through unit tests);
  - **cost:** 145 ns, 3.7 µs and 181–182 µs a factor at n = 4, 16 and 64 (1.6–5.3× Rust), and 108 ns, 980 ns and
    13.8–13.9 µs a solve (1.9–4.3×); the bench's sums and digests are 1.4.0's, bit for bit.
- **M3 part d2: MultivariateNormal** (`src/dist_mvn.cyr`; port plan §7, §8.3; D5, D7 as amended, D11, D12; ADR 007
  rows 1 and 3; results in `docs/development/port-parity.md` §9.9):
  - **`PmnMultivariateNormal`:** the one owned distribution. The struct lives in caller storage, and the mean,
    covariance and factor in one freelist block that `PmnMultivariateNormal_drop` frees; Clone is
    `PmnMultivariateNormal_clone`. The covariance is a flat array with its rows and columns, so the constructor keeps
    1.3.0's checks and their order (InvalidParameter, DimensionMismatch). The factor is part d1's hisab transcription,
    log det Σ is summed from −0.0, and `pdf` and `log_pdf` return a value-form Result with their scratch from the pool.
    A draw fills a caller buffer, in place. serde_json's text carries the cached fields, and reading recomputes them
    through the constructor. Debug nests lists, through two new writers in `src/debug.cyr`;
  - **golden rows:** 3,575 more `dist` rows (166,631: the constructor on 139 cases, among them the wrong shapes, every
    non-finite entry, the symmetry tolerance's edges and a NaN pivot; the densities at 1,720 points; 24 streams), 127
    codec rows and 24 Debug rows. `validate.py` models every one; `dist.cr.tsv` gains 12 draws and `json.map.tsv` 10
    documents. Every row passes at 0 ulp, warning-free, on x86_64 ELF, PE and aarch64;
  - **accuracy:** the densities are 1.3.0's bit for bit. Against exact values, log_pdf is within 25 ulp where κ ≤ 100
    (853 rows, 473 exact); the error grows with the condition number, to 2×10⁻⁸ relative at κ = 1.8×10⁸, the factor's
    own;
  - **tests and checks:** `tests/dist_mvn.tcyr`, 67 checks (1.3.0's nine MVN tests and its two shared ones);
    `tests/soak.tcyr`'s 10⁴ rounds of every call free every block (23 checks); all 26 non-equivalent mutants fail
    (three equivalent ones survive); surface parity maps the last 12 items of `distribution`;
  - **cost:** built once, 314–319 ns a 3-D pdf (4.9× Rust), 250–253 ns a log_pdf (4.4×) and 559–570 ns a draw
    (6.2×); 761–788 ns a construction and drop (4.7×); 1.27–1.31 µs a d = 16 log_pdf (3.8×); 40–43 µs a JSON round
    trip (27×, the codec's cost); every bench digest is explained by the models.
- **M3 part e: M3's gate** (port plan §7; results in `docs/development/port-parity.md` §9.10). **M3 is complete:**
  1.3.0's fourteen distributions are ported. Every one of their 166,631 `dist` rows, 2,993 codec rows, 452 Debug rows
  and 682 `linalg` rows passes at 0 ulp on x86_64 ELF, PE and aarch64.
  - **the grid's minimum:** 10⁴-draw streams at three seeds for the four sampling algorithms that lacked them
    (Gamma's boost below α = 1, PTRS, Beta splitting, MultivariateNormal's vectors). Twelve rows change, and
    `dist.cr.tsv` gains one (1,283);
  - **the audit** of M3's sources against CLAUDE.md's library rules: no aborts, allocation only in
    MultivariateNormal's freed block and pool scratch, every transcendental correctly rounded. `#pure` is now on the
    seven value-only helpers; the library is byte-identical before and after;
  - **the soak** gains 10⁴ rounds of every call of the thirteen caller-storage distributions, which take nothing
    (`tests/soak.tcyr`, 28 checks); `distribution` joins surface parity's ported modules (191 items, none pending);
  - **the ledger:** all 21 upstream requests are still open, so nothing converts. The parts' accuracy findings, bound by
    parity, are now the roadmap's.

- **M4 part a1: the descriptive statistics** (port plan §7; `src/sort.cyr`, `src/descriptive.cyr`). 1.3.0's
  `mean`, `median`, `mode`, `variance`, `std_dev`, `skewness`, `kurtosis`, `percentile`, `quartiles`, `iqr`, `min`,
  `max`, `range` and `sum`, in Rust's operation order (sums from −0.0, `reduce(f64::min)`'s tie rule, the mode's
  bit-pattern runs and first-occurrence ties). The order statistics take the k-th element of a stable order in O(n)
  (ADR 007 row 14; ledger L3): a quickselect for the value, then one pass for which equal element the stable order puts
  there. A new golden module, `descriptive`, 23,180 rows from Python's models (ADR 010): empty, single, special,
  constant, overflowing, NaN- and ∞-bearing slices, probe P6's zero-heavy slices, seeded and tie-heavy ones to 64
  elements, and sorted, reversed, organ-pipe and constant slices of 1,000 and 1,001. Every row passes on the first
  replay, at 0 ulp, on x86_64 ELF, PE and aarch64; five mutants (the sum's start, the min's tie, the percentile's
  weights, the mode's ties, the stable zero) fail 13 to 2,314 rows each. `tests/descriptive.tcyr` (42 checks) carries
  1.3.0's tests over and pins the refusals, the stable zeros and the selection against a full sort.
  - **`_pmn_copy_words`** (ledger L15): the stdlib's `memcpy` moves one byte per iteration, 134 µs for the median's
    80 KB copy against 17 µs a word at a time. Every f64 array the library copies goes through it, MultivariateNormal's
    included; pramana joins the open cyrius issue with these numbers.
- **M4 part a2: kernel density estimation and the correlation matrix** (port plan §7; `src/kde.cyr`). 1.3.0's
  `Kernel` (four kernels, append-only), `KernelDensity` (owned, freelist-allocated with `_drop`; `new`, `silverman`,
  `evaluate`, `evaluate_grid` into a caller buffer, Clone), their serde_json codecs through the validating constructor
  and their derived Debug, and `correlation_matrix` into a caller buffer, all in Rust's operation order. The Gaussian
  kernel and Silverman's n^(−1/5) are on the correctly rounded exp and pow (ADR 009). 1,212 more `descriptive` rows
  (1,115 KDE grids: 34 data sets × the four kernels × eight bandwidths and Silverman's, at points across and beyond the
  data and the specials; every refusal; 97 correlation matrices), 145 codec rows and 40 Debug rows. Every row passes on
  the first replay, at 0 ulp, on x86_64 ELF, PE and aarch64; `descriptive.cr.tsv` holds the 3 KDE rows where glibc's
  exp misrounds (by up to 3 ulp), and the port gives the correctly rounded value; 10 codec rows are ADR 007 row 16's
  whole-document refusals. `json::Kernel` and `json::write::Kernel` now go through the port's own codec. Four mutants
  fail 4 to 48 rows each. `tests/kde.tcyr` (43 checks) carries 1.3.0's KDE and correlation tests over.
- **M4 part a3: hisab's Jacobi and the PCA** (port plan §7; `src/linalg.cyr`, `src/pca.cyr`; ledger L6). hisab
  1.4.0's cyclic Jacobi `eigen_symmetric(a, tol, max_iter)`, transcribed term for term (the π/4 angle below 1e-12,
  rows then columns then V, no error when the budget runs out) on the correctly rounded atan, cos and sin, its order
  by |λ| stable (ADR 007 row 14, widened); and 1.3.0's `pca` with `PcaResult` (owned, with `_drop` and Clone; its
  derived codec reads rows of any lengths, as serde's does) and its Debug. 123 `linalg::eigen_symmetric` rows (the
  empty, 1 × 1 and 2 × 2 edges, the angle's threshold at, below and above 1e-12 after one sweep and at convergence,
  equal |λ|, tolerances 0 and ∞, budgets 0–3, seeded SPD and indefinite matrices to n = 10, Hilbert's and Lehmer's), 78
  `descriptive::pca` rows, 114 codec rows and 22 Debug rows. Every row passes at 0 ulp on x86_64 ELF, PE and aarch64:
  `linalg.cr.tsv` (9 rows) and `descriptive.cr.tsv` (3 more) hold the rows where a glibc misround of atan, cos or sin
  moves the iteration, and the port gives the correctly rounded model's bits. Six mutants fail 1 to 171 rows each.
  `tests/pca.tcyr` (37 checks) carries hisab's eigen tests and 1.3.0's PCA tests over.
  - **A target dependence fixed** ([ADR 007 row 17](docs/decisions/007-port-api-divergences.md)): on overflowing data
    an eigenvalue becomes NaN through 0·∞, with the hardware's default NaN sign (negative on x86, positive on
    aarch64), and `total_cmp` sorted PCA's components by it, so aarch64 ordered one golden row's components otherwise.
    Every NaN eigenvalue is now x86's default NaN before the sort; the model checks on every row that the rule gives
    1.3.0's x86 order.
- **M4 part b1: the hypothesis tests** (port plan §7; `src/hypothesis.cyr`). 1.3.0's `t_test_one_sample`,
  `t_test_two_sample` (Welch), `chi_squared_test` (exact p), `one_way_anova`, `ks_two_sample` (ties) and
  `ks_one_sample` (the CDF a function pointer and a context, D7), with `TestResult` (its name borrowed, or owned when
  read: `_drop`, Clone), `AnovaResult` and `KsResult`, their codecs and Debug, all in Rust's operation order. A new
  golden module, `hypothesis`, 1,202 rows (seeded, constant, tie- and ±0-heavy, overflowing and non-finite samples;
  every refusal; levels at and beside (0, 1)'s ends; five CDFs for the one-sample KS test), with 382 codec rows and 60
  Debug rows. Every row passes at 0 ulp on x86_64 ELF, PE and aarch64. **More accurate than 1.3.0:** the p-values come
  from the T1 incomplete beta and gamma (ADR 009), so `hypothesis.ref.tsv` holds 391 rows where 1.3.0's p-value moves:
  by up to 391 ulp for the one-sample t-test, 165 for Welch's, 219 for the χ² test, 100 for ANOVA, and 53 for the
  one-sample KS test (through Φ). Seven mutants fail 2 to 422 rows each (an eighth, `reject` at p = α exactly, has no
  input that reaches it). `tests/hypothesis.tcyr` (81 checks) carries 1.3.0's tests over. A String field's Debug
  escapes ASCII as Rust does (ADR 007 row 15, amended).
- **M4 part b2: the confidence intervals and the quantiles** (port plan §7; `src/hypothesis.cyr`). 1.3.0's `ci_mean`,
  `ci_two_means` (Welch's df), `ci_proportion` (Wald, clipped; successes and n u64 words) and `ConfidenceInterval`
  with its codec and Debug, on the private `t_quantile` (bisection on the T1 Student-t CDF) and `z_quantile` (Acklam
  and a Halley step on the T1 Φ). 395 more `hypothesis` rows (the quantiles at their region edges and specials, the
  intervals over the samples and levels, the proportions to u64::MAX), 97 codec rows and 20 Debug rows; every row passes
  at 0 ulp on x86_64 ELF, PE and aarch64, 15 where T1's or a correctly rounded value moves 1.3.0's. Three mutants fail
  2 to 141 rows each (a fourth, Acklam's region at p = 0.02425 exactly, is equivalent after the Halley step).
  `tests/hypothesis.tcyr` gains 1.3.0's CI and quantile tests (113 checks). **Measured against MPFR** (1,024 bits; the
  plan's §3.4 row): `z_quantile` is within 0.5 ulp on 2,427 of 3,215 p below ½ but up to 387 ulp near ½ and 9.4×10⁶ ulp
  above ½, and `t_quantile`'s bisection stops at 1e-12 relative (up to 1.5×10⁶ ulp): 1.3.0's algorithms, kept for
  parity, and recorded on the roadmap as T1 candidates after 2.0.0.
- **M4 part c: M4's gate** (port plan §7; results in `docs/development/port-parity.md` §10). **M4 is complete:**
  1.3.0's `descriptive.rs` and `hypothesis.rs` are ported. Every one of their rows passes at 0 ulp on x86_64 ELF, PE and
  aarch64: `descriptive` 24,497, `hypothesis` 1,608, `linalg`'s Jacobi 123, and 816 codec and 142 Debug rows.
  - **NIST StRD** (plan §3.6, D4): `scripts/golden/strd.py` fetches the nine univariate and eleven ANOVA sets into
    `build/strd/` (pinned by sha256, never committed); they are golden rows, and their LRE against the certified values
    is measured: the means keep 14–15 digits, the population variance 8.3 (NumAcc4) to 15, and 1.3.0's one-way ANOVA
    6.5–8.8 on the average-difficulty sets and −0.9–4.3 on SmLs07–09. D4 keeps Rust's operation order in 2.0; the
    shortfalls are 2.1 candidates on the roadmap;
  - **the soak** gains 10⁴ rounds of every M4 call, KDE, PCA and TestResult built, written, read and dropped: nothing
    taken (`tests/soak.tcyr`, 33 checks);
  - **surface parity:** `descriptive` and `hypothesis` are ported modules (255 items in seven modules, none pending);
  - **the harness** reads rows of up to 32,768 values (SmLs09's 18,009).
- **M5 part a: regression** (port plan §7; `src/regression.cyr`, `src/linalg.cyr`). 1.3.0's `linear_regression`
  (centered sums), `predict`, `residuals`; `polynomial_regression` on hisab 1.4.0's `least_squares_poly`, transcribed
  term for term (the raw Vandermonde columns, modified Gram–Schmidt, back substitution; ledger L5), `predict_poly`,
  `residuals_poly`; `logistic_regression` (Newton steps on hisab's Cholesky pair, l2, the stable sigmoid on the
  correctly rounded exp), `predict_logistic_proba`, `predict_logistic_class`; `LinearModel` (caller storage),
  `PolynomialModel` and `LogisticModel` (owned, `_drop`, Clone), their codecs and Debug. A new golden module,
  `regression`, 562 rows (exact and noisy lines and polynomials, offset x, constant, dependent and non-finite inputs,
  hisab's dependence threshold, separable and overlapping logistic data with one to four features), 264 codec rows and
  48 Debug rows. Every row passes at 0 ulp on x86_64 ELF, PE and aarch64; `regression.cr.tsv` holds the one logistic
  fit where glibc's exp misrounds. Five mutants fail 2 to 47 rows each (a sixth, the sums of squares from +0.0, is
  equivalent). `tests/regression.tcyr` (46 checks) carries 1.3.0's tests over.
- **M5 part b: time series** (port plan §7; `src/timeseries.cyr`). 1.3.0's `moving_average`,
  `exponential_smoothing`, `autocorrelation`, `difference`, `integrate`, `arima_fit` (Yule–Walker on hisab's Cholesky
  pair) and `arima_forecast`, the series into caller buffers (D11), and `ArimaModel` (owned, `_drop`, Clone) with its
  codec and Debug. A new golden module, `timeseries`, 1,322 rows (seeded, constant, trending, overflowing and
  non-finite series over the window, α, lag and order grids; AR(1)–AR(3) fits with drift and d = 0 … 3, their
  forecasts, c(0)'s 1e-30 floor), 97 codec and 16 Debug rows. Every row passes on the first replay, at 0 ulp, on
  x86_64 ELF, PE and aarch64. Five mutants fail 3 to 97 rows each. `tests/timeseries.tcyr` (45 checks) carries 1.3.0's
  tests over. `moving_average` refuses an output overlapping its input (its slide re-reads the window's first value).
- **M5 part c: Bayesian inference** (port plan §7; `src/bayesian.cyr`). 1.3.0's `BayesianUpdate` (validated: its
  codec through the constructor; `posterior`), `bayes_theorem` and `naive_bayes_classify` (log-posteriors on the
  correctly rounded ln, the 1e-300 floor held as a proven word). A new golden module, `bayesian`, 2,005 rows (the
  probability grid, the coherence bound at, below and above 1 + 1e-12, seeded and degenerate naive Bayes problems),
  97 codec and 10 Debug rows. Every row passes on the first replay, at 0 ulp, on x86_64 ELF, PE and aarch64. Two
  mutants (the coherence test and the winner's tie) fail 2 rows each. `tests/bayesian.tcyr` (19 checks).
- **M5 part d: M5's gate** (port plan §7; results in `docs/development/port-parity.md` §11). **M5 is complete:**
  1.3.0's `regression.rs`, `timeseries.rs` and `bayesian.rs` are ported, every row at 0 ulp on x86_64 ELF, PE and
  aarch64.
  - **NIST StRD** (plan §3.6, D4): Norris, Pontius, Filip and Wampler1–5 (fetched and pinned by `strd.py`) and the
    univariate sets' r(1), replayed as golden rows and measured: Norris and Pontius keep 11.8–15 digits, Wampler1–5's
    coefficients 6.5–10.9, Filip's 4.0 (hisab's Gram–Schmidt fits it; the plan expected a refusal), r(1) 9.0–15. The
    shortfalls are D4's 2.1 candidates on the roadmap;
  - **the soak** gains 10⁴ rounds of every M5 call: nothing taken (`tests/soak.tcyr`, 38 checks);
  - **surface parity:** `regression`, `timeseries` and `bayesian` are ported (300 items in ten modules, none pending).
- **M6 part a: Markov chains and hidden Markov models** (port plan §7; `src/markov.cyr`). 1.3.0's `MarkovChain`
  (owned, validated: `new`, `num_states`, `step` and `simulate` generic over `R: PmnRng`, `steady_state` with the
  stall switch to the lazy chain) and `HiddenMarkovModel` (owned, validated: `new`, `num_states`, `num_symbols`, the
  scaled forward log-likelihood, Viterbi with 1.3.0's tie rules, scaled Baum–Welch), their codecs through the
  constructors and their Debug. Trajectories, stationary distributions and paths go into caller buffers, each checked
  for aliasing. A new golden module, `markov`, 2,884 rows:
  - stochastic matrices at and past the 1e-6 row-sum bound, and every refusal;
  - walks from fixed seeds, with draws exactly on a cumulative sum and past a row's rounded sum;
  - steady states on periodic, slowly mixing (λ = ±0.995) and near-cyclic chains;
  - HMMs over sequences of up to 2,000 symbols, zero-probability sequences and unvisited states.

  It also has 226 codec rows and 20 Debug rows. Every row passes on the first replay, at 0 ulp, on x86_64 ELF, PE and
  aarch64, and glibc's ln never moves a log-likelihood or a path (`markov.cr.tsv` is empty). Twenty mutants each fail
  1 to 541 rows. Four of them first survived and were closed with rows: the strict `r < Σ`, the 0.999 stall factor,
  the 10⁴-step cap and the stall counter's reset. `tests/markov.tcyr` (110 checks) carries 1.3.0's tests over.
- **M6 part b: Monte Carlo** (port plan §7; `src/monte_carlo.cyr`).
  - **What's ported:** 1.3.0's `EstimateResult` and `monte_carlo_integrate` (Welford's mean and variance), and
    `monte_carlo_pi`. `McmcResult` is owned, and its codec reads ragged rows as the derive does.
    `metropolis_hastings` uses Box–Muller's `standard_normal` on the correctly rounded ln and cos, reads a NaN density
    as −∞ and escapes a zero-density start. In `gibbs_sampling`, each conditional gets Rust's `&mut dyn Rng` as a
    stack `PmnRngRef` (P3). The caller's functions are a function pointer and a context (D7).
  - **The rows:** a new golden module, `monte_carlo`, 1,608 rows: nine integrands, π, ten log-densities and five
    conditionals, from fixed seeds, and every refusal. It also has 174 codec rows and 18 Debug rows. Every row passes
    on the first replay, at 0 ulp, on x86_64 ELF, PE and aarch64.
  - **More accurate than 1.3.0:** `monte_carlo.cr.tsv` holds the 19 chains a glibc misround moves, and the port
    follows the correctly rounded chain on each.
  - **Mutants:** thirteen of seventeen fail 1 to 912 rows. One is equivalent. The other three need draws SimpleRng
    never makes, and `tests/monte_carlo.tcyr` (69 checks, 1.3.0's tests among them) catches them with a scripted
    `PmnRng`.
  - **A divergence** ([ADR 007](docs/decisions/007-port-api-divergences.md) row 18): a count at or past 2⁶³, such as
    a burn-in that would start a run of 2⁶³ steps, is refused rather than run.
- **M6 part c: M6's gate** (port plan §7; results in `docs/development/port-parity.md` §12.3). **M6 is complete:**
  1.3.0's `markov.rs` and `monte_carlo.rs` are ported.
  - **Three targets:** the whole corpus (18 modules, 311,620 rows ok, 54,279 accepted: 53,959 under ADR 9 and 320
    under ADR 7) replays at 0 ulp, with nothing failed, measured or pending, on x86_64 ELF, PE and aarch64;
  - **the soak** gains 10⁴ rounds of every M6 call. Each round builds, runs, writes, reads back and drops a chain, an
    HMM and the Monte Carlo results, and nothing is taken (`tests/soak.tcyr`, 43 checks);
  - **surface parity:** `markov` and `monte_carlo` are ported (335 items in twelve modules, none pending);
  - **the audit:** neither source has an aborting construct, and `#pure` is on the value-only helper;
  - **the benchmark rows:** M6's six rows run at 3.2–11.7× Rust (`docs/benchmarks-rust-v-cyrius.md`).
- **M7 part a: the soorat data shapes** (port plan §7, D9; `src/soorat.cyr`, in the core bundle with no feature flag).
  - **What's ported:** 1.3.0's `DistributionCurve`, `McmcTrace`, `RegressionFit`, `HistogramData` and
    `CorrelationMatrix`. Each is owned, its vectors and strings in one block, with Clone, the derived PartialEq,
    Debug and a codec that takes any document the derive does (ragged lengths included). `HistogramData::from_data`
    skips non-finite values and keeps the two-ulp floor on the bin width.
  - **The rows:** a new golden module, `soorat`, 363 rows: `from_data` on constant, 1e12, signed-zero, subnormal,
    ±f64::MAX and non-finite data over the bin grid, and each shape's equality on pairs one field apart (a NaN
    unequal to itself, −0 equal to +0). It also has 465 codec rows and 20 Debug rows. Every row passes at 0 ulp.
  - **Mutants:** all eight fail 2 to 192 rows each. `tests/soorat.tcyr` (47 checks) carries 1.3.0's nine tests over.
  - **Surface parity** now counts the PartialEq derive.
- **M7 part b: the AI client** (port plan §7, D8 as amended; `src/ai.cyr` and `src/ai_sandhi.cyr`, the `[lib.ai]`
  profile and its bundle `dist/pramana-ai.cyr`).
  - **What's ported:** 1.3.0's `StatQuery`, whose HooshClient is a base URL and a transport (`pmn_ai_sandhi_transport`
    for sandhi's POST, or a recorded one), and `QueryResult` with its codec and Debug, its values in key order (ADR 007
    row 9, amended). Also the data summary, the request body and the reply reader. The five tools carry their
    bounded arguments.
  - **Rust's float text:** `{:.4}` and `{:.1}` are exact with ties to even, on fmtf's bignum. `{}` gives the shortest
    digits positionally.
  - **A finding:** hoosh 1.3.0's client drops the tools and returns no tool calls, so 1.3.0's `query` always answers
    directly. The port keeps that wire behavior: `{"messages":[…],"model":…,"stream":false}`, with `json!`'s sorted
    keys, to `{base}/v1/chat/completions`. The tools are ported and proven behind it, and sending them is a 2.1
    candidate on the roadmap.
  - **The rows:** a new golden module, `ai`, 2,721 rows:
    - 2,581 rows of float text, the dyadic ties among them;
    - the summary and the request body;
    - 45 queries over recorded replies (statuses, Option fields absent or null, u32 usage bounds, the sequence form);
    - 71 tool calls, 1.3.0's bounded-argument tests among them.

    There are also 89 codec rows and 6 Debug rows. Every row passes at 0 ulp; `ai.ref.tsv` holds the 13 t-test rows
    on the T1 p-value.
  - **Mutants:** eleven of twelve fail rows; the twelfth is equivalent (steps 0 is refused all the same).
  - **Tests:** `tests/ai.tcyr` (40 checks) carries 1.3.0's four tests over. `tests/ai_sandhi.tcyr` drives sandhi's
    transport in a binary of its own: sandhi's static data alone fills cyrius's 128 KiB advisory, a request filed
    in sandhi.
- **M7 part c: M7's gate** (port plan §7; results in `docs/development/port-parity.md` §13.3). **M7 is complete:**
  1.3.0's `integration/soorat.rs` and `ai.rs` are ported.
  - **Three targets:** the whole corpus (20 modules) replays at 0 ulp on x86_64 ELF, PE and aarch64, with nothing
    failed, measured or pending;
  - **the soak** gains 10⁴ rounds of every M7 call, and nothing is taken (`tests/soak.tcyr`, 48 checks). Each round
    builds, compares, writes, reads back and drops the five shapes and a histogram, makes a query over a recorded
    reply, and calls the five tools. Its first draft found the AI client's text builders on the bump heap; they now
    sit on pool claims;
  - **the `[lib.ai]` bundle:** a consumer of `dist/pramana-ai.cyr` that includes `lib/sandhi.cyr` builds and runs on
    the three targets, its query to a closed port refused as `ComputationError`;
  - **surface parity:** `integration/soorat` and `ai` are ported (374 items in fourteen modules, none pending).
- **M8 part a: the Rust-test ledger** (port plan §7; `scripts/rust_test_ledger.py`,
  `docs/development/rust-test-ledger.md`). It accounts for every test of 1.3.0 (330: the `#[test]`s of
  `rust-old/src` and `rust-old/tests`, and the crate docs' three doc tests) by the Cyrius test file and groups that
  carry it. 319 are carried over, each as the Rust test states it, and the 11 of `tests/oracle.rs` retire with the
  `oracle` feature (ADR 010). `tests/integration.tcyr` (35 checks) carries 1.3.0's `tests/integration.rs` and its doc
  tests over. The ledger's check runs in CI.
- **M8 part b: the benchmark record** (port plan §7; `docs/benchmarks-rust-v-cyrius.md`). All 34 of 1.3.0's
  criterion rows are now in both columns. `tests/criterion.bcyr` runs whole the seventeen bodies no part ran as
  written, and the modules' benches run the rest (three pinned runs). Cyrius is 1.8–66× Rust, with a geometric mean
  of 10.0×: the correctly rounded primitives (ADR 009), the T1 functions in the cdfs (33–66×) and the codegen,
  each with every row at least as accurate as 1.3.0's.
- **M8 part c: the docs for 2.0** (port plan §7).
  - **The README** is rewritten for the Cyrius library: what it does, the accuracy contract, a quick start, the two
    bundles, and building and testing.
  - **`docs/guides/migration-2.0.md`** takes each ADR 007 row with its before and after, and covers the AI client's
    wire behavior. An appendix maps all 374 public items of 1.3.0 to their 2.0 names, from surface parity.
  - **The CHANGELOG** gains its *Breaking* section, and `docs/guides/getting-started.md` is refreshed.
  - **`docs/examples/`** has five programs: the quick start, a t-test, π and an MH chain, a Markov chain and an HMM,
    and a StatQuery over a recorded reply. CI compiles and runs each one.
- **M8 part d: the fuzz harness for the JSON readers** (port plan §7; `tests/pramana.fcyr`, replacing the scaffold's
  stub, run by `cyrius fuzz` and in CI).
  - **The inputs:** all 38 decoders, on documents mutated from a valid one by a seeded xorshift. A mutation flips,
    drops or inserts a byte from JSON's alphabet, doubles or cuts a span, truncates, splices two documents, or nests
    100 to 160 brackets deep. That is 76,000 documents a pass.
  - **What every one must do:** refuse with `DESERIALIZE` or `OUT_OF_MEMORY`, never a crash or another code. When
    accepted, it must round-trip: written, read back and written again to the same bytes (1,457 do). No pool slot
    may stay claimed.
  - **Two passes:** a second pass over the same documents gives the same digest and grows neither the bump heap nor
    the freelist's arena.
- **M8 part e: the release gate** (port plan §7). Every check passes on the release tree:
  - the golden corpus generated and validated, 369,563 rows in 20 modules, every one replayed at 0 ulp on x86_64 ELF,
    PE and aarch64;
  - `cyrius test` warning-free, and `test --bounds`, the fuzz harness, the five examples, `distlib --check` and
    `deps --locked`;
  - the upstream ledger, surface parity (374 items, none pending) and the Rust-test ledger (330 tests);
  - `cyrius audit`. Its doc check found 200 public functions without a doc comment: 23 in `src/` (among them the
    soorat shapes' clone, drop, eq and from_json, and the AI types' drops) and 177 test and bench helpers. Each now
    has one.

  Writing those comments found a bug in M6 part a: `HiddenMarkovModel`'s drop freed its block but left `transition`,
  `emission` and `initial` returning pointers into it. The drop now clears them, so a dropped model lends 0, as every
  other owned type's accessor does. `tests/markov.tcyr` (111 checks) pins it, and the check fails without the fix.
  VERSION is 2.0.0.
### Performance

- **M3's parameter checks inlined** (`src/dist.cyr`, `src/mathx.cyr`; M3 part a2's finding). Each is now one
  expression, which `#inline` accepts: 4–8 ns off a constructor's call, with the same bits. Measured A/B, three
  pinned interleaved rounds each way: Uniform's cdf 40 → 32 ns (now 5.5× Rust), Cauchy's pdf 45 → 37 ns, Normal's
  pdf 90 → 83 ns.
- **MultivariateNormal's ln 2π held as a constant** (`src/dist_mvn.cyr`; M3 part d2's finding), where it was computed
  on every density call. `scripts/crverify/consts.py` proves it, and its bits are unchanged. A 3-D log_pdf goes from
  246–249 to 176–178 ns (3.1× Rust) and a pdf from 310–313 to 236–239 ns.
- **The u128 division's fast path:** `combinations(60, 30)` falls from 28.5 µs to 1.14 µs (pinned, the same run),
  and is 8.4× Rust's 131 ns. The other counting rows are 4–24× Rust (`tests/combinatorics.bcyr` and its twin).
- **The pool's release** is a compare-and-swap rather than kimiya's full fence and plain store: a claim and its release
  fall from 35–36 ns to 18–19 ns (`tests/pool.bcyr`, three pinned, interleaved rounds each way). The stdlib's CAS
  already orders as acquire-release on x86_64 and aarch64.

### Changed

- **The Cyrius port scaffold** (port plan M0 steps 1–2).
  - **`cyrius port`** moved the Rust 1.3.0 crate into `rust-old/` (330 tests still pass there on its pinned
    toolchain) and created the Cyrius skeleton: `cyrius.cyml`, `src/main.cyr`, `tests/pramana.{tcyr,bcyr,fcyr}`.
  - **The repairs:**
    - CLAUDE.md merged with the Cyrius rules; the roadmap restored; `state.md` written;
    - the Rust workflows moved to `rust-old/.github/`, and the Cyrius CI extended with a frozen-oracle job;
    - the manifest reads `VERSION` and includes `bench`;
    - the Rust-only docs and scripts moved to `rust-old/`;
    - ADRs 006–009 (`docs/decisions/`);
    - CONTRIBUTING and SECURITY rewritten, and a README port banner added.

  `cyrius build`, `test`, `test --bounds`, `bench`, `fuzz`, `lint`, `fmt --check`, `vet`, `deps --locked` and
  `audit` all pass.
- **`cyrius.cyml`** (port plan M0 step 3):
  - **stdlib leaves:** math, ganita, overflow, tagged, result, freelist, fnptr, atomic and bayan, on top of the core
    leaves; `args` is dropped, since a library reads no command-line arguments;
  - **no hisab** (its four routines will be transcribed);
  - **dead-code elimination on:** the skeleton builds to 407,872 bytes, with 806,256 bytes eliminated;
  - **the lock:** 43 files, and 51 since M1 part d2 added `thread` to the test-only leaves.
- **Toolchain pinned**: `rust-toolchain.toml` moves from `stable` to `1.100.0`, the toolchain that records the port's golden values. The CI coverage job adds `llvm-tools-preview` to the pinned toolchain
- **Python is the parity proof; the Rust tooling is removed** ([ADR 010](docs/decisions/010-python-proof-rust-tooling-removed.md)).
  - **The golden generator** is `scripts/golden/gen.py`, with an emitter per module in `scripts/golden/emit/` on
    `validate.py`'s models of 1.3.0: glibc 2.44 through ctypes for 1.3.0's own bits, MPFR for the correctly rounded and
    T1 rows. Before the Rust generator was removed, `gen.py --compare` matched its corpus on all 329,431 rows in 11
    modules (fn, class, inputs and outputs; a NaN's payload aside, as class A compares it), and after `validate.py
    --write-cr` the overlays were byte-identical: `dist.cr` 1,283, `dist.ref` 31,437, `json.map` 170, `math.cr` 76,
    `special.cr` 91 and `special.ref` 20,621 rows.
  - **The corpus is generated, never committed**: `tests/golden/` (about 100 MB) is in `.gitignore`, and CI generates
    it before the build. `scripts/golden/digests.txt` holds the sha256 of every file, so a machine whose libm gives
    other bits fails `gen.py --digests`; `gen.py` refuses a machine other than x86_64 with FMA.
  - **Removed:** the Rust generator (`scripts/golden/src/`, its Cargo files), the probes' Rust twins and their Cyrius
    halves (P0, P1, P5, P7, P9's prototypes), the Rust baseline (`scripts/port-baseline/`) and the CI job that built
    the frozen oracle. The MPFR checker `check.c` and its merger moved to `scripts/crverify/`. The benchmark record
    keeps every twin's numbers; from M4 the Rust column is 1.3.0's criterion record, `rust-old/benchmarks.md`.
  - **`validate.py`** reads the lnΓ coefficients from `src/lgamma_data.cyr` instead of the Rust baseline.
  - **NIST StRD is committed** in `scripts/golden/strd.tar.xz` (12 KB, the 28 sets as NIST publishes them, public
    domain), and `strd.py` unpacks it into `build/strd/` instead of fetching. NIST's server answers GitHub's runners
    with HTTP 403, which failed CI's corpus step. Each set is still pinned by its sha256. The whole workflow passes
    on Ubuntu 26.04 (glibc 2.43, the runner's), with every corpus digest as recorded.

## [1.3.0] - 2026-11-14

Toolchain/dependency update and P(-1) audit/hardening sweep.

### Changed

- **Toolchain**: MSRV 1.89 → **1.100** (edition 2024 remains the latest edition); CI MSRV job updated
- **Dependencies**: hisab 1.3 → 1.4, hoosh 1.1 → 1.3, tokio 1.50 → 1.54, serde 1.0.229, serde_json 1.0.154, thiserror 2.0.21, criterion 0.5 → 0.8 (benches use `std::hint::black_box`); lockfile 318 → 274 crates
- **Removed unused `tracing` / `tracing-subscriber`** — nothing in the crate logged. The `logging` feature is kept as a reserved no-op so `features = ["logging"]` keeps building
- `deny.toml`: dropped license allowances not present in the tree (AGPL-3.0-only, OpenSSL, Unicode-DFS-2016, Zlib)
- **Special functions** (`math.rs`, see ADR 002 amendment): `erf`/`erfc` are a port of fdlibm `s_erf.c` (< 1 ulp; was A&S 7.1.26 with 1.5e-7 absolute and ~40% tail relative error); incomplete gamma/beta return both tails computed directly, with `O(√shape)` iteration budgets (was a fixed 200), cancellation-free prefactors, and a stable `ln_beta`
- `Normal::cdf`, all t/χ²/F p-values, `z_quantile` (now Halley-refined, full precision) and `t_quantile` inherit the accurate special functions; `Exponential`/`Weibull` CDFs use `exp_m1`
- **Poisson**: CDF via `Q(⌊x⌋+1, λ)` and PMF via a Stirling-form kernel — O(√λ)/O(1) instead of O(x²); sampling for `λ > 30` uses Hörmann's exact PTRS sampler instead of a normal approximation (different random stream for `λ > 30`)
- **Binomial**: CDF via the incomplete beta function and PMF via Loader's saddle-point form — O(1) instead of O(n·k); sampling for `n > 64` uses exact Beta order-statistic splitting (O(log n); different random stream for `n > 64`)
- `median`/`percentile`/`quartiles`/`iqr` use O(n) selection with `total_cmp`; `mode` is O(n log n) (was O(n²)) with the same first-occurrence tie-break
- `MarkovChain::steady_state` iterates the lazy chain `(I + P)/2` and tests the true residual `‖πP − π‖₁`, so periodic chains converge
- HMM forward/backward and Baum-Welch use Rabiner per-step scaling (the docs already claimed this); Baum-Welch accumulates emission counts in O(T·N)
- `linear_regression` uses centered two-pass sums; `chi_squared_test` uses the exact χ² upper tail (was the Wilson–Hilferty approximation)
- `MultivariateNormal`'s symmetry check is relative (`1e-10 · max|Σᵢⱼ|`) instead of absolute
- `HistogramData::from_data` skips non-finite values (and does not count them in `total`); bins are always strictly increasing, even for constant data
- `MarkovChain::step` rounding fallback picks the last *reachable* state instead of the last state

### Added

- `#![forbid(unsafe_code)]`, `#![warn(missing_docs)]`
- Validated deserialization (`#[serde(try_from)]`, wire format unchanged) for every distribution, `KernelDensity`, `MarkovChain`, `HiddenMarkovModel` and `BayesianUpdate`; `MultivariateNormal` recomputes its Cholesky factor on deserialize; `SimpleRng` maps a deserialized zero state to 1
- `ai::MAX_FORECAST_STEPS` (1000) and `ai::MAX_AR_ORDER` (32): model-supplied tool arguments are bounded; `QueryResult` is now `Serialize + Deserialize`
- 11 benchmarks: `normal_cdf_1000`, `poisson_cdf_lambda100_200pts`, `binomial_cdf_n200_20pts`, `binomial_sample_n10000_100`, `median_10001`, `mode_10000`, `ks_two_sample_1000`, `chi_squared_test_20`, `hmm_forward_1000`, `hmm_baum_welch_200_x5`, `steady_state_10` (34 total)
- 83 tests (236 → 319): one regression test per fixed defect, plus accuracy tests against closed forms, glibc `erf`/`erfc`, 50-digit decimal references and brute-force HMM likelihoods

### Fixed

- **Panics reachable from the public API** (all now errors or handled):
  - `median`/`percentile`/`quartiles`/`iqr` panicked on NaN input ("comparison does not implement a total order", Rust ≥ 1.81 sort); also `pca` eigenvalue sort
  - Deserializing a `MultivariateNormal` with a tampered `dim`/`cholesky_l`, or a `MarkovChain` with an out-of-range `state`, made `sample`/`step` panic; `MarkovChain::step` with an out-of-range public `state`; HMM methods with inconsistent public matrices; `predict_logistic_proba` on an empty model
  - `permutations(u64::MAX, 0)` and `polynomial_regression(.., usize::MAX)` overflowed; `metropolis_hastings`/`gibbs_sampling` with `n_samples + burn_in` overflow or huge `n_samples`; `arima_forecast` with huge `steps` (capacity overflow)
- **Hangs**: `Poisson::cdf`/`pdf` and `Binomial::cdf`/`pdf` were O(x²)/O(n·k) (effectively infinite for `x = 1e18` or `∞`); `Binomial::sample` was O(n) (`n = u64::MAX`); `mode` was O(n²)
- **Wrong results**:
  - `ChiSquared(1e6).cdf(1e6)` returned 0.11 (true 0.50): incomplete-gamma series truncated at 200 iterations; same for large-df chi-squared/Poisson/Gamma CDFs
  - HMM `forward_log_likelihood` returned `-inf` for sequences longer than a few hundred steps; Baum-Welch then returned `initial = [0, 0, …]`
  - `ks_two_sample` mishandled ties (identical samples gave D = 1/3); KS p-values for small λ came from a non-converged series
  - `integrate` (and `arima_forecast` with `d ≥ 2`) seeded every level with raw prefix values: Δ²-integration of `[1, 4, 9, 16, 25]` gave `[1, 5, 11, 19, 29]`
  - `Binomial::pdf` returned NaN for `p = 0` or `p = 1`
  - `linear_regression` reported "zero variance in x" for offset data such as `x = 1e9 + [0, 1, 2, 3]` (one-pass cancellation)
  - One-way ANOVA with zero within-group variance but different means gave a NaN p-value, so `reject` was silently `false`; tiny upper-tail F p-values rounded to 0
  - `learning_trials_to_power_law` / `response_times_to_hick_params` divided by the full slice length including skipped points (`T = 10·N⁻¹` fitted as `a = 3.51, b = 0.094`)
  - `monte_carlo_integrate` std error could be NaN (negative `E[f²] − E[f]²`); now Welford
  - Metropolis–Hastings started at a zero-density point computed `−∞ − −∞ = NaN` and never moved
  - `MarkovChain::steady_state` failed to converge for periodic chains
- **Validation gaps**: NaN/∞ parameters were accepted by every distribution constructor (`x <= 0.0` is false for NaN), `KernelDensity`, MVN, Markov/HMM rows, `logistic_regression` (`l2_reg`), `exponential_smoothing` (`alpha`), MCMC `proposal_std`, and Monte Carlo bounds; NaN `alpha`/`confidence_level` was accepted by every hypothesis test and CI (NaN p-value ⇒ `reject = false`); hypothesis tests, regressions, PCA and ARIMA now reject non-finite data; `chi_squared_test` rejects negative observed counts; `BayesianUpdate::new` rejects incoherent inputs (`likelihood · prior > evidence`, posterior > 1); `ks_one_sample` reports a CDF returning NaN; `Uniform::new` rejects widths that overflow
- `ai` `describe` tool advertised skewness/kurtosis it never computed
- Docs: `autocorrelation` (lag 0 returns 1), stale `MultivariateNormal::log_pdf` comment, threat model (claimed scaled HMM, tracing warnings, and Baum-Welch early stopping that did not exist), roadmap (bridges/soorat shipped in 1.1/1.2)

### Performance

Measured with criterion 0.8 on the same machine, interleaving original code → this change → original code
(`--warm-up-time 1 --measurement-time 3`); "before" is the faster of the two original-code runs. Benchmarks
whose code did not change moved +5% ± 3% between runs, so differences of that size are noise.

| Benchmark | Before | After | Change |
|-----------|-------:|------:|-------:|
| `distribution/poisson_cdf_lambda100_200pts` | 5.52 ms | 23.0 µs | **−99.6%** |
| `distribution/binomial_cdf_n200_20pts` | 3.13 ms | 3.80 µs | **−99.9%** |
| `distribution/binomial_sample_n10000_100` | 1.88 ms | 44.8 µs | **−97.6%** |
| `descriptive/mode_10000` | 13.8 ms | 174 µs | **−98.7%** |
| `descriptive/median_10001` | 108 µs | 18.4 µs | **−83%** |
| `markov/hmm_baum_welch_200_x5` | 267 µs | 151 µs | **−44%** |
| `markov/steady_state_10` | 979 ns | 597 ns | **−39%** |
| `distribution/mvn_sample_3d_1000` | 80.7 µs | 68.9 µs | **−15%** |
| `regression/linear_1000` | 4.32 µs | 3.83 µs | **−11%** |
| `distribution/chi_squared_cdf_1000` | 51.6 µs | 57.7 µs | +12% |
| `markov/hmm_forward_1000` | 35.9 µs | 44.5 µs | +24% |
| `distribution/poisson_sample_lambda100` | 17.0 µs | 29.7 µs | +74% |
| `hypothesis/chi_squared_test_20` | 88.6 ns | 156 ns | +77% |
| `distribution/normal_cdf_1000` | 11.7 µs | 24.4 µs | +109% |

The regressions buy correctness: `normal_cdf` now uses the fdlibm `erfc` (< 1 ulp instead of ~1e-7
absolute / ~40% tail error, two `exp` calls instead of one); `chi_squared_test` computes the exact χ² tail
instead of the Wilson–Hilferty approximation; λ > 30 Poisson draws are exact PTRS samples instead of
rounded Gaussians; the HMM forward pass scales every step (the old pass returned `-inf` beyond a few hundred
observations); the incomplete gamma function converges further (large-df CDFs were wrong). All other
benchmarks (t-test, KS, Student-t pdf, logistic, samplers, KDE, MCMC, …) are within noise (−1% to +8%,
logistic +10–22% across runs with ±8% spread). The O(x²)/O(n·k)/O(n²) → O(1)/O(log n)/O(n log n) changes
grow with input size: e.g. `Poisson::cdf(1e18)` and `Binomial::new(u64::MAX, p).sample()` now return
immediately instead of never.

## [1.2.0]

### Added
- **bridge/bodh** — psychology cross-crate bridges: `item_variances_to_alpha` (psychometric reliability), `z_rates_to_d_prime` (signal detection), `trait_scores_to_correlation` (construct relationships), `learning_trials_to_power_law` (learning curve fitting), `response_times_to_hick_params` (Hick's law coefficient extraction)

## [1.1.0]

### Added
- **bridge** — cross-crate primitive-value bridges for badal (ensemble spread to confidence, observation error to likelihood), kimiya (yields to mean/variance, replicates to t-statistic), ushma (uncertainty to Gaussian, sensor noise to std dev)
- **integration/soorat** — feature-gated `soorat-compat` module with visualization data structures: `DistributionCurve` (PDF/CDF plots), `McmcTrace` (sample chains), `RegressionFit` (predicted+confidence bands), `HistogramData` (binned from raw data), `CorrelationMatrix` (NxN heatmap)

### Updated
- hoosh 1.0.0 -> 1.1.0, majra 0.21.3 -> 1.0.2, iri-string 0.7.11 -> 0.7.12, zerocopy 0.8.47 -> 0.8.48

## [1.0.0] - 2026-03-28

### Added

- **AI**: Natural language statistical queries via hoosh (`ai` feature flag) — describe, correlate, regress, t-test, and forecast tools with LLM-driven dispatch
- **Distributions**: Gamma, Beta, Chi-Squared, Student-t, F, Cauchy, Weibull, Multivariate Normal (Cholesky-based sampling, log-PDF)
- **Regression**: Polynomial regression (QR-based least squares, Horner evaluation, R²), logistic regression (IRLS, L2 regularization, probability/class prediction)
- **Hypothesis testing**: One-way ANOVA (F-test, full SS decomposition), Kolmogorov-Smirnov test (one-sample and two-sample), confidence intervals (mean, two-means, proportion)
- **Quantile functions**: t-distribution (bisection) and standard normal (Acklam approximation)
- **Time series**: ARIMA (differencing/integration, Yule-Walker AR fitting, forecasting)
- **Descriptive**: Kernel density estimation (Gaussian, Epanechnikov, Uniform, Triangular; Silverman bandwidth), correlation matrix (Pearson), Principal Component Analysis (eigendecomposition)
- **Monte Carlo**: Metropolis-Hastings MCMC (Gaussian random walk, burn-in) and Gibbs sampling
- **Markov**: Hidden Markov Models (Forward algorithm, Viterbi decoding, Baum-Welch EM)
- **Math**: Shared crate-internal module with `ln_gamma`, `ln_beta`, regularized incomplete beta/gamma functions, erf/erfc
- Doc-tests for crate-level examples
- Benchmarks for all modules (23 benchmarks)
- 212 tests (194 unit + 15 integration + 3 doc-tests)

### Changed

- Hypothesis test functions (`t_test_one_sample`, `t_test_two_sample`, `chi_squared_test`) now accept configurable `alpha` significance level
- `#[non_exhaustive]` on all public structs with validated constructors
- Poisson sampling uses normal approximation for lambda > 30
- Gamma sampling uses iterative Ahrens-Dieter boost (no recursion)
- Dependencies use public crates.io versions (hisab, hoosh)

### Fixed

- Dead variable in naive Bayes classifier loop
- Missing serde roundtrip tests for Exponential, Poisson, Binomial, Bernoulli
- Potential stack overflow in Gamma sampling for small alpha
- Potential infinite loop in Poisson sampling for large lambda

## [0.1.0] - 2026-03-26

### Added

- Initial release
- Probability distributions: Normal, Uniform, Exponential, Poisson, Binomial, Bernoulli
- Descriptive statistics: mean, median, mode, variance, std_dev, skewness, kurtosis, percentiles
- Hypothesis testing: one-sample t-test, two-sample t-test, chi-squared test
- Linear regression with R-squared
- Bayesian inference: Bayes theorem, naive Bayes classifier
- Combinatorics: factorial, permutations, combinations, Stirling approximation
- Monte Carlo: integration, pi estimation, deterministic SimpleRng
- Markov chains: transition matrix, steady-state, simulation
- Time series: moving average, exponential smoothing, autocorrelation
- Serde support for all public types
- Criterion benchmarks
