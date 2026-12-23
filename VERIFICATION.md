# Verification — S(3;5,7,u) = 27u−1

Prepared with AI assistance. 2026-12-23. No prior claim found as of
2026-12-23; priority uncertain.

| Instance | Variables / clauses | Result | Solver |
|---|---|---|---|
| F(5,7,46,2) pruned | 235,940 / 36,586,035 | UNSAT, 282 s, 2,741 MB | Kissat |
| 40 finite cases u=7..46 | N=27u−1 each | all UNSAT | CaDiCaL |

- Symbolic: clause audit PASS (0 duplicates); DRAT drat-trim
  `s VERIFIED` (core 130,017 clauses, 24,267 lemmas, 0 RAT); LRAT
  lrat-check `c VERIFIED`. CNF sha256
  16ae79c79e50ff434aa85625b4f443ac1c56d421e3d98d379a13d010873e9fc2.
- Finite: every case clause-audited, CaDiCaL UNSAT, drat-trim
  VERIFIED, 0 CEGAR iterations (FINITE_LOWER.md).
- Lower bound: band colouring valid u=7..200 by three exact methods.
- Independent reduction+pruning audit: SOUND (PRUNING_AUDIT.md;
  156 small cases pruned-vs-full, 0 failures).
- Hashes: SHA256SUMS.txt (repo files), LARGE_ARTEFACTS.sha256.
