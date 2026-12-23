# Independent audit — reduction + exact pruning, S(3;5,7,u)=27u−1 swing

Prepared with AI assistance. Priority UNCERTAIN; no priority claim is made or audited here.

Scope: encoder_pruned.c, audit_cnf.c, REDUCTION.md (general s,t; re-derived at s=5,t=7 below), symbolic logs/hashes. CNF header/hash checked in packaging; DRAT/LRAT checker verdicts in VERIFICATION.md.

## Verdict: SOUND (family claim still finite cases + artefact binding in FINITE_LOWER.md / LARGE_ARTEFACTS.sha256)

1. **Reduction sound at the swing parameters.** F(5,7,46,2) pruned
   UNSAT (Kissat, 36,586,035 clauses, DRAT and LRAT both VERIFIED in
   the logs read) therefore implies: no avoiding 3-colouring of
   [1,27U−1] for any U ≥ 47, i.e. S(3;5,7,U) ≤ 27U−1 for U ≥ 47.
   With the lower bound verified in §1, S(3;5,7,U) = 27U−1 for all
   U ≥ 47. Equality for all u ≥ 7 additionally needs the 40 finite
   cases u = 7..46, which are certified separately (FINITE_LOWER.md).
2. **Pruning is exact.** Pruned SAT ⇔ full SAT, by the extension
   argument (§2) and by exact clause-set comparison on 156 small
   instances (§3). The pruned UNSAT has exactly the force of a full
   UNSAT; nothing was lost or manufactured by pruning.
3. **`encoder_pruned.c` matches the spec clause-by-clause**, and an
   independent recount of the swing instance agrees exactly with the
   CNF header `p cnf 235940 36586035` and with every family count in
   `audit_5_7_B46J2.log` (§4). `encoder_pruned.c` is byte-identical
   to the (4,9) swing encoder (sha256
   24e535bb7ba893d1283e69c76cdd27ea49e94cd227aab034b708a07d5bcc1d25),
   but that was treated as a cross-check, not as evidence.

Caveats (none affects soundness of the symbolic UNSAT implication):

- `audit_pruned.c` checks clause *shapes*, family *counts*, and
  duplicate 64-bit hashes. For the five unpruned families, shape +
  full count + no duplicates pins the exact clause set. For the two
  P families it pins only "a subset of the full P clauses of the
  pruned cardinality": a hypothetical swap of a kept clause for a
  dropped one would pass. That cannot hurt UNSAT soundness (any
  subset of the full formula that is UNSAT makes the full formula
  UNSAT), and exactness of the P set is instead established by the
  encoder code reading, the 156 exact small-case comparisons, and
  the independent recount. For a certificate, either strengthen the
  audit to check reachability membership per P clause or bind the
  CNF by hash to a fresh run of the audited encoder.
- Artefact binding: CNF sha256 in LARGE_ARTEFACTS.sha256, regenerable via ./run_all.sh symbolic from audited encoder (argv 5 7 46 2); DRAT in certificates/symbolic/.
- Variable numbering is the full (uncompacted) numbering: 235,940
  vars, of which 143,762 are isolated unreachable P-vars. No clause
  or soundness effect; certificate text must describe it as such.
- `count_pruned.c` supports heuristic caps (Ay/Af/Ccap); the swing
  encoder has no caps, and the PHASE0 count 36,586,035 equals the
  uncapped recount in §4, so no cap was in play for this instance.

## 1. Reduction at s=5, t=7, B=46, J=2

Arithmetic: M = st−t−1 = 35−7−1 = 27. Margin J(B−M) = 2·19 = 38;
viability threshold M−2 = 25; excess 13. u0 = max(B+1, J+1, s, t, 4)
= max(47, 3, 5, 7, 4) = 47. |E| = M(2B+1)−1 = 27·93−1 = 2,510.
c ranges over 1..min(B,M) = 1..27. All confirmed by recount (§4).

Semantic-assignment proof re-derived for these parameters. Fix
U ≥ 47 and an avoiding colouring χ of [1,27U−1] (colour 1: no L(5),
colour 2: no L(7), colour 3: no L(U); L(k) = x1+…+x_{k−1} = xk,
positive integers, repetition allowed).

- Range: every e = (a,b) ∈ E has 1 ≤ e(U) ≤ 27U−1. Tight corners at
  U = 47: (1,−46) ↦ 1; (26,46) ↦ 1,268 = (27,−1) ↦ 27·47−1. The
  bound (M−1)U+B ≤ MU−1 is exactly U ≥ B+1 = 47, so u0 cannot be
  lowered for this B. Colliding expressions (e(U) = f(U), e ≠ f) get
  the same colour in the semantic assignment; exactly-one clauses
  hold. Collisions only weaken the relaxation, never unsound it.
