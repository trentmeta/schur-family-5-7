# Definitions — Ahmed–Schaal family (5,7)

Prepared with AI assistance. Date: 2026-12-23. No prior claim found
as of 2026-12-23; priority uncertain, no novelty or "first" claim.

- L(k): x1 + … + x_{k−1} = x_k, positive integers, repetition allowed.
- S(3;s,t,u): least N such that every 3-colouring of [1,N] contains a
  colour-1 L(s), colour-2 L(t), or colour-3 L(u) solution, colours
  labelled. Here (s,t) = (5,7), u ≥ 7, M = st−t−1 = 27.
- Claim: S(3;5,7,u) = 27u−1 for all u ≥ 7. Cells with u < 7 are a
  different labelled problem and are not claimed.
- Encoding design source: jerryj6/book-ramsey-schur symbolic design,
  read directly; no code copied. Pruning is exact reachability
  pruning, proved in PRUNING_AUDIT.md.
