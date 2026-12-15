"""Direct open energy band test."""
from fractions import Fraction as F
from math import floor, ceil
from .core import cells, intersection, interval, mul, rational, strings, require

UNIT = (F(-1),F(1))
GRID = 2**52


def outward(pair):
    return F(floor(pair[0]*GRID),GRID), F(ceil(pair[1]*GRID),GRID)


def cosine(x):
    depth = 0
    while x > 1:
        x /= 2
        depth += 1
    term = total = F(1)
    for j in range(1,11):
        term *= -x*x/(2*j*(2*j-1))
        total += term
    pair = (total-term*x*x/462,total)
    for _ in range(depth):
        lo,hi = mul(pair,pair)
        pair = intersection(outward((2*lo-1,2*hi-1)),UNIT)
    return pair


def band(data, width):
    m = rational(width)
    require(m>0,'positive band required')
    a = m/2
    results = []
    for w,(norm,tail) in zip(data['prefix'],cells(data),strict=True):
        l = u = F(0)
        for row in w['cells']:
            start,end = map(rational,row[:2])
            x = a*(start+end)/2
            co = cosine(x)
            sinc2 = intersection((2*(1-co[1])/x**2,2*(1-co[0])/x**2),(0,1))
            low,high = mul(co,sinc2)
            error = a*(end-start)/2
            k = outward(intersection((low-error,high+error),UNIT))
            lo,hi = mul(k,intersection(interval(row[2:]),(-norm,norm)))
            l += lo*(end-start)
            u += hi*(end-start)
        err = 4*tail/(a*a*end)
        # 333/106 < pi < 355/113
        pair = mul((l-err,u+err),(2*a*113/355,2*a*106/333))
        results.append(strings(intersection(outward(pair),(0,norm))))
    return dict(kind=data['kind'],context=data['context'],
                open_band=['0',str(m)],unweighted_tent=results,
                verdict='OCCUPIED IF INPUT VALID' if any(F(x)>0 for x,y in results) else 'UNRESOLVED')
