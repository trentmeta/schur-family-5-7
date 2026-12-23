# Ahmed–Schaal Schur family (5,7): S(3;5,7,u) = 27u−1

Prepared with AI assistance.

**Candidate exact value, computational proof package, 2026-12-23:**

- **S(3;5,7,u) = 27u−1 for all integers u ≥ 7**

This is the (s,t) = (5,7) family of the Ahmed–Schaal generalized
Schur conjecture. No prior claim found as of 2026-12-23. Priority is
uncertain: unpublished or private computation cannot be excluded, and
this package has not had external or referee review. No novelty,
priority, or "first" claim is made. The general conjecture is not
proved; neighbouring families (4,8) and (5,6) were packaged
2026-12-22, (4,9) on 2026-12-23, and (4,4), (4,5), (4,6), (5,5),
(4,7) were claimed earlier by others (unrefereed). The finite cell
S(3;5,7,7)=188 was claimed earlier by others; the family claim here
is for all u ≥ 7.

## Plain terms

Colour 1, 2, 3, … with three colours. Colour 1 must avoid
x1+…+x4 = x5 all colour 1; colour 2 must avoid x1+…+x6 = x7 all
colour 2; colour 3 must avoid x1+…+x_{u−1} = x_u all colour 3.
Repetition allowed. S(3;5,7,u) is the smallest N where every
3-colouring of [1,N] is forced to contain one such monochromatic
solution. That forcing point is exactly N = 27u−1 for every u ≥ 7;
[1,27u−2] can still be coloured safely (explicit colouring included).
Formally L(k) is x1+…+x_{k−1} = x_k in positive integers, colours
labelled. Ahmed–Schaal predicts S(3;s,t,u) = (st−t−1)u−1 for
4 ≤ s ≤ t ≤ u; here st−t−1 = 27. See DEFINITIONS.md.

## How the proof works

Split at u = 47. See REDUCTION.md and PRUNING_AUDIT.md.

1. **All large u at once (u ≥ 47).** Symbolic SAT formula
   F(5,7,46,2), exact reachability-pruned (pruned SAT ⇔ full SAT;
   36,586,035 clauses, 235,940 vars incl. 143,762 isolated
   unreachable P-vars), encodes every u ≥ 47 simultaneously. UNSAT
   (Kissat, 282 s), DRAT and LRAT machine-checked. No symmetry
   breaking. Encoding design follows the published design in
   jerryj6/book-ramsey-schur; implementation here is original.
2. **Finite cases (u = 7..46).** 40 direct CNFs at N = 27u−1, all
   UNSAT, clause-audited, DRAT-checked (FINITE_LOWER.md).
3. **Lower bound (all u ≥ 7).** Band colouring of [1,27u−2] from
   chi2 `11122222222211222222222111` on [1,26] (`colourings/`),
   proved in REDUCTION.md §1, machine-checked u = 7..200.

## Verify

    ./run_all.sh quick      # build, colourings, counts, one finite audit
    ./run_all.sh symbolic   # regenerate CNF, hash-check, DRAT if set

Finite certificates ship as `finite-certificates.tar.gz` in the
Release v1.0 assets (over the web-upload limit): download it into
`certificates/`, extract at repo root. Large artefacts (CNF 762 MB,
LRAT 332 MB) are regenerable / hash-listed in
LARGE_ARTEFACTS.sha256; see HOSTING.md and VERIFICATION.md.
