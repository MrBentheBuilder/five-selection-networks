"""Independent binary verification of the proposed 69-gate 26-input witness."""
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from math import comb
import re

if not __debug__:
    raise RuntimeError("Assertions required; do not run with -O")
HERE = Path(__file__).resolve().parent
N = 26
CHOSEN = frozenset([4, 5, 6, 7, 8])
OUTSIDE = frozenset(range(N)) - CHOSEN

def read(path, count):
    data = (HERE/path).read_bytes()
    print(path, 'sha256', sha256(data).hexdigest())
    gates = []
    for token in data.decode("ascii").split():
        assert re.fullmatch(r'[0-9]+:[0-9]+', token)
        a,b = map(int,token.split(':'))
        assert a != b and 0 <= a < N and 0 <= b < N
        gates.append((a,b))
    assert len(gates)==count
    print(len(gates),'gates')
    return gates

def evaluate(g, v):
    for a,b in g:
        v[a],v[b] = v[a] & v[b], v[a] | v[b]
    # A violation is an outside 1 and a chosen 0 on the same input.
    minimum = v[4]
    for i in CHOSEN:
        minimum &= v[i]
    maximum = 0
    for i in OUTSIDE:
        maximum |= v[i]
    return maximum & ~minimum

def all_inputs(g):
    # At bit r of a Python integer, wire i initially stores bit i of input word r.
    # High bits are fixed in one block, the low 20 bits vary.
    m = 20
    width = 1 << m
    ones = (1 << width) - 1
    base = []
    for i in range(m):
        run = 1 << i
        # Build by doubling the period
        row = ((1 << run)-1) << run
        period = 2*run
        while period < width:
            row |= row << period
            period *= 2
        assert row.bit_count() == width//2
        base.append(row)
    failures = []
    checked = 0
    for block in range(1 << (N-m)):
        x = base + [ones if block & (1 << j) else 0 for j in range(N-m)]
        bad = evaluate(g, x)
        checked += width
        assert bad.bit_count() < 100
        while bad:
            r = (bad & -bad).bit_length()-1
            failures.append((block<<m)+r)
            bad ^= 1 << r
    assert checked == 67108864
    print(checked, "binary inputs, errors",failures)
    return failures

def scalar(g, case):
    v = list(case)
    for a,b in g:
        v[a],v[b] = sorted((v[a],v[b]))
    return min(v[i] for i in CHOSEN) >= max(v[i] for i in OUTSIDE)

def attack(g):
    n = comb(N,5)
    assert n==65780
    rows = [bytearray((n+7)//8) for _ in range(N)]
    words = []
    for k,case in enumerate(combinations(range(N),5)):
        for i in case:
            rows[i][k>>3] |= 1 << (k & 7)
        words.append([int(i in case) for i in range(N)])
    x = [int.from_bytes(row,'little') for row in rows]
    assert len(words)==n
    assert evaluate(g,x.copy())==0
    assert all(scalar(g,w) for w in words)
    print(n,'weight-five scalar checks passed')
    for kind in ['delete','reverse']:
        counts = []
        for idx,(a,b) in enumerate(g):
            h = g[:idx]+([] if kind=='delete' else [(b,a)])+g[idx+1:]
            bad = evaluate(h,x.copy())
            counts.append(bad.bit_count())
            if bad:
                case = words[bad.bit_length()-1]
                assert not scalar(h,case)
        print(kind,"mutants failing",sum(c>0 for c in counts),'of',len(g),
              "min and max number of errors",min(counts),max(counts))
        if kind=='delete':
            assert all(counts)

if __name__ == "__main__":
    g = read("networks/n26.txt",69)
    assert all_inputs(g)==[]
    attack(g)
    print("All mutation checks passed.")
