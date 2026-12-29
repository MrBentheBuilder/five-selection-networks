"""Reproduce the printed tests, smaller witnesses and optional independent checks."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from itertools import combinations
from math import comb
from random import Random

from family import build, read, seed, widths

if not __debug__:
    raise RuntimeError("Python assertions must be enabled")
ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
T = set(range(4,9))

def read_net(n):
    data = Path(f"networks/n{n}.txt").read_text(encoding="ascii")
    assert all(re.fullmatch("[0-9]+:[0-9]+", p) for p in data.split())
    g = [tuple(map(int, p.split(":"))) for p in data.split()]
    assert all(a!=b and 0<=a<n and 0<=b<n for a,b in g)
    return g

def check(g, row):
    s = set(row)
    for a,b in g:
        if a in s and b not in s:
            s.remove(a)
            s.add(b)
    if s != T:
        raise AssertionError((row,s))

def bounds(n):
    d = 0
    while 3*(1<<d)<n+2:
        d += 1
    if n<=708:
        j = 0
        while n>4+22*(1<<j):
            j += 1
        c = 3*n-9+j
    else:
        j = 1
        while n>6+702*(1<<j):
            j += 1
        c = 3*n-4+j
    return 3*n-13+d,c

def printed():
    src = Path('Five.tex').read_text(encoding='utf-8')
    blocks = re.findall(r'\\begin\{verbatim\}(.*?)\\end\{verbatim\}',src,re.S)
    assert len(blocks)==2
    for n,block in zip((26,48),blocks):
        assert block.split()==Path(f'networks/n{n}.txt').read_text().split()
    print("Printed lists match")

def main():
    if Path('SHA256SUMS').exists():
        for row in Path('SHA256SUMS').read_text(encoding='utf-8').splitlines():
            h,f = row.split('  ',1)
            assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
        print("Manifest OK")
    printed()
    for n in [*range(12,27),47,48]:
        g = build(n)
        assert len(g)==bounds(n)[1]
        if n in (23,24,25,26,47,48):
            assert len(g)==bounds(n)[0]
        if n>=26:
            assert g==read_net(n)
        for row in combinations(range(n),5):
            check(g,row)
        print(n,len(g),comb(n,5),"five-sets passed",flush=True)
    for m in widths:
        assert build(m)==read_net(m)
    for m,a,b,q in [(48,26,0,2),(708,541,364,188)]:
        h=read(m)
        r=m-widths[widths.index(m)-1]+1
        assert h[r]==(a,b) and dict(h[:r])[a]==q
        assert len(set(i for gate in h[:r] for i in gate))==2*r
        ops=[p for p in h if a in p]
        assert len(ops)==3 and all(i==a for i,j in ops)
        print(m,'anchor contacts',ops)
    # In the 48-wire circuit, pruning leaf 26 leaves a selector with anchor 2.
    def rename(i):
        return 26 if i==47 else i
    alt=[(rename(a),rename(b)) for a,b in read_net(48) if 26 not in (a,b)]
    assert alt[0]==(0,1) and len(alt)==133
    for row in combinations(range(47),5):
        check(alt,row)
    total=0
    suffix=alt[1:]
    for rem in combinations([i for i in range(47) if i!=2],3):
        if 0 in rem and 1 in rem:
            continue
        state={2,*rem}
        if 0 in state:
            state.remove(0)
            state.add(1)
        assert 0 not in state
        state.add(0)
        check(suffix,state)
        total+=1
    assert total==15136
    print("Alternate 47-wire selector and 15136 anchor insertions OK")
    m,q,g=seed()
    assert (m,q,g[0],len(g))==(707,188,(364,10),2117)
    rnd=Random(526)
    more={709,710}
    for j in range(1,5):
        b=6+702*2**j
        more.update([b-1,b,b+1])
    for n in [*range(27,709),*sorted(more)]:
        g=build(n)
        lo,hi=bounds(n)
        assert lo<=len(g)==hi<=lo+2
        assert all(a!=b and 0<=a<n and 0<=b<n for a,b in g)
        for _ in range(12):
            check(g,rnd.sample(range(n),5))
    print("Generator size, endpoints and sampled five-sets OK")
    if '--full' in sys.argv:
        subprocess.run([sys.executable,'-B','binary.py'],check=True)
        with tempfile.TemporaryDirectory() as tmp:
            for name,args in [('project',['networks/n26.txt']),('audit','47 48 92 180 356 708'.split()),('direct',[])]:
                file=Path(tmp).resolve()/(name+('.exe' if os.name=='nt' else ''))
                subprocess.run(['rustc','--edition=2021','-C','overflow-checks=yes','-O',name+'.rs','-o',file],check=True)
                subprocess.run([file,*args],check=True)
    print("PASS")

if __name__=='__main__':
    main()
