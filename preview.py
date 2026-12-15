"""Generate read-only HTML previews of the three bundled synthetic controls."""
from fractions import Fraction as F
from html import escape
from pathlib import Path
import json
from edgescope.__main__ import verify

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist' / 'preview'


def chart(mode, labels, values, accents):
    top = max(values)
    n = len(values)
    body = []
    for j in range(5):
        y = 30+43*j
        body.append(f'<path d="M62 {y}H670" stroke="#293846" stroke-dasharray="3 5"/>')
        body.append(f'<text x="50" y="{y+4}" text-anchor="end">{float(top)*(4-j)/4:.3f}</text>')
    for i, v in enumerate(values):
        x = 62+(i+.5)*608/n
        h = 172*float(v/top)
        width = min(52,362/n)
        color = '#68e8ca' if i in accents else '#507194'
        body.append(f'<rect x="{x-width/2}" y="{202-h}" width="{width}" height="{h}" rx="3" fill="{color}"/>')
        if mode!='band' or i%4==0 or i==n-1:
            body.append(f'<text x="{x}" y="228" text-anchor="middle">{labels[i]}</text>')
    return '<svg viewBox="0 0 690 246" fill="#abbace" font-size="12" font-family="monospace">'+''.join(body)+'</svg>'


def page(mode):
    file = 'cells' if mode=='band' else mode
    raw = (ROOT/'examples'/f'{file}.json').read_bytes()
    report = verify(raw, mode, '1/2' if mode=='band' else None)
    r = report['result']
    d = json.loads(raw)
    if mode=='moments':
        title,caption,metric='Moment test','Moment value by lag','First positive lower bound'
        values=[F(v[0]) for v in d['prefix'][0]['C']]
        hits=[w['lag'] for w in r['witnesses']]
        number=r['witnesses'][0]['lower']
        detail=f'Lag {hits[0]} · cutoff {r["cut"]}'
        note='Mint bars mark starting lags of positive three-moment tests.'
    elif mode=='bins':
        title,caption,metric='Bernstein bins','Filtered weight by bin · degree 4','Hinge lower bound'
        values=list(map(F,d['levels'][-1]['rows'][0]))
        hits=[w['bin'] for w in r['witnesses'] if w['degree']==4]
        number=r['levels'][-1]['J'][0]
        detail=f'{len(hits)} positive witnesses · cutoff {r["cut"]}'
        note='Mint bars mark the upper bin of each positive adjacent pair.'
    else:
        title,caption,metric='Energy band','Real correlation bounds by cell index','Tent integral'
        cells=d['prefix'][0]['cells']
        values=[F(row[3]) for row in cells]
        hits=range(len(values))
        lo,hi=map(F,r['unweighted_tent'][0])
        number=f'[{int(1000*lo)/1000:.3f}, {-((-1000*hi)//1)/1000:.3f}]'
        detail='Open band (0, 1/2) · outward bounds'
        note='Each bar shows a whole-cell upper bound. Cell widths vary in time.'
    nav=''.join(f'<a class="{"on" if k==mode else ""}" href="{k}.html">{v}</a>' for k,v in [('moments','Moments'),('bins','Bins'),('band','Band')])
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>EdgeScope · {title}</title><style>
*{{box-sizing:border-box}} body{{background:#09121d;color:#eef5fb;font:16px Arial,sans-serif;margin:0}}
main{{max-width:1220px;margin:auto;padding:32px 48px}}header,nav,footer,.head{{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}}
header{{border-bottom:1px solid #293847;padding-bottom:23px}}b{{font-size:24px;letter-spacing:-1px}}
i,.on,.num{{color:#68e8ca}}i{{font-style:normal}}a{{color:#98acbf;text-decoration:none;padding:8px 14px}}.on{{background:#143635;border-radius:7px}}
h1{{margin:30px 0 20px;font-size:39px;letter-spacing:-1.6px}}small,footer{{font:13px monospace;letter-spacing:.6px;color:#a6bbcd}}
section{{display:grid;grid-template-columns:2fr 1fr;gap:16px}}article{{background:#101e2d;border:1px solid #283b50;border-radius:14px;padding:24px;min-width:0}}
svg{{width:100%;display:block;margin:14px 0}}p{{color:#b0c2d3;line-height:1.5;margin:0;font-size:14px}}
.num{{font:clamp(19px,2.6vw,32px) monospace;letter-spacing:-1px;margin:20px 0 10px}}
hr{{border:0;border-top:1px solid #30465a;margin:26px 0}}strong{{display:block;margin:14px 0;color:#ffca82;font:600 16px monospace;line-height:1.45}}
footer{{padding:22px 0}}details{{margin-top:14px}}summary{{cursor:pointer;color:#68e8ca}}pre{{overflow:auto;padding:20px;background:#101e2d}}
@media(max-width:800px){{main{{padding:20px}}section{{grid-template-columns:1fr}}nav{{gap:2px}}}}
</style><main><header><b><i>╱╲╱</i> EdgeScope</b><nav>{nav}</nav><small>SYNTHETIC CONTROL</small></header>
<div class="head"><h1>{title}</h1><small>examples/{file}.json</small></div>
<section><article>{caption}{chart(mode,range(len(values)),values,hits)}<p>{note}</p></article>
<article>{metric}<div class="num">{number}</div><p>{detail}</p><hr><small>VERIFIER RESULT</small><strong>{escape(r['verdict'])}</strong><p>This finding applies to the supplied data. It cannot establish a global mass gap.</p></article></section>
<footer><span>{report['schema']} · exact rational checks</span><span>SHA-256 &nbsp; {report['sha256'][:16]}…</span></footer>
<details><summary>View full JSON report</summary><pre>{escape(json.dumps(report,indent=2))}</pre></details></main></html>'''


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    for name in ('moments','bins','band'):
        (OUT/f'{name}.html').write_text(page(name),encoding='utf8')