- Colours 1,2: R_i[j][e] ⟺ e(U) is a sum of j colour-i values in
  range (j = 1..4 for colour 1, j = 1..6 for colour 2). Base,
  transition (coefficient-wise e+f, value e(U)+f(U)), and forbidding
  clauses hold; forbidding at j = k−1 exhibits a genuine L(k)
  solution. Transitions whose coefficient sum leaves E have no
  clause — a weakening only.
- Colour 3: P_c[j][x] ⟺ χ(c) = 3 AND x(U) = (U−1−j)c + (sum of j
  colour-3 values in range), j = 0..2. The χ(c)=3 conjunct is
  present and essential (the padding copies of c must themselves be
  colour-3 summands). Base: col[(0,c)][3] means χ(c)=3, and (c,−c)
  evaluates to (U−1)c; (0,c) and (c,−c) are in E exactly because
  1 ≤ c ≤ 27 ≤ B (at c=27=M, b=−27<0, so the a=M exclusion does not
  bite). Transition arithmetic x(U)−c+y(U) = (U−1−j)c + sum_j
  rechecked. Forbidding: P_c[j][x] with col[x][3] exhibits U−1
  colour-3 summands — U−1−j ≥ 44 copies of c plus j values — summing
  to the colour-3 target x(U): a genuine L(U) solution, repetition
  of c allowed by the definition. If χ(c) ≠ 3 all P_c are
  semantically false and the P clauses hold vacuously. The j=0
  forbidding case is included and valid.
- Auxiliaries are one-directional; soundness needs only that an
  avoiding colouring induces one satisfying assignment. No converse
  is claimed: SAT of F (pruned or full) would give no colouring and
  refute nothing. (Here F is UNSAT, so the implication fires.)

Margin/viability: the condition "B ≤ M−1 or J(B−M) ≤ M−2 ⇒ F SAT"
is unrefereed and is used only to choose (B,J). Here B = 46 > 26 and
38 > 25, so the instance was not ruled out by that condition;
excess 13 is a heuristic analogue of earlier runs, not evidence.
Soundness does not depend on it in either direction. Note PHASE0's
"margin 38, same as (4,9)": the margin matches but the threshold
differs (25 here vs 24 there), so the excess is 13, not 14 —
immaterial now that the instance is UNSAT with checked proofs.

Lower bound re-verified independently: chi2 =
`11122222222211222222222111` on [1,26] (colour-1 positions
1,2,3,13,14,24,25,26; colour-2 the other 18) has no colour-1 L(5)
and no colour-2 L(7) (DP sumset check, plus brute force over the
8 colour-1 values for L(5)). The band construction (bottom chi2,
middle [27,(u−1)·27−1] colour 3, top shifted chi2) was brute-checked
avoiding for u = 7..80 by DP over all three colours, and the general
proof re-derives cleanly for M = 27, k ∈ {5,7} ≤ u, u ≥ 7: colour 3
needs u−1 summands each ≥ 27, summing to ≥ 27(u−1), above the middle
block top 27(u−1)−1; ≥2 top summands overshoot 27u−2 by (u−2)·27+2
> 0; 0 top summands land in the bottom block (target colour excludes
the middle) giving a chi2 solution; exactly 1 top summand reduces
to z = y + Σv_j, an L(k) solution in chi2. Hence S(3;5,7,u) ≥ 27u−1
for all u ≥ 7.

What the symbolic UNSAT does and does not prove: UNSAT + checked
proof + audited-CNF binding ⇒ equality for u ≥ 47. The full family
(u ≥ 7) still needs finite u = 7..46 (40 cases, N = 27u−1 ≤ 1,241),
each with its own audited encoding and checked proof; state which
finite encoding each artefact uses and bind (s,t,u,N) and CNF hashes
per case.

## 2. Exact reachability pruning: equivalence

Definition (per c): Reach_c[0] = {(c,−c)};
Reach_c[j] = {x−(0,c)+y ∈ E : x ∈ Reach_c[j−1], y ∈ E}. Emit
Ptrans(c,j,x,y) only if x ∈ Reach_c[j−1]; emit Pforbid(c,j,x) only
if x ∈ Reach_c[j]; all other families unchanged. This is exactly
what `encoder_pruned.c` does (reach closure computed before emission;
the two `if(R(...))` guards are the only filters — no c-cap, no
a_y/a_f cap anywhere in the encoder).

Claim: pruned SAT ⇔ full SAT.

