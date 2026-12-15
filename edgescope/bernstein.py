"""EdgeScope native Bernstein checker. Exact conditional finite claims only."""
import re
from fractions import Fraction as F
from math import comb


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rational(x):
    require(type(x) in (int, str), "use integers or rational strings")
    require(len(str(x))<=1024 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*)?',str(x)),
            'expected integer or fraction (1024 characters maximum)')
    return F(x)


def interval(x):
    if not isinstance(x, list):
        x = [x, x]
    require(len(x) == 2, "expected two endpoints")
    lo, hi = map(rational, x)
    require(0 <= lo <= hi, "invalid bin enclosure")
    return lo, hi


def thin(row, n):
    """Hypergeometric restriction from m trials to n, preserving intervals."""
    m = len(row) - 1
    require(0 <= n <= m, "invalid thinning degree")
    def at(j, side):
        return sum(F(comb(n, j)*comb(m-n, k-j), comb(m, k))*row[k][side]
                   for k in range(j, j+m-n+1))
    return [(at(j, 0), at(j, 1)) for j in range(n+1)]


def require_psd(a):
    """Exact symmetric Schur elimination, allowing zero pivots."""
    for i, row in enumerate(a):
        require(row[i] >= 0, "infeasible Hausdorff moments")
        if not row[i]:
            require(not any(row[i+1:]), "nonzero off-diagonal at null pivot")
            continue
        for j in range(i+1, len(a)):
            for k in range(j, len(a)):
                a[j][k] -= row[j]*row[k]/row[i]


def validate(row, index):
    n = len(row)-1
    # Undo the (1-z) filter in Bernstein coordinates. The missing last
    # bin may be padded to the cap with vacuum weight.
    scale = [F(n+1, n+1-j) for j in range(n+1)]
    cap = F(1, 2**index)
    require(sum(lo*w for (lo, hi), w in zip(row, scale)) <= cap,
            "filtered word normalization exceeded")
    v = [(lo/comb(n,j), hi/comb(n,j)) for j,(lo,hi) in enumerate(row)]
    for j in range(1, n):
        require(v[j][0]**2 <= v[j-1][1]*v[j+1][1], "log-convexity failure")
    if any(lo != hi for lo,hi in row):
        return False
    u = [lo*w for (lo, hi), w in zip(row, scale)]
    u.append(cap-sum(u))
    # Degree d=n+1 unfiltered moments from normalized factorial moments.
    d = n+1
    moments = [sum(u[j]*comb(j,k) for j in range(k,d+1))/comb(d,k)
               for k in range(d+1)]
    def matrix(size, offset, difference=False):
        def entry(k):
            return moments[k]-moments[k+1] if difference else moments[k]
        return [[entry(i+j+offset) for j in range(size)] for i in range(size)]
    s = d//2
    if d % 2:
        require_psd(matrix(s+1, 1))
        require_psd(matrix(s+1, 0, True))
    else:
        require_psd(matrix(s+1, 0))
        require_psd(matrix(s, 1, True))
    return True


def analyze(data):
    c = rational(data["cut"])
    require(0 < c < 1, "cut must be strictly interior")
    context = data["context"]
    require(set(context) == {"group","hierarchy","character","tau","enumeration","source"}
            and all(isinstance(v,str) and v.strip() for v in context.values()),
            "common selected-phase context required")
    require(rational(context["tau"]) > 0 and
            context["character"].strip().lower() not in {"none","mixed","mixture"},
            "one selected character and positive physical lag required")
    require(data["kind"] in ("synthetic","externally-enclosed"), "unknown evidence type")
    levels = data["levels"]
    require(isinstance(levels,list) and levels, "empty degree sequence")
    history, reports, witnesses = [], [], []
    best_low, best_high = F(0), 1-c
    for level in levels:
        require(level.get("context",context)==context, "mixed provenance")
        n, raw = level["degree"], level["rows"]
        require(type(n) is int and n > (history[-1][0] if history else 0),
                "positive strictly increasing degrees required")
        require(isinstance(raw,list) and len(raw) >= (len(history[-1][1]) if history else 1),
                "prefix may only grow")
        h = sum(max(0,F(j,n)-c)*comb(n,j)*c**j*(1-c)**(n-j) for j in range(n+1))
        rows = []
        low = high = excess = hinge_low = F(0)
        exact = True
        for i,raw_row in enumerate(raw,1):
            require(isinstance(raw_row,list) and len(raw_row)==n+1, "wrong bin count")
            row = list(map(interval,raw_row))
            exact = validate(row,i) and exact
            for m,prev in history:
                if i<=len(prev):
                    require(all(l<=b and a<=u for (l,u),(a,b) in zip(thin(row,m),prev[i-1])),
                            "incompatible degrees after thinning")
            rows.append(row)
            word_score = F(0)
            for j,(l,u) in enumerate(row):
                v = max(0,F(j,n)-c)
                low += v*l
                high += v*u
                word_score += (v-h)*(l if v>=h else u)
                if j:
                    # Integral of (z-c) times the (n-1,j-1) Bernstein basis.
                    gain = ((1-c)*j*l-c*(n-j+1)*row[j-1][1])/n
                    if gain > 0:
                        hinge_low += gain
                        witnesses.append(dict(word=i, degree=n, bin=j,
                                              adjacent_lower=str(gain)))
            excess += word_score
        history.append((n,rows))
        reserve=(1-c)*F(1,2**len(rows))
        best_low=max(best_low,hinge_low,excess)
        best_high=min(best_high,high+reserve)
        require(best_low<=best_high,"incompatible hinge bounds")
        reports.append(dict(degree=n, words=len(rows), hN=str(h),
                            dyadic_diagonal=n==2**len(rows), exact_rows=exact,
                            U_prefix=[str(low),str(high)], excess_lower=str(excess),
                            reserve=str(reserve), J=[str(best_low),str(best_high)]))
    return dict(context=context,kind=data["kind"],cut=str(c),levels=reports,
                witnesses=witnesses,
                verdict="CUTOFF VIOLATED IF INPUT VALID" if best_low>0 else "UNRESOLVED",
                scope="Fixed selected spectral measure assumed. No all-degree or continuum certificate.")
