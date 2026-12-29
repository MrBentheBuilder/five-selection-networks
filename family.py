"""Build a five-selector with designated positions 4..8. Python 3.10 or later."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
widths=(26,48,92,180,356,708)

def read(m):
    path=here/'networks'/f'n{m}.txt'
    g=[tuple(map(int,s.split(':'))) for s in path.read_text().split()]
    assert len(g)==3*m-9+widths.index(m)
    return g

def short(n):
    if n==26:return read(26)
    j=next(i for i,m in enumerate(widths) if n<=m)
    m=widths[j]
    if n==m:return read(m)
    k=widths[j-1]
    r=m-k+1
    h=read(m)
    out=h[:n-k+1]
    live={a:a for a,b in out}
    loss={}
    for a,b in h[r:2*r-1]:
        u=live.pop(a,None)
        v=live.pop(b,None)
        if u is not None and v is not None:
            loss[a]=u
            out.append((u,v))
            live[b]=v
        elif u is not None or v is not None:live[b]=u if v is None else v
    assert live=={0:0}
    for a,b in h[2*r-1:]:
        if a<k:out.append((a,b))
        elif a in loss:out.append((loss.pop(a),b))
    assert not loss and len(out)==3*n-9+j
    return out

def seed():
    M=widths[-1]
    k=widths[-2]
    r=M-k+1
    g=read(M)
    a,b=g[r]
    partner=dict(g[:r])
    q=partner[a]
    assert a>=k and [p for p in g if a in p][:2]==[(a,q),(a,b)]
    assert len([p for p in g if a in p])==3
    assert sum(1 for i,j in g if i==a)==3
    front=(b,partner[b])
    h=[front]+[p for p in g if a not in p and p!=front]
    def fix(i):return a if i==M-1 else i
    out=[(fix(i),fix(j)) for i,j in h]
    assert len(out)==len(g)-3 and q not in out[0]
    return M-1,q,out

def build(n):
    if n<12:raise ValueError('This family starts at width 12')
    if n<26:return [p for p in read(26) if max(p)<n]
    if n<=widths[-1]:return short(n)
    m,q,base=seed()
    first=base[0]
    layers=[]
    while True:
        stop=n<=2*m-4
        target=n if stop else 2*m-5
        r=target-m+1
        eligible=[i for i in range(m) if i not in first and i!=q]
        assert 2<=r<=len(eligible)
        pairs=list(zip([q,*range(m,target)],eligible))
        layers.append(pairs)
        if stop:break
        first=pairs[0]
        q=eligible[-1]
        m=target
    g=[]
    losses=[]
    for pairs in reversed(layers):
        q=pairs[0][0]
        g+=pairs
        g.extend((x,q) for x in losses)
        losses=[x for x,y in pairs[1:]]
        g.extend((x,q) for x in losses)
    g.append(base[0])
    g.extend((x,base[0][0]) for x in losses)
    g+=base[1:]
    assert len(g)==3*n-9+len(widths)-1+len(layers)
    return g

if __name__=='__main__':
    n=int(sys.argv[1])
    g=build(n)
    print(' '.join(f'{a}:{b}' for a,b in g))
    print(n,len(g),file=sys.stderr)