- Full SAT ⇒ pruned SAT: pruned clauses are a subset of full clauses.
- Pruned SAT ⇒ full SAT: take a pruned model; set every unreachable
  P_c[j][x] false, keep all other values. Every dropped clause has
  an unreachable P-variable as its negative antecedent literal
  (−P_c[j−1][x] in dropped Ptrans, −P_c[j][x] in dropped Pforbid),
  so every dropped clause is satisfied. Kept clauses are unaffected
  because an unreachable P-variable occurs in **no kept clause at
  all**: P0's consequent is the seed (reachable at j=0); a kept
  Ptrans has reachable antecedent by the emission condition and its
  consequent z = x−(0,c)+y ∈ E with x ∈ Reach_c[j−1] is in
  Reach_c[j] by definition; a kept Pforbid's antecedent is reachable
  by condition; no other family mentions P-variables. ∎

Reach is the full closure under the transition relation regardless
of colour values — a superset of anything the seed could force under
any colour assignment — so no colour-dependent reachability is being
assumed. Equivalence is stronger than needed for UNSAT soundness
(any clause subset is sound for UNSAT); its value is that the
instance solved is exactly the designed relaxation, so the margin
reasoning and any escalation logic are unchanged.

## 3. Small-case exact comparison (pruned vs full)

Method (own test, run in /tmp, light): `encoder_pruned.c` and
`audit_pruned.c` compiled fresh (`gcc -O2 -Wall -Wextra`, no
warnings). An independent Python re-implementation of the spec
(REDUCTION §2 families + §2-above reachability) generated the full
and expected-pruned clause sets under the frozen variable numbering.
Per case, checked: C-encoder output clause set **equals** the
independent pruned set exactly; header (vars, clauses) matches; no
duplicate clauses in C output or full set; pruned ⊆ full; every
unreachable P-var occurs in no pruned clause; every dropped clause
has an unreachable negative P antecedent; `audit_pruned.c` accepts
the C output with matching family counts. On the smallest cases a
home-grown DPLL solver (no external solver available on PATH)
compared full vs pruned verdicts, and every SAT pruned model was
extended with unreachable P := false and verified clause-by-clause
against the full formula.

Cases: 156 total. Grid (s,t) ∈ {(3,3),(3,4),(4,3),(3,5),(5,3),
(4,4),(4,5),(5,4),(5,7),(7,5)}, B ∈ {1,2,3,4,5}, J ∈ {0,1,2}
(includes B < M so CMAX = B, J = 0, s > t, and the swing's own
(s,t) = (5,7) and its swap), plus (5,7,6,2), (5,7,8,2), (5,7,10,1),
(3,3,8,2), (3,3,10,2), (4,4,8,2). Result: **0 failures** on every
exact-set/occurrence/audit check. DPLL verdicts agreed on all 24
cases small enough for it (all SAT; no small UNSAT case was within
the light-CPU cap, so UNSAT preservation rests on the §2 proof plus
the exact-set equality, which together are the stronger statement).
All 24 model extensions verified against the full formula. Every
case had unreachable P-vars, so the extension path was exercised
throughout.

## 4. `encoder_pruned.c` / `audit_pruned.c` vs spec; swing recount

Expression set: lex order a asc, b asc; keep iff ¬(a=0 ∧ b≤0) ∧
¬(a=M ∧ b≥0) — exactly E. `idxof` is the inverse map with bounds
checks. At swing parameters: 28·93 = 2,604 grid points − 94 excluded
= 2,510.

Variable numbering (injective, contiguous partition of 1..235,940):
col[e][i] = 1+3e+(i−1) ∈ [1, 7,530]; R blocks (colour 1 j=1..4,
colour 2 j=1..6, offset s−1 = 4) ∈ [7,531, 32,630]; P blocks
(c=1..27, j=0..2) ∈ [32,631, 235,940]. Full numbering, not compact
(see Verdict). One naming trap, verified harmless: `colid(int i,int
c)` computes 1+3i+(c−1) and every call site passes (expression,
colour). `rid`/`pid` offsets match the audit program's `decode`
exactly (also exercised by the 156 small cases, where audit family
counts matched the independent spec every time).

Families, emit loops vs spec (swing counts from an independent
boolean-grid recount — convolution for pair counts, shift-union
reachability, difference-count table for Ptrans — a separate
implementation from both C programs):

