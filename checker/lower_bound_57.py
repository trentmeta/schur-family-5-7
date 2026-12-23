#!/usr/bin/env python3
"""Lower-bound band colouring for S(3;5,7,u) >= 27u-1, u=7..200.
Prepared with AI assistance.

Construction (REDUCTION.md section 1 of schur-families-2026-12-22,
general M; here s=5, t=7, M = s*t-t-1 = 27): chi2 is a 2-colouring of
[1,M-1]=[1,26] with no colour-1 L(5) and no colour-2 L(7) solution,
read from ../colourings/chi2_5_7.txt. For u>=7 the colouring of [1,27u-2] is
  bottom [1,26]:            chi2(x)
  middle [27,(u-1)*27-1]:   colour 3
  top [(u-1)*27,27u-2]: chi2(x-(u-1)*27+1)
A valid colouring of [1,27u-2] gives S(3;5,7,u) >= 27u-1. The general
proof for all u>=7 is REDUCTION.md section 1 (it uses only M, s, t<=u
and chi2's two properties); this script is the finite spot-check of
the construction for u=7..200 plus chi2 itself, with two independent
exact methods written here (not imported from yesterday's verify.py):

  method A: bitset DP for the (k-1)-fold sumset of each colour class.
  method B: interval-union DP (sumset kept as merged intervals; a plain
            set-convolution DP is used for chi2 only, where it is small,
            since the colour-3 class is a long interval at large u).
Both must agree: no colour-1 L(5), no colour-2 L(7), no colour-3 L(u).
chi2 is additionally brute-forced over all summand tuples.
The band colourings are also cross-checked against yesterday's
verify.py check_colouring as a third implementation.

Note: yesterday's checker/lower_bound.py analytic chi2 formula is for
(4,8)/(5,6) and does NOT reproduce chi2_5_7.txt; it is not used here.
"""
import itertools
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CHI2_PATH = os.path.join(HERE, "..", "colourings", "chi2_5_7.txt")
M = 27


def load_chi2():
    with open(CHI2_PATH) as f:
        s = "".join(f.read().split())
    assert len(s) == M - 1 and set(s) <= {"1", "2"}, (len(s), s)
    return [int(ch) for ch in s]  # chi2[x-1] for x in [1,26]


def band_colouring(chi2, u):
    N = M * u - 2
    col = [0] * N
    for x in range(1, N + 1):
        if x < M:
            col[x - 1] = chi2[x - 1]
        elif x <= (u - 1) * M - 1:
            col[x - 1] = 3
        else:
            col[x - 1] = chi2[x - (u - 1) * M]  # offset 1..26 -> idx 0..25
    assert all(c in (1, 2, 3) for c in col)
    return col


def has_solution_bitset(values, k, N):
    """True iff some element of values is a sum of k-1 elements of values
    (repetition allowed). Bitset DP over fold counts, capped at N."""
    mask = (1 << (N + 1)) - 1
    cur = 1  # sums of 0 elements
    for _ in range(k - 1):
        nxt = 0
        for a in values:
            nxt |= cur << a
        cur = nxt & mask
        if cur == 0:
            return False
    return any((cur >> a) & 1 for a in values)


def has_solution_setdp(values, k, N):
    """Same question, explicit set convolution."""
    cur = {0}
    vals = list(values)
    for _ in range(k - 1):
        cur = {s + a for s in cur for a in vals if s + a <= N}
        if not cur:
            return False
    return any(a in cur for a in vals)


def has_solution_intervals(values, k, N):
    """Same question, sumset represented as a union of merged intervals."""
    cur = [(0, 0)]  # sums of 0 elements
    for _ in range(k - 1):
        shifted = sorted((lo + a, min(hi + a, N))
                         for lo, hi in cur for a in values if lo + a <= N)
        if not shifted:
            return False
        merged = [list(shifted[0])]
        for lo, hi in shifted[1:]:
            if lo <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        cur = [(lo, hi) for lo, hi in merged]
    return any(lo <= a <= hi for a in values for lo, hi in cur)


def valid(col, u, method):
    N = len(col)
    for colour, k in ((1, 5), (2, 7), (3, u)):
        values = [x for x in range(1, N + 1) if col[x - 1] == colour]
        if method(values, k, N):
            return False
    return True


if __name__ == "__main__":
    chi2 = load_chi2()
    print(f"chi2 ({CHI2_PATH}): {''.join(map(str, chi2))}")
    print(f"chi2 counts: colour1={chi2.count(1)}, colour2={chi2.count(2)}")

    # chi2 itself: bitset, set-DP, and brute force over summand tuples.
    for colour, k in ((1, 5), (2, 7)):
        values = [x for x in range(1, M) if chi2[x - 1] == colour]
        assert not has_solution_bitset(values, k, M - 1), (colour, k)
        assert not has_solution_setdp(values, k, M - 1), (colour, k)
        brute = any(sum(tup) in values
                    for tup in itertools.combinations_with_replacement(
                        values, k - 1))
        assert not brute, (colour, k)
        print(f"chi2: no colour-{colour} L({k}) solution "
              f"(bitset + set-DP + brute force over "
              f"{len(values)} values)")

    # Third implementation: yesterday's verify.py.
    sys.path.insert(0, HERE)
    from verify import check_colouring

    t0 = time.time()
    rows = []
    for u in range(7, 201):
        col = band_colouring(chi2, u)
        assert len(col) == 27 * u - 2
        a = valid(col, u, has_solution_bitset)
        b = valid(col, u, has_solution_intervals)
        c, wit = check_colouring(col, 5, 7, u)
        assert a and b and c, (u, a, b, c, wit)
        rows.append({"u": u, "N": len(col), "valid": True,
                     "counts": {str(i): col.count(i) for i in (1, 2, 3)}})
    dt = time.time() - t0
    print(f"band colouring of [1,27u-2] VALID for all u=7..200 "
          f"(194 cases, N up to {27*200-2}), three exact methods agree, "
          f"{dt:.2f}s")
    for u in (7, 46, 47, 200):
        r = rows[u - 7]
        print(f"  u={u}: N={r['N']} counts={r['counts']}")
    out = {"chi2": "".join(map(str, chi2)), "M": M,
           "construction": "bottom chi2 / middle colour 3 / top chi2 copy",
           "u_range": [7, 200], "all_valid": True,
           "methods": ["bitset DP (this file)", "interval-union DP (this file)",
                       "verify.py check_colouring (2026-12-22 checker)"],
           "seconds": round(dt, 3), "cases": rows}
    with open(os.path.join(HERE, "lower_bound_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("wrote lower_bound_results.json")
    print("=> S(3;5,7,u) >= 27u-1 spot-verified u=7..200; "
          "all u>=7 by REDUCTION.md section 1 proof + chi2 above.")
