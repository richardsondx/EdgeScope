"""Independent input checks for scalar moment and whole-cell reports."""
from fractions import Fraction as F
from .bernstein import rational, require


def interval(v):
    require(type(v) is list and len(v)==2, 'expected two endpoints')
    l,h = map(rational,v)
    require(l<=h,'reversed interval')
    return l,h


def strings(v):
    return [str(x) for x in v]


def intersection(x,y):
    l,h = max(x[0],y[0]),min(x[1],y[1])
    require(l<=h,'inconsistent intervals')
    return l,h


def mul(x,y):
    values = [a*b for a in x for b in y]
    return min(values),max(values)


def words(d, mode):
    ctx=d['context']
    require(set(ctx)=={'group','hierarchy','character','tau','enumeration','source'}
            and all(type(v) is str and v.strip() for v in ctx.values())
            and rational(ctx['tau'])>0,'invalid context')
    require(ctx['character'].strip().lower() not in ('mixed','mixture','none'),'select a phase')
    require(d['prefix'] and type(d['prefix']) is list,'missing prefix')
    kind=d['prefix'][0]['kind'] if mode=='moments' else d['kind']
    require(kind in ('synthetic','externally-enclosed'),'unknown kind')
    for i,w in enumerate(d['prefix'],1):
        require(type(w['i']) is int and w['i']==i and w['context']==ctx
                and w.get('kind',kind)==kind,'scope mismatch')
        require(all(type(w[k]) is str and w[k].strip() for k in ('word','evidence')),
                'missing identity or evidence')
    require(d.get('kind',kind)==kind,'kind mismatch')
    return kind


def cells(d):
    words(d,'cells')
    require(d['coverage']=='whole-cell' and d['observable']=='real-diagonal-translation',
            'whole-cell bounds required')
    for w in d['prefix']:
        norm=interval(w['norm_squared'])
        require(norm[0]>=0 and w['cells'],'missing cells or negative norm')
        R=F(0)
        previous=norm
        for a,b,l,h in w['cells']:
            require(R==rational(a)<rational(b),'partition has gap or overlap')
            current=intersection(interval([l,h]),(-norm[1],norm[1]))
            intersection(previous,current)
            if not R:
                norm=intersection(norm,current)
            previous=current
            R=rational(b)
        cap=(-norm[1],norm[1])
        tail=intersection(interval(w['tail']),cap) if 'tail' in w else cap
        intersection(previous,tail)
        yield norm[1],max(map(abs,tail))


def moments(d):
    kind=words(d,'moments')
    c=rational(d['cut'])
    require(0<c<1,'invalid cutoff')
    hits=[]
    for w in d['prefix']:
        C=list(map(interval,w['C']))
        require(len(C)>=3 and all(l>=0 for l,h in C),'need three or more nonnegative moments')
        for i,((l,h),(a,b),(x,y)) in enumerate(zip(C,C[1:],C[2:])):
            require(h>=a and h>=x and b>=x and a*a<=h*y,'inconsistent moments')
            # Positive lower bound for integral z^i (z-c)(1-z).
            gain=(1+c)*a-c*h-y
            if gain>0:
                hits.append(dict(word=w['i'],lag=i,lower=str(gain)))
    return dict(kind=kind,context=d['context'],cut=str(c),witnesses=hits,
                verdict='CUTOFF VIOLATED IF INPUT VALID' if hits else 'UNRESOLVED')