| family | spec shape | swing count |
|---|---|---:|
| exactly | per e: (c1∨c2∨c3), 3 pairwise ¬ | 10,040 = 4·2,510 |
| R1 | ¬col[e][i] ∨ R_i[1][e], i=1,2 | 5,020 = 2·2,510 |
| Rtrans | ¬R_i[j−1][e] ∨ ¬col[f][i] ∨ R_i[j][e+f], e+f∈E; 3+5=8 layers, pair2=2,360,746 | 18,885,968 |
| Rforbid | ¬R_i[k−1][e] ∨ ¬col[e][i] | 5,020 |
| P0 | ¬col[(0,c)][3] ∨ P_c[0][(c,−c)], c=1..27 | 27 |
| Ptrans (pruned) | ¬P_c[j−1][x] ∨ ¬col[y][3] ∨ P_c[j][x−(0,c)+y], x∈Reach_c[j−1] | 17,620,412 (j1 26,788 + j2 17,593,624) |
| Pforbid (pruned) | ¬P_c[j][x] ∨ ¬col[x][3], x∈Reach_c[j] | 59,548 (j0 27 + j1 26,788 + j2 32,733) |
| **total pruned** | | **36,586,035** |

Cross-checks: reachable P-vars 59,548 of 203,310 (= Pforbid pruned
count, as it must be); Ptrans j1 count = total |Reach[1]| = 26,788
(y ↦ seed−(0,c)+y is injective); unreachable P-vars 143,762. Full
(unpruned) total by the same recount: 143,840,601 (Ptrans full
124,731,216, Pforbid full 203,310), so pruning removed 107,254,566
clauses (74.6%). Every family count equals `audit_5_7_B46J2.log`
(read=expected, 0 duplicate hashes), and the CNF header read
directly is `p cnf 235940 36586035` — matches. The Kissat log shows
`s UNSATISFIABLE`, 44,725 conflicts; drat-trim and lrat-check logs
both show VERIFIED on a formula with 235,940 vars / 36,586,035
clauses. (Logs read, not rerun; see binding caveat.)

Reach computation in code: seed R(c,0,idxof(c,−c))=1, then closure
z = (ea[x]+ea[y], eb[x]+eb[y]−c) over x ∈ Reach[j−1], y ∈ E —
exactly the §2 definition, coefficient-wise. Seed indices are valid
because c ≤ min(B,M): (0,c) ∈ E needs c ≤ B, (c,−c) ∈ E needs
c ≤ M and −c ≥ −B. `audit_pruned.c` recomputes the same reachability
for its expected P counts and classifies each clause into one of
the seven shapes with the coefficient identities checked; its one
limitation is the P-set exactness point in the Verdict.

Counts formula in encoder: header clauses =
4|E| + 2|E| + ((s−2)+(t−2))·pair2 + 2|E| + CMAX + (counted pruned
Ptrans) + (counted pruned Pforbid), where the two P counts use loops
with conditions identical to the emit loops, and the program returns
nonzero if emitted ≠ header. So the header is correct by
construction even hypothetically if reachability were misdefined;
the independent recount and 156 exact clause-set comparisons are
what pin the definition itself. Vars formula 3|E| + ((s−1)+(t−1))|E|
+ CMAX(J+1)|E| matches the numbering partition above.

No duplicate or tautological clauses: within each family the
antecedent literals determine all parameters; across families the
auxiliary namespaces/arities differ; binary clauses pair variables
from disjoint namespaces (or distinct colours of one expression);
ternary clauses have distinct-layer auxiliaries plus a col literal.
Duplicates were also checked empirically in all 156 small cases and
by hash in the swing audit log. No symmetry breaking anywhere —
essential since colours are labelled (5≠7; at u=7 colours 2,3 would
share k but remain distinct, and the finite cases must keep them so).

Robustness notes (procedural, not soundness): no argument validation
(`atoi` on argv; domain s,t ≥ 3, B ≥ 1, J ≥ 0 assumed — the swing
invocation `5 7 46 2` is inside it); no overflow at swing parameters
(max var 235,940, counts in `long long`, reach index in `size_t`);
`fopen` failure is checked.

## Confidence

High on the mathematics and the encoder: the reduction was
re-derived at the exact parameters including tight corners, the
pruning equivalence has a complete occurrence-level proof plus 156
exact small-case comparisons with model extensions verified, chi2
and the band construction were independently checked, and the swing
clause counts were reproduced by an independent implementation and
match the CNF header and audit log family-by-family. Residual risk
is procedural, not mathematical: finite cases u = 7..46 not yet
audited here, and hash binding of encoder/CNF/proof (including the
P-set exactness strengthening noted in the Verdict) remains to be
closed by whoever packages the result. Subject to that binding, the
symbolic UNSAT soundly gives S(3;5,7,u) = 27u−1 for all u ≥ 47.
