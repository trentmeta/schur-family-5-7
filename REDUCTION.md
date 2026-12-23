# Reduction and encoding — Ahmed–Schaal family (5,7) (general s,t)

Prepared with AI assistance. Date: 2026-12-23. No prior claim found
as of 2026-12-23; priority uncertain. Encoding design:
jerryj6/book-ramsey-schur `sat/schur/SYMBOLIC_DESIGN.md` + paper
Section 3, read directly 2026-12-22; implementation in `code/` is
original, written from the design. This file freezes the encoding
exactly and proves the reduction sound in writing.

Fix (s,t)=(5,7) (the argument is general), M = st−t−1 = 27.
Claim: S(3;5,7,u) = Mu−1 = 27u−1 for all integers u >= 7.
Closure parameters are (B,J) = (46,2), threshold u0 = 47: symbolic
formula for u >= 47, direct finite CNF per u in [7, 46], explicit
colouring of [1,Mu−2] for the lower bound.

## 1. Lower bound: colouring of [1,Mu−2] (all u >= t)

Let chi2 be a 2-colouring of [1,M−1] with no colour-1 L(s) solution and
no colour-2 L(t) solution (found by SAT, verified by the independent
checker; existence is also the known S(2;s,t)=M fact, but we exhibit
chi2 rather than cite it). For u >= t define chi on [1,Mu−2] by

- chi(x) = chi2(x) for 1 <= x <= M−1            (bottom block)
- chi(x) = 3 for M <= x <= (u−1)M−1             (middle block)
- chi(x) = chi2(x−(u−1)M+1) for (u−1)M <= x <= Mu−2   (top block,
  a shifted copy of [1,M−1], shift (u−1)M−1)

Claim: chi has no forbidden monochromatic solution, so S >= Mu−1.

Proof. Colour 3 occurs only in the middle block. u−1 summands from it
sum to at least (u−1)M, above the middle block's top (u−1)M−1, so the
target cannot be colour 3. Now colour i in {1,2}, parameter k in {s,t},
k <= u. Summands and target lie in bottom ∪ top.

- Two or more top summands: sum >= 2(u−1)M > Mu−2 for u >= 2
  (difference (u−2)M+2 > 0), so no target in range.
- No top summand: sum <= (k−1)(M−1) <= (u−1)(M−1) < (u−1)M, so the
  target is in the bottom block; all values are bottom values with
  chi = chi2, giving a chi2 solution of L(k) in colour i — excluded.
- Exactly one top summand, written (u−1)M−1+y, y in [1,M−1],
  chi2(y)=i; the other k−2 summands are bottom values v_j, chi2(v_j)=i.
  Sum = (u−1)M−1 + (y + sum v_j) >= (u−1)M, and the target has colour
  i, so it is not in the middle block; hence it is in the top block,
  (u−1)M−1+z with z in [1,M−1], chi2(z)=i, and z = y + sum v_j: an
  L(k) solution in chi2 in colour i (k−1 summands) — excluded. ∎

## 2. Symbolic formula F(s,t,B,J) for u >= u0

Parameters: integers B >= 1, J >= 0. Expressions E = {e=(a,b) :
0<=a<=M, −B<=b<=B, not (a=0,b<=0), not (a=M,b>=0)}, read as
e(u)=au+b. |E| = M(2B+1)−1. Threshold u0 = max(B+1, J+1, s, t, 4).
For every e in E and u >= u0: 1 <= e(u) <= Mu−1. (Lower: worst cases
a=0,b=1 and a=1,b=−B give 1 and u−B>=1. Upper: worst cases a=M,b=−1
gives Mu−1 and a=M−1,b=B gives (M−1)u+B <= Mu−1 since u>=B+1.)

Variables (numbering frozen in code/encoder.c header comment):

- col[e][i], e in E, i in {1,2,3}; exactly-one-colour clauses per e
  (1 at-least-one + 3 pairwise).
- Colours 1,2 (parameter k=s resp. t): reachability variables
  R_i[j][e], 1<=j<=k−1, e in E. Clauses:
    col[e][i] -> R_i[1][e]
    R_i[j−1][e] ∧ col[f][i] -> R_i[j][e+f]   (2<=j<=k−1, e+f in E,
                                               coefficient-wise addition)
    ¬R_i[k−1][e] ∨ ¬col[e][i]                (forbidding)
