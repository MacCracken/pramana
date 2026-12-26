"""Vendors kimiya's double-double kernel into src/crmath_data.cyr and src/crmath.cyr (ledger L8).

The special functions of ADR 009 (T1: erf, ln Γ, the incomplete gamma and beta) work in double-double, on kimiya
2.0.2's ln core and exp core, its powers of two, and its exact two-sums, Dekker product and three-term sum (probe P9).
ganita vendors the same code for its correctly rounded tier, which gives rounded results only: the cores are private to
it.

After soorat's scripts/vendor_crmath.py: this copies the dependency closure of ROOTS (functions with their doc
comments, and the tables of src/mathx_data.cyr they read) and the scalars of SCALARS in kimiya's source order, from
kimiya's git tag VERSION (not its working tree), renaming `_km_` → `_pmn_km_` and `_KM_` → `_PMN_KM_` so nothing
collides with a consumer that includes kimiya too.

Since kimiya 2.0.2 the tables are `const` string literals (`const NAME = "\\xHH…";   #skip-lint`, word i at
`load64(NAME + 8·i)`, no `&`) and the scalars stay `var`s, so both kinds are gathered. Each line is copied byte for byte
with only its name renamed: the compiler stores identical literals once, so every vendor's copy of a table in one
program shares one stored copy of its bytes, and none counts as static data (kimiya's
docs/architecture/001-vendored-mathx.md). Usage, from the repo root:

    python3 -I -B scripts/vendor_crmath.py .            # write src/crmath_data.cyr and src/crmath.cyr from ../kimiya
    python3 -I -B scripts/vendor_crmath.py . --check    # exit 1 when either differs from what ../kimiya gives

Without ../kimiya (CI checks out pramana alone), `--check` reports "unverified" and exits 0. Stdlib only.
"""

import os
import re
import subprocess
import sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else ".")
CHECK = "--check" in sys.argv
KIMIYA = os.path.join(os.path.dirname(ROOT), "kimiya")
VERSION = "2.0.2"
ROOTS = ["_km_ln_core", "_km_exp_core", "_km_cr_pow2", "_km_two_sum", "_km_fast_two_sum", "_km_two_prod",
         "_km_rn3"]
# Scalars the special functions read themselves: exp's overflow bound, and π as a double-double.
SCALARS = ["_KM_CR_EXPM1_OVF", "_KM_CR_SC_PIH", "_KM_CR_SC_PIM"]
OUT_DATA = os.path.join(ROOT, "src", "crmath_data.cyr")
OUT_FNS = os.path.join(ROOT, "src", "crmath.cyr")


def items(text, kind):
    """{name: (start, end)} of the top-level `fn`, `var` or `const` items of text, each starting at its doc
    comment."""
    out = {}
    lines = text.split("\n")
    offs = [0]
    for ln in lines:
        offs.append(offs[-1] + len(ln) + 1)
    pat = re.compile({"fn": r"^fn (\w+)\(", "var": r"^var (\w+)", "const": r"^const (\w+)"}[kind])
    for i, ln in enumerate(lines):
        m = pat.match(ln)
        if not m:
            continue
        j = i
        while j > 0 and lines[j - 1].startswith("#"):
            j -= 1
        k = i
        if kind == "fn":
            while lines[k] != "}":
                k += 1
        elif "{" in ln and "}" not in ln:
            while not lines[k].startswith("}"):
                k += 1
        out[m.group(1)] = (offs[j], offs[k + 1])
    return out


def git_show(path):
    return subprocess.run(["git", "-C", KIMIYA, "show", f"{VERSION}:{path}"], capture_output=True, text=True,
                          check=True).stdout


def rename(text):
    """kimiya's names to pramana's. The prefix is 4 characters longer, so a comment line it pushes past 120 columns is
    wrapped at its last space before them (lint's limit); nothing else changes."""
    text = re.sub(r"\b_km_", "_pmn_km_", text)
    text = re.sub(r"\b_KM_", "_PMN_KM_", text)
    out = []
    for line in text.split("\n"):
        stripped = line.lstrip()
        if len(line) <= 120 or not stripped.startswith("#"):
            out.append(line)
            continue
        lead = line[: len(line) - len(stripped)] + "# "
        cut = line.rfind(" ", 0, 121)
        out.append(line[:cut])
        out.append(lead + line[cut + 1:])
    return "\n".join(out)


