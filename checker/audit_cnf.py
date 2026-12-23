#!/usr/bin/env python3
"""Clause-validity auditor for finite-case CNFs from finite.py.
Prepared with AI assistance.

Every clause must be one of:
  (a) exactly-one-colour shape for some n:
      [v(n,1),v(n,2),v(n,3)] or [-v(n,c),-v(n,c')] with c<c';
  (b) a valid solution clause: all literals negative, same colour c,
      distinct values D, and D contains an L(k) solution for colour c's
      k (checked by exact bitset DP: some element of D is a sum of k-1
      elements of D).
Anything else fails the audit. Together with UNSAT (solver + DRAT check)
this proves no valid colouring exists: a valid colouring would satisfy
every exactly-one clause and every valid solution clause.

Usage: audit_cnf.py S T U FILE.cnf
"""
import sys

from verify import find_witness


def audit(s, t, u, path):
    ks = {1: s, 2: t, 3: u}
    nvars = None
    nclauses_declared = None
    clauses = []
    cur = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                parts = line.split()
                assert parts[1] == "cnf", line
                nvars, nclauses_declared = int(parts[2]), int(parts[3])
                continue
            for tok in line.split():
                x = int(tok)
                if x == 0:
                    clauses.append(cur)
                    cur = []
                else:
                    cur.append(x)
    assert not cur, "unterminated clause"
    assert nvars is not None and nvars % 3 == 0
    N = nvars // 3
    assert len(clauses) == nclauses_declared, (len(clauses), nclauses_declared)
    kinds = {"exactly_one": 0, "solution": 0}
    sizes = {}
    for cl in clauses:
        assert cl, "empty clause"
        assert len(set(cl)) == len(cl), f"duplicate literal {cl}"
        assert all(1 <= abs(x) <= nvars for x in cl), cl
        decoded = [((abs(x) - 1) // 3 + 1, (abs(x) - 1) % 3 + 1, x > 0)
                   for x in cl]  # (n, c, positive)
        if all(pos for _, _, pos in decoded):
            ns = {n for n, _, _ in decoded}
            cs = sorted(c for _, c, _ in decoded)
            assert len(cl) == 3 and len(ns) == 1 and cs == [1, 2, 3], cl
            kinds["exactly_one"] += 1
        elif len(cl) == 2 and all(not pos for _, _, pos in decoded) \
                and decoded[0][0] == decoded[1][0] \
                and decoded[0][1] != decoded[1][1]:
            kinds["exactly_one"] += 1
        else:
            assert all(not pos for _, _, pos in decoded), \
                f"mixed-sign clause not of exactly-one shape: {cl}"
            cs = {c for _, c, _ in decoded}
            assert len(cs) == 1, f"solution clause mixes colours: {cl}"
            c = cs.pop()
            D = sorted(n for n, _, _ in decoded)
            assert len(set(D)) == len(D), cl
            w = find_witness(D, ks[c], N)
            assert w is not None, \
                f"INVALID solution clause (no L({ks[c]}) solution in {D}): {cl}"
            kinds["solution"] += 1
            sizes[len(D)] = sizes.get(len(D), 0) + 1
    print(f"AUDIT PASS {path}: N={N}, {len(clauses)} clauses "
          f"({kinds}), solution-clause sizes {dict(sorted(sizes.items()))}")
    return True


if __name__ == "__main__":
    s, t, u = (int(x) for x in sys.argv[1:4])
    audit(s, t, u, sys.argv[4])