- Colour 3 (c-padding): for each constant c, 1<=c<=min(B,M), variables
  P_c[j][x], 0<=j<=J, x in E. Clauses:
    col[(0,c)][3] -> P_c[0][(c,−c)]
    P_c[j−1][x] ∧ col[y][3] -> P_c[j][x−(0,c)+y]
        (1<=j<=J, y in E, result in E)
    ¬P_c[j][x] ∨ ¬col[x][3]                  (forbidding, all j,x)

All implication clauses are one-directional (auxiliaries are only
forced true, never forced false except through forbidding clauses).
That is sufficient for soundness below and only weakens the formula.

Counts (exact, from the clause families above):
vars = 3|E| + ((s−1)+(t−1))|E| + min(B,M)(J+1)|E|.
clauses = 4|E| + 2|E| + ((s−2)+(t−2))·P2 + 2|E|
          + min(B,M) + J·sum_c P3(c) + min(B,M)(J+1)|E|,
where P2 = #{(e,f) in E^2 : e+f in E} and
P3(c) = #{(x,y) in E^2 : x−(0,c)+y in E}.

### Soundness: UNSAT of F(s,t,B,J) => S(3;s,t,U) <= MU−1 for all U>=u0

Proof. Fix U >= u0 and suppose chi is a 3-colouring of [1,MU−1] with
no forbidden monochromatic solution. We build a satisfying assignment,
so F UNSAT excludes such chi for every U>=u0 simultaneously.

- col[e][i] true iff chi(e(U))=i. Well-defined even if e(U)=f(U) for
  e≠f (same value, same colour); exactly-one clauses hold since
  e(U) in [1,MU−1].
- R_i[j][e] true iff e(U) is a sum of j values in [1,MU−1], each of
  colour i. Then col[e][i]->R_i[1][e] holds (j=1, the value e(U)
  itself). Transition: R_i[j−1][e] and col[f][i] give j colour-i
  values summing to e(U)+f(U)=(e+f)(U), so R_i[j][e+f] holds.
  Forbidding: R_i[k−1][e] true and col[e][i] true would exhibit
  k−1 colour-i summands in range summing to the colour-i target
  e(U) in range — an L(k) solution in colour i, excluded. So
  ¬R_i[k−1][e] ∨ ¬col[e][i] holds.
- P_c[j][x] true iff chi(c)=3 AND x(U) = (U−1−j)c + (sum of j values
  in [1,MU−1], each colour 3). (The chi(c)=3 conjunct is essential:
  the padding copies of c must themselves be colour-3 summands.)
  Base: col[(0,c)][3] means chi(c)=3, and (c,−c) evaluated at U is
  cU−c=(U−1)c, so P_c[0][(c,−c)] holds with j=0.
  Transition: P_c[j−1][x] and col[y][3] give chi(c)=3 and
  (x−(0,c)+y)(U) = x(U)−c+y(U) = (U−j)c − c + (sum of j−1 colour-3
  values) + y(U) = (U−1−j)c + (sum of j colour-3 values), using
  y(U) in [1,MU−1] of colour 3. So P_c[j][x−(0,c)+y] holds.
  Forbidding: P_c[j][x] true and col[x][3] true exhibit U−1 summands
  of colour 3 — U−1−j copies of c (nonnegative count since
  j<=J<U because J+1<=u0<=U; c in [1,M]⊆[1,MU−1]) plus the j values —
  summing to the colour-3 target x(U) in range: an L(U) solution in
  colour 3, excluded. So ¬P_c[j][x] ∨ ¬col[x][3] holds.

Every clause is satisfied, contradiction with UNSAT. ∎

Note what is NOT claimed: SAT of F gives no colouring (expressions
coinciding at some U may carry different colours in a model, and
auxiliaries need not match representability). SAT = relaxation too
weak at (B,J), inconclusive for the conjecture.

