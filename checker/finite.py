#!/usr/bin/env python3
"""Direct finite-case encoder + CEGAR solver for S(3;s,t,u) at a given N.
Prepared with AI assistance. Written from the definitions only.

Encoding: variable v(n,c) = (n-1)*3 + c  (n in [1,N], c in {1,2,3}),
true iff n has colour c. Exactly-one-colour clauses per n.

Solution clauses: for a set D of values and colour c with equation L(k),
the clause  OR_{n in D} ~v(n,c)  is VALID (satisfied by every valid
colouring) iff D contains the value set of a monochromatic L(k) solution,
i.e. some element of D is a sum of k-1 elements of D (repetition allowed).
Soundness of an UNSAT result needs only that every clause in the CNF is
valid: UNSAT of a subset of valid clauses implies no valid colouring.
Completeness is never needed for UNSAT; a SAT result is accepted only
after the model colouring passes verify.py's exact check. This is why
seed + CEGAR is a sound decision procedure here:
  seed: all valid clauses with |D| <= 3 (enumerated exactly, see below),
  CEGAR: while SAT and model colouring has a monochromatic solution,
         add the (greedily minimised) distinct-value clause of a witness.
  Termination: finitely many distinct clauses; each iteration adds a
  clause falsified by the current model.

Seed enumeration (exact): in a solution the target exceeds every summand,
so D = (distinct summand values) + {target}.
  |D|=1: impossible for k>=3 ((k-1)a = a has no positive solution).
  |D|=2: one summand value a, D = {a, (k-1)a}.
  |D|=3: two summand values a<b with multiplicities i,j>=1, i+j=k-1,
         D = {a, b, i*a + j*b} (target automatically > b for k>=4).
  |D|=4 (optional seed4): a<b<c, multiplicities i,j,l>=1, i+j+l=k-1,
         D = {a, b, c, i*a + j*b + l*c}. Count explodes for small k,
         large N; generation is capped and reported, never silently cut.

No symmetry-breaking clauses are used anywhere.

Usage: finite.py S T U N [--seed4] [--timeout SEC] [--cnf OUT.cnf]
       [--colouring OUT.txt]
Requires PySAT (Cadical195) for the incremental CEGAR loop; the exported
final CNF is solver-independent and is re-checked externally with
CaDiCaL + drat-trim for certificate cells.
"""
import argparse
import json
import sys
import time

from verify import check_colouring, find_witness


def var(n, c):
    return (n - 1) * 3 + c


def seed_clauses(k, c, N, seed4=False, cap=8_000_000):
    """All valid |D|<=3 clauses for colour c / L(k); optionally |D|=4.
    Returns (clauses, counts dict). Raises RuntimeError if seed4 exceeds cap."""
    clauses = []
    counts = {"size2": 0, "size3": 0, "size4": 0}
    # |D|=2
    a = 1
    while (k - 1) * a <= N:
        clauses.append([-var(a, c), -var((k - 1) * a, c)])
        counts["size2"] += 1
        a += 1
    # |D|=3
    seen3 = set()
    for i in range(1, k - 1):
        j = k - 1 - i
        # i*a + j*b <= N, a < b  =>  b <= (N - i*a)/j and a < b
        a = 1
        while i * a + j * (a + 1) <= N:
            bmax = (N - i * a) // j
            for b in range(a + 1, bmax + 1):
                d = i * a + j * b
                key = (a, b, d)
                if key not in seen3:
                    seen3.add(key)
                    clauses.append([-var(a, c), -var(b, c), -var(d, c)])
                    counts["size3"] += 1
            a += 1
    if seed4 and k >= 5:  # need i+j+l=k-1 with each >=1 => k>=4; k=4: i=j=l=1
        seen4 = set()
        for i in range(1, k - 2):
            for j in range(1, k - 1 - i):
                l = k - 1 - i - j
                if l < 1:
                    continue
                a = 1
                while i * a + j * (a + 1) + l * (a + 2) <= N:
                    b = a + 1
                    while i * a + j * b + l * (b + 1) <= N:
                        cmax = (N - i * a - j * b) // l
                        for cc in range(b + 1, cmax + 1):
                            d = i * a + j * b + l * cc
                            if d == cc:
                                continue
                            key = tuple(sorted((a, b, cc, d)))
                            if len(set(key)) < 4 or key in seen4:
                                continue
                            seen4.add(key)
                            clauses.append([-var(x, c) for x in key])
                            counts["size4"] += 1
                            if counts["size4"] > cap:
                                raise RuntimeError(
                                    f"seed4 clause count exceeded cap {cap} "
                                    f"for k={k}, N={N}")
                        b += 1
                    a += 1
    elif seed4 and k == 4:
        # i=j=l=1: D={a,b,c,a+b+c}
        seen4 = set()
        a = 1
        while a + (a + 1) + (a + 2) <= N:
            b = a + 1
            while a + b + (b + 1) <= N:
                for cc in range(b + 1, N - a - b + 1):
                    key = (a, b, cc, a + b + cc)
                    if key not in seen4:
                        seen4.add(key)
                        clauses.append([-var(x, c) for x in key])
                        counts["size4"] += 1
                        if counts["size4"] > cap:
                            raise RuntimeError(
                                f"seed4 clause count exceeded cap {cap} "
                                f"for k={k}, N={N}")
                b += 1
            a += 1
    return clauses, counts


