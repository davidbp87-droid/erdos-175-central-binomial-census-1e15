#!/usr/bin/env python3
"""Adversarial checks for the Erdos 175 f(n) census to 10^15.

Independent of both C/C++ programs in method where practical:
 * v_p(C(2n,n)) via the Legendre digit-sum formula
   (2*s_p(n) - s_p(2n)) / (p-1), a third formula (census: Kummer carries;
   verify2: Legendre floor sums);
 * direct factorisation of the exact integer C(2n,n) for 5 <= n <= 300;
 * every row of f_le_5_1e15.txt re-derived exactly (witness prime for
   f > popcount(n), and no prime with v_p >= f+1; the latter only needs
   p^(f+1) <= 2n, since v_p >= t implies p^t <= 2n);
 * counts / largest / dyadic-block minima / ratio minimum consistency;
 * negative controls: mutated data must be rejected.
"""
import math, sys
from collections import Counter

N = 10**15
EXPECTED_COUNTS = {1:0, 2:31, 3:212, 4:1996, 5:16732, 6:175302}
EXPECTED_LARGEST = {2:1056, 3:540928, 4:1090519552, 5:831076204544, 6:633868654739520}
F6_WITNESSES = {40:1099513725440,41:2302102470784,42:4398047563906,43:8873402433537,
                44:23089760960520,45:39857565073410,46:70368752762896,47:145205328085056,
                48:281681270407170,49:564599220879456}
def block_min_expected(k):
    if k<=10: return 2
    if k<=19: return 3
    if k<=30: return 4
    if k<=39: return 5
    return 6

def primes_upto(lim):
    comp=bytearray(lim+1); ps=[]
    for i in range(2,lim+1):
        if not comp[i]:
            ps.append(i)
            if i*i<=lim:
                step=i; start=i*i
                comp[start:lim+1:step]=b'\x01'*(((lim-start)//step)+1)
    return ps
PRIMES=primes_upto(200000)
ODD_PRIMES=[p for p in PRIMES if p>2]

def digit_sum(n,p):
    s=0
    while n: s+=n%p; n//=p
    return s
def vp(n,p):
    return (2*digit_sum(n,p)-digit_sum(2*n,p))//(p-1)
def exists_vp_ge(n,t):
    for p in ODD_PRIMES:
        if p**t>2*n: break
        if vp(n,p)>=t: return p
    return None
def exact_f_claimed(n,f):
    """Check f(n)==f exactly, given f<=6 (uses v_p>=t => p^t<=2n)."""
    b=bin(n).count('1')
    if f<b: return False
    if f>b and exists_vp_ge(n,f) is None: return False
    if exists_vp_ge(n,f+1) is not None: return False
    return True

def validate_rows(rows):
    assert rows==sorted(rows), "rows not sorted"
    assert len({n for n,f in rows})==len(rows), "duplicate n"
    assert all(5<=n<=N and 1<=f<=5 for n,f in rows), "row out of range"
    counts=Counter(f for n,f in rows)
    for f in range(1,6):
        assert counts.get(f,0)==EXPECTED_COUNTS[f], f"count f={f}: {counts.get(f,0)}"
        if EXPECTED_COUNTS[f]:
            assert max(n for n,g in rows if g==f)==EXPECTED_LARGEST[f], f"largest f={f}"
    for n,f in rows:
        assert exact_f_claimed(n,f), f"exact f check failed n={n} f={f}"
    # dyadic block minima for blocks 2..39 from the complete f<=5 list
    for k in range(2,40):
        lo,hi=1<<k,min((1<<(k+1))-1,N)
        inblock=[f for n,f in rows if lo<=n<=hi]
        assert inblock and min(inblock)==block_min_expected(k), f"block 2^{k} min"
    return True

def main():
    path=sys.argv[1] if len(sys.argv)>1 else 'f_le_5_1e15.txt'
    rows=[tuple(map(int,line.split())) for line in open(path) if line.strip()]
    validate_rows(rows)
    print(f"rows OK: {len(rows)} rows, counts/largest/exact-f/block-minima(2..39) verified")

    # f=6 block witnesses for blocks 40..49 (min is 6: no f<=5 row there,
    # checked above by absence in rows for k>=40, plus exact f=6 witness)
    assert not any(n>=(1<<40) for n,f in rows), "unexpected f<=5 row in block >=40"
    for k,w in F6_WITNESSES.items():
        assert (1<<k)<=w<=min((1<<(k+1))-1,N), f"witness block {k}"
        assert exact_f_claimed(w,6), f"f6 witness {w}"
    print("f=6 dyadic witnesses blocks 40..49 OK; block minima 6 there")

    # ratio minimum: exact integer comparison over f<=5 list + f=6 largest;
    # any other n<=N has f>=7 (complete f<=6 census) or f=6 with n<=largest,
    # and f>=7 gives ratio >= 7/ln(10^15) > 0.2026 > claimed minimum.
    cand=rows+[(EXPECTED_LARGEST[6],6)]
    bestn,bestf=cand[0]
    for n,f in cand[1:]:
        if bestn**f < n**bestf:  # f/ln n < bestf/ln bestn
            bestn,bestf=n,f
    assert (bestn,bestf)==(633868654739520,6), (bestn,bestf)
    assert 7/math.log(N) > 6/math.log(bestn)
    print(f"ratio minimum OK: {bestf}/ln({bestn}) = {bestf/math.log(bestn):.12f}; "
          f"f>=7 bound 7/ln(10^15)={7/math.log(N):.6f}")

    # direct definition: factor C(2n,n) exactly for 5<=n<=300
    small_primes=primes_upto(600)
    for n in range(5,301):
        c=math.comb(2*n,n); m=c; f_direct=0
        for p in small_primes:
            if p>2*n: break
            e=0
            while m%p==0: m//=p; e+=1
            f_direct=max(f_direct,e)
        assert m==1
        f_formula=max(vp(n,p) for p in small_primes if p<=2*n)
        assert f_direct==f_formula, (n,f_direct,f_formula)
    print("direct comb factorisation 5<=n<=300 agrees with digit-sum v_p")

    # negative controls: each mutation must be rejected
    def rejected(mut,label):
        try:
            validate_rows(mut)
        except AssertionError:
            print(f"negative control rejected: {label}"); return
        raise SystemExit(f"NEGATIVE CONTROL NOT REJECTED: {label}")
    mut=list(rows); mut[100]=(mut[100][0],mut[100][1]+1 if mut[100][1]<5 else 4)
    rejected(sorted(mut),"one f value altered")
    rejected(sorted(rows+[rows[0]]),"duplicate row")
    rejected([r for r in rows if r[0]!=EXPECTED_LARGEST[5]],"largest f=5 row dropped")
    rejected(sorted(rows+[(N,5)]),"spurious row n=10^15 f=5")
    rejected(list(reversed(rows)),"unsorted rows")
    print("ALL CHECKS PASS")

if __name__=='__main__':
    main()