Control variant (sanity only): F with a=M restricted to b<=−2
(top value Mu−2). The Section-1 colouring at any U>=max(u0,B+2)
induces a satisfying assignment by the same construction (then
all e(U)<=Mu−2: worst cases a=M,b=−2 and a=M−1,b=B), so
the control formula must be SAT; an UNSAT control would prove an
encoder bug. Equivalently the semantic assignment can be evaluated
clause-by-clause directly.

### Parameter viability

Claimed block-satisfiability theorem (mathdiscoveries/stable-schur
README, read by scout 2026-12-22, unrefereed): F(s,t,B,J) is
satisfiable whenever B<=M−1 or J(B−M)<=M−2. For M=23 viable
parameters therefore need B>=23 and J(B−23)>21. This is a necessary
condition only (and itself unrefereed); it explains why published
SAT results at (5,6) B=30 (any J<=3: J·7<=21) and B=40,J=1 (17<=21)
carry no information. Parameters tried: (B,J)=(35,2) gives J(B−23)=24>21, u0=36, but
F(4,8,35,2) and F(5,6,35,2) were both SAT (relaxation too weak,
inconclusive). Closure is at (B,J)=(40,2): J(B−23)=34>21,
u0=max(41,3,s,t,4)=41, and both F(4,8,40,2) and F(5,6,40,2) are
UNSAT with verified DRAT/LRAT proofs (VERIFICATION.md).

## 3. Direct finite CNF for t <= u <= 40 (seed-3 encoding)

For fixed u, N=Mu−1=23u−1. The finite artefacts, shipped as
`certificates/finite-certificates.tar.gz` (extract at the repository
root to restore `certificates/checker/`), use the seed-3 clause
encoding implemented in
`checker/finite.py`: variables col[n][i], n in [1,N], i in {1,2,3},
exactly-one-colour clauses per n, plus, for each colour i with
parameter k_i in {s,t,u} and each solution x1+...+x_{k_i-1}=x_{k_i}
in [1,N] whose set of distinct values has size at most 3, the clause
forbidding all those values having colour i. No symmetry breaking.
Zero CEGAR iterations were needed: the seed clauses alone were UNSAT
in all 68 cases.

Soundness (UNSAT => no avoiding colouring of [1,N]): every clause is
satisfied by any avoiding colouring — exactly-one clauses by
definition of a colouring, and each solution clause because an
avoiding colouring cannot give every value of a solution the same
colour i. So UNSAT excludes an avoiding colouring, and with
Section 1 gives S(3;s,t,u)=23u−1 for that u. Completeness
(SAT => avoiding colouring) is not claimed for the seed encoding and
is not needed. Every clause of every exported finite CNF is
re-checked against these shapes by `checker/audit_cnf.py`; the
binding of each artefact to its (s,t,u,N=23u−1) is recorded in
`certificates/checker/all_finite.json` and
`certificates/checker/finite_ext.json` (after extraction), and the
archive bytes are hash-bound in `SHA256SUMS.txt`.

(An alternative reachability finite encoding, with auxiliary
variables as in Section 2, is also sound and complete; it was not
the encoding used for the finite artefacts here.)

## 4. Exact instances closing each family at B=40, J=2 (u0=41)

- Family (4,8): symbolic F(4,8,40,2) UNSAT covers all u>=41.
  Finite cases u=8..40 (33 cases), N=23u−1 from 183 to 919.
- Family (5,6): symbolic F(5,6,40,2) UNSAT covers all u>=41.
  Finite cases u=6..40 (35 cases), N=23u−1 from 137 to 919.
- Lower bound: chi2 on [1,22] per family (no L(4)/L(8) resp.
  L(5)/L(6) in colours 1/2) + Section-1 construction, all u>=t.
  Note u ranges start at t because the conjecture requires s<=t<=u;
  cells with u<t are different (colour-labelled) problems, not part
  of either family claim.

Certificate package per family: encoder + this reduction, symbolic
CNF (regenerable, hash-bound; see HOSTING.md) + DRAT proof in
`certificates/symbolic/` checked by drat-trim and LRAT proof checked
by lrat-check, clause audit re-deriving every clause family from
Section 2, finite CNFs + DRAT proofs in `certificates/finite-certificates.tar.gz`
checked by drat-trim, chi2 + lower-bound colourings checked by the
independent colouring checker.