def minimise_witness(values, k, N):
    """Greedily shrink distinct-value set `values` (which contains an L(k)
    solution) to an inclusion-minimal such set."""
    D = sorted(set(values))
    changed = True
    while changed:
        changed = False
        for x in list(D):
            rest = [y for y in D if y != x]
            if rest and find_witness(rest, k, N) is not None:
                D = rest
                changed = True
    return D


def solve_finite(s, t, u, N, seed4=False, timeout=600.0, log=print):
    """Returns dict with result SAT/UNSAT/UNKNOWN, timings, final clauses,
    and colouring if SAT (verified)."""
    from pysat.solvers import Cadical195
    t_start = time.time()
    clauses = []
    # exactly-one colour
    for n in range(1, N + 1):
        clauses.append([var(n, 1), var(n, 2), var(n, 3)])
        clauses.append([-var(n, 1), -var(n, 2)])
        clauses.append([-var(n, 1), -var(n, 3)])
        clauses.append([-var(n, 2), -var(n, 3)])
    seed_counts = {}
    for c, k in ((1, s), (2, t), (3, u)):
        sc, counts = seed_clauses(k, c, N, seed4=seed4)
        clauses.extend(sc)
        seed_counts[c] = counts
    t_seed = time.time() - t_start
    log(f"  seed: {len(clauses)} clauses (exactly-one {4*N}, "
        f"per-colour {seed_counts}) in {t_seed:.2f}s")

    solver = Cadical195()
    for cl in clauses:
        solver.add_clause(cl)
    added = []
    iters = 0
    solve_time = 0.0
    result = "UNKNOWN"
    colouring = None
    while True:
        if time.time() - t_start > timeout:
            result = "UNKNOWN"
            break
        t0 = time.time()
        sat = solver.solve()
        solve_time += time.time() - t0
        if not sat:
            result = "UNSAT"
            break
        model = set(solver.get_model())
        col = [next(c for c in (1, 2, 3) if var(n, c) in model)
               for n in range(1, N + 1)]
        ok, _ = check_colouring(col, s, t, u)
        if ok:
            result = "SAT"
            colouring = col
            break
        iters += 1
        # one minimised witness clause per violated colour
        new_clauses = []
        for c, k in ((1, s), (2, t), (3, u)):
            values = [n for n in range(1, N + 1) if col[n - 1] == c]
            w = find_witness(values, k, N)
            if w is not None:
                D = minimise_witness(w + [sum(w)], k, N)
                new_clauses.append([-var(x, c) for x in D])
        assert new_clauses, "model invalid but no witness found"
        for cl in new_clauses:
            solver.add_clause(cl)
            added.append(cl)
        if iters % 200 == 0:
            log(f"  ... {iters} CEGAR iterations, {len(added)} clauses added, "
                f"{time.time()-t_start:.1f}s elapsed")
    solver.delete()
    return {
        "s": s, "t": t, "u": u, "N": N, "seed4": seed4,
        "result": result,
        "seed_clauses": len(clauses),
        "seed_counts": {str(c): v for c, v in seed_counts.items()},
        "cegar_iterations": iters,
        "cegar_clauses_added": len(added),
        "final_clauses": len(clauses) + len(added),
        "seed_seconds": round(t_seed, 3),
        "solve_seconds": round(solve_time, 3),
        "total_seconds": round(time.time() - t_start, 3),
        "colouring": colouring,
        "_clauses": clauses + added,
    }


def write_cnf(path, clauses, N, header):
    with open(path, "w") as f:
        for line in header:
            f.write(f"c {line}\n")
        f.write(f"p cnf {3*N} {len(clauses)}\n")
        for cl in clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("s", type=int); ap.add_argument("t", type=int)
    ap.add_argument("u", type=int); ap.add_argument("N", type=int)
    ap.add_argument("--seed4", action="store_true")
    ap.add_argument("--timeout", type=float, default=600.0)
    ap.add_argument("--cnf", default=None)
    ap.add_argument("--colouring", default=None)
    args = ap.parse_args()
    print(f"finite case (s,t,u)=({args.s},{args.t},{args.u}) N={args.N} "
          f"seed4={args.seed4}")
    res = solve_finite(args.s, args.t, args.u, args.N,
                       seed4=args.seed4, timeout=args.timeout)
    clauses = res.pop("_clauses")
    colouring = res.pop("colouring")
    print(json.dumps(res, indent=2))
    if args.cnf:
        write_cnf(args.cnf, clauses, args.N, [
            "Prepared with AI assistance.",
            f"Finite case S(3;{args.s},{args.t},{args.u}) at N={args.N}: "
            "exactly-one-colour + valid solution clauses (seed |D|<=3"
            + ("+|D|=4" if args.seed4 else "") + " + CEGAR witnesses).",
            "var(n,c) = (n-1)*3 + c. No symmetry-breaking clauses.",
            "UNSAT of this CNF implies no valid colouring, provided every",
            "clause is valid (checked by audit_cnf.py).",
        ])
        print(f"wrote {args.cnf}")
    if colouring is not None and args.colouring:
        with open(args.colouring, "w") as f:
            f.write(f"# Valid colouring of [1,{args.N}] for "
                    f"({args.s},{args.t},{args.u}), verified by verify.py.\n")
            f.write(" ".join(map(str, colouring)) + "\n")
        print(f"wrote {args.colouring}")
    sys.exit(0 if res["result"] in ("SAT", "UNSAT") else 3)
