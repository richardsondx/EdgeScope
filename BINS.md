# EdgeScope native Bernstein tables

Run with Python 3.11+ and its standard library.

```sh
python3 -B -m unittest -v tests.test_bernstein
python3 -B -m edgescope bins examples/bins.json
```

Use `edgescope.bernstein.analyze(data)` or pass a JSON file in the example format. Supply one common group, hierarchy, selected character, physical lag, enumeration and source. Choose `synthetic` or `externally-enclosed`. These labels are declarations. The caller must substantiate the selection, enclosures, normalization and any continuum interpretation.

Each increasing degree n carries the first M words of a fixed enumeration. M can grow. Word i (one-based) has a positive measure μᵢ on [0,1] with total mass at most 2⁻ⁱ, including any normalization weights. Set νᵢ=(1−z)μᵢ. Supply n+1 entries bⱼ = ∫pₙⱼ dνᵢ for j=0,…,n with pₙⱼ(z)=binom(n,j)zʲ(1−z)ⁿ⁻ʲ. Use integers, rational strings or inclusive pairs [lower,upper]. The example has μ₁=δ₃/₄ /4 and c=1/2.

Rows are checked for normalization, positivity and log convexity after removing binomial factors. Exact rows undergo a truncated Hausdorff check after undoing the filter and padding μᵢ to its cap at z=1. Hypergeometric thinning must overlap every earlier shared row. Interval checks are necessary only and can miss joint infeasibility.

## Reading a result

J = Σᵢ ∫(z−c)₊ dνᵢ. U_prefix weights the supplied bins by (j/n−c)₊. Jensen bounds J above by U_prefix plus the unsampled reserve (1−c)2⁻ᴹ. For K distributed as Bin(n,z), f(z)=E[(K/n−c)₊] is increasing and 1-Lipschitz by coupling all coin flips with common uniforms. Consequently f(z)≤f(c)+(z−c)₊. Subtracting hN=f(c) times each supplied row mass gives the lower bound excess_lower using outward interval endpoints.

An adjacent witness at j≥1 equals a lower bound for ∫(z−c)pₙ₋₁,ⱼ₋₁ dνᵢ via the two adjacent degree-n bins. Summing only positive witnesses at a single level bounds J below by partition of unity. Reports intersect bounds across levels. In the example the witnesses sum to 1/64 at each degree. Positive J rules out support confined to [0,c]∪{1} under the stated assumptions. An unresolved result carries no gap conclusion. Exact arithmetic and dense matrix checks target modest degrees.

## Direct band measurement

Run `python3 -B -m edgescope band examples/cells.json --width 1/2`. The width is a positive
energy in the reciprocal units of time, independent of the moment cutoff.
For a=m/2 the even tent centered at ±a with radius a has inverse Fourier
kernel (a/π) cos(at) sinc²(at/2). Summing its two triangular components
gives this identity by integration. The derivative is bounded by a²/π from
the first absolute moment of the tent. Use that bound around each midpoint,
enclose cosine by alternating sums at a halved argument and repeated doubling,
and bound the two tails by 8 sup|Re D|/(πaR). Outputs are per vector before
normalization. A strictly positive lower bound detects weight in (0,m).
Neither zero nor an unresolved interval gives a global gap certificate.
