#!/usr/bin/env python3
"""Independent verifier for generalized Schur colourings. Prepared with AI assistance.

Definitions (from DEFINITIONS.md of the earlier cell, restated):
  L(k): x_1 + ... + x_{k-1} = x_k, positive integers, repetition allowed.
  S(3;s,t,u): least N such that every 3-colouring of [1,N] contains a
  monochromatic L(s) in colour 1, L(t) in colour 2, or L(u) in colour 3.

A colouring is a list `col` with col[n-1] in {1,2,3} for n = 1..N.

Exact check, method A (bitset DP): for colour c with value set A and
equation L(k), compute the set of sums of exactly j elements of A
(repetition allowed) for j = 1..k-1 as a Python-int bitset, capped at N.
A monochromatic solution exists iff some a in A is a sum of k-1 elements
of A. This is exact: the DP enumerates the (k-1)-fold sumset, no sampling.
Witnesses are reconstructed by backtracking through the stored bitsets.

Exact check, method B (brute force, small N only): enumerate all
nondecreasing summand tuples (x_1<=...<=x_{k-1}) with sum <= N and test
whether all summands and the sum share the required colour. Used only to
cross-validate method A on small/random instances.

CLI:
  verify.py S T U FILE     FILE: whitespace-separated colours for 1..N
                           ('#' comment lines ignored). Exit 0 iff valid.
  verify.py --selftest     cross-validate A vs B + known colourings.
"""
import itertools
import random
import sys


def find_witness(values, k, N):
    """values: sorted list A (subset of [1,N]). Return list of k-1 summands
    from A summing to an element of A, or None. Exact bitset DP."""
    if k < 2 or not values:
        return None
    mask = (1 << (N + 1)) - 1
    # layers[j] = bitset of sums of exactly j elements of A (bit s set iff s
    # is such a sum), capped at N.
    layers = [1]  # j=0: sum 0
    cur = 1
    for _ in range(k - 1):
        nxt = 0
        for a in values:
            nxt |= cur << a
        cur = nxt & mask
        layers.append(cur)
        if cur == 0:
            return None
    target = None
    for a in values:
        if (cur >> a) & 1:
            target = a
            break
    if target is None:
        return None
    # Backtrack: peel off one summand at a time.
    summands = []
    s = target
    for j in range(k - 1, 0, -1):
        prev = layers[j - 1]
        for a in values:
            if a <= s and (prev >> (s - a)) & 1:
                summands.append(a)
                s -= a
                break
        else:  # pragma: no cover - cannot happen if DP is correct
            raise AssertionError("witness backtrack failed")
    assert s == 0 and sum(summands) == target
    return summands  # length k-1, sums to target which is in A


def check_colouring(col, s, t, u):
    """Return (True, None) if valid, else (False, (colour, k, summands, target))."""
    N = len(col)
    assert all(c in (1, 2, 3) for c in col), "colours must be in {1,2,3}"
    for colour, k in ((1, s), (2, t), (3, u)):
        values = [n for n in range(1, N + 1) if col[n - 1] == colour]
        w = find_witness(values, k, N)
        if w is not None:
            return False, (colour, k, sorted(w), sum(w))
    return True, None


def brute_force_valid(col, s, t, u):
    """Method B: direct tuple enumeration. Only sane for small N, k."""
    N = len(col)
    for colour, k in ((1, s), (2, t), (3, u)):
        # nondecreasing summand tuples; every solution has a sorted form
        for tup in itertools.combinations_with_replacement(range(1, N + 1), k - 1):
            tot = sum(tup)
            if tot > N:
                continue
            if col[tot - 1] == colour and all(col[x - 1] == colour for x in tup):
                return False
    return True


def read_colouring(path):
    col = []
    with open(path) as f:
        for line in f:
            line = line.split("#")[0]
            col.extend(int(x) for x in line.split())
    return col


def selftest():
    rng = random.Random(20261222)
    trials = 0
    # A vs B on random small colourings, several (s,t,u)
    for (s, t, u) in [(3, 3, 3), (3, 4, 5), (4, 4, 4), (4, 5, 6), (5, 5, 7), (4, 8, 8)]:
        for _ in range(60):
            N = rng.randint(5, 40)
            col = [rng.randint(1, 3) for _ in range(N)]
            a, _ = check_colouring(col, s, t, u)
            b = brute_force_valid(col, s, t, u)
            assert a == b, (s, t, u, col, a, b)
            trials += 1
    print(f"A-vs-B random cross-validation: {trials} colourings, all agree")
    # Trivial positives/negatives
    ok, wit = check_colouring([3] * 20, 4, 8, 8)  # 7 summands of >=1 sum>=7, colour3 all: 1*7=7 in set
    assert not ok and wit[0] == 3, wit
    ok, _ = check_colouring([1, 2, 3], 4, 8, 8)
    assert ok
    # Witness sanity: reported witness really is monochromatic
    for _ in range(200):
        N = rng.randint(10, 60)
        col = [rng.randint(1, 3) for _ in range(N)]
        ok, wit = check_colouring(col, 4, 5, 6)
        if not ok:
            colour, k, summands, target = wit
            assert len(summands) == k - 1 and sum(summands) == target
            assert all(col[x - 1] == colour for x in summands) and col[target - 1] == colour
    print("witness sanity: ok")
    print("SELFTEST PASS")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        selftest()
    elif len(sys.argv) == 5:
        s, t, u = (int(x) for x in sys.argv[1:4])
        col = read_colouring(sys.argv[4])
        ok, wit = check_colouring(col, s, t, u)
        if ok:
            counts = {c: col.count(c) for c in (1, 2, 3)}
            print(f"VALID colouring of [1,{len(col)}] for (s,t,u)=({s},{t},{u}); counts {counts}")
            sys.exit(0)
        colour, k, summands, target = wit
        print(f"INVALID: colour {colour} L({k}) solution "
              f"{'+'.join(map(str, summands))}={target}")
        sys.exit(1)
    else:
        print(__doc__)
        sys.exit(2)