def main():
    if not os.path.isdir(os.path.join(KIMIYA, ".git")):
        if CHECK:
            print("vendor_crmath: unverified (../kimiya is not checked out)")
            return 0
        print("vendor_crmath: ../kimiya not found", file=sys.stderr)
        return 1
    try:
        src = git_show("src/mathx.cyr")
        data = git_show("src/mathx_data.cyr")
        commit = subprocess.run(["git", "-C", KIMIYA, "rev-parse", "--short", VERSION], capture_output=True,
                                text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"vendor_crmath: can't read kimiya's tag {VERSION}: {e}", file=sys.stderr)
        return 1
    fns = items(src, "fn")
    dtabs = items(data, "const")                  # the tables are consts since kimiya 2.0.2, the scalars still vars
    dvars = {**items(data, "var"), **dtabs}
    consts = items(src, "const")  # mathx.cyr's own compile-time constants (`_KM_INF`), copied with the functions
    missing = [r for r in ROOTS if r not in fns] + [r for r in SCALARS if r not in dvars]
    if missing:
        print(f"vendor_crmath: kimiya {VERSION} has no {', '.join(missing)}", file=sys.stderr)
        return 1
    seen, need, cneed, stack = set(), set(SCALARS), set(), list(ROOTS)
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        seen.add(name)
        a, b = fns[name]
        body = src[src.index("fn " + name + "(", a):b]
        for ref in re.findall(r"\b(_[kK][mM]_\w+)\b", body):
            if ref in fns and ref not in seen:
                stack.append(ref)
            elif ref in dvars:
                need.add(ref)
            elif ref in consts:
                cneed.add(ref)
    order_fns = sorted(seen, key=lambda n: fns[n][0])
    order_vars = sorted(need, key=lambda n: dvars[n][0])
    order_consts = sorted(cneed, key=lambda n: consts[n][0])
    ntabs = sum(1 for n in order_vars if n in dtabs)
    counts = f"{len(order_fns)} functions, {ntabs} tables, {len(order_vars) - ntabs} scalars"
    origin = f"kimiya {VERSION} (tag {VERSION}, {commit})"
    data_head = [
        "# crmath_data.cyr — the tables of pramana's double-double kernel, vendored from",
        f"# {origin} src/mathx_data.cyr, where they are generated from MPFR 4.2.2.",
        "# GENERATED by scripts/vendor_crmath.py: do not edit. Regenerate: python3 -I -B scripts/vendor_crmath.py .",
        "# (--check verifies it against ../kimiya)",
        "#",
        f"# The {ntabs} tables and {len(order_vars) - ntabs} scalars src/crmath.cyr and the special functions read, renamed",
        "# `_KM_` → `_PMN_KM_`. kimiya is GPL-3.0-only, as pramana is. Each table is a `const` string literal: its",
        "# little-endian 64-bit words, word i at `load64(T + 8·i)`, read without `&` (a const has no storage). Each line",
        "# is kimiya's byte for byte, renamed only, so every copy of a table in a program shares one stored copy of its",
        "# bytes, and none is static data.",
        "",
        "",
    ]
    fns_head = [
        f"# crmath.cyr — pramana's double-double kernel, vendored from {origin}",
        "# src/mathx.cyr. GENERATED by scripts/vendor_crmath.py: do not edit. Regenerate:",
        "# python3 -I -B scripts/vendor_crmath.py .   (--check verifies it against ../kimiya)",
        "#",
        "# What the special functions of ADR 009 build on (probe P9): the double-double ln and exp cores, 2^e, and the",
        "# exact two-sums, Dekker product and three-term sum, kimiya's `_km_*` renamed (`_km_` → `_pmn_km_`, `_KM_` →",
        "# `_PMN_KM_`).",
        f"# {len(order_fns)} functions in all, in kimiya's source order; the ADR and section numbers in the comments "
        "below are",
        "# kimiya's. Its tables are src/crmath_data.cyr. kimiya is GPL-3.0-only, as pramana is. The rounded functions",
        "# are ganita's (src/mathx.cyr).",
        "# UPSTREAM(L8): ganita:docs/development/issues/archived/2026-11-15-special-functions-scope-request.md",
        "#   goes with the special functions built on it once ganita takes them on; parity: their rows",
        "",
        "",
    ]
    # Only the vendored text is renamed: the headers name kimiya's originals.
    data_text = "\n".join(data_head) + rename("".join(data[dvars[n][0]:dvars[n][1]] + "\n" for n in order_vars))
    fns_text = "\n".join(fns_head) + rename("".join(src[consts[n][0]:consts[n][1]] + "\n" for n in order_consts)
                                             + "".join(src[fns[n][0]:fns[n][1]] + "\n" for n in order_fns))
    data_text = data_text.rstrip("\n") + "\n"
    fns_text = fns_text.rstrip("\n") + "\n"
    if CHECK:
        stale = []
        for path, text in ((OUT_DATA, data_text), (OUT_FNS, fns_text)):
            try:
                with open(path, encoding="utf-8") as f:
                    if f.read() != text:
                        stale.append(os.path.relpath(path, ROOT))
            except FileNotFoundError:
                stale.append(os.path.relpath(path, ROOT))
        if stale:
            print(f"vendor_crmath: {', '.join(stale)} stale (regenerate: python3 -I -B scripts/vendor_crmath.py .)")
            return 1
        print(f"vendor_crmath: ok ({origin}: {counts})")
        return 0
    for path, text in ((OUT_DATA, data_text), (OUT_FNS, fns_text)):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {os.path.relpath(path, ROOT)}: {text.count(chr(10))} lines")
    print(f"{counts} from {origin}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
