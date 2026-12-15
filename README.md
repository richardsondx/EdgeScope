![EdgeScope — Exact checks for spectral evidence](docs/gallery/edgescope.svg)

[Try it](#quick-start) · [How it works](#how-three-measurements-can-rule-out-a-gap) · [Gallery](#preview-gallery) · [Inputs](#interface-v1) · [Cite](#citing-the-project) · [Author](#author)

# EdgeScope

**Can a proposed energy gap be too large?** EdgeScope checks whether your correlation data already require an excitation inside an energy range you thought was empty.

In lattice field theory, a weak low-energy signal can be easy to miss in a decay plot. EdgeScope looks for a numerical contradiction to a proposed gap. When it finds one, it reports the measurements involved and a positive lower bound you can check by hand.

Use it to challenge a mass-gap estimate, test a simulation pipeline against known spectra, or check what survives rounding and measurement error. It runs offline with Python 3.11+ and the standard library.

| You have | Use | What it checks |
|---|---|---|
| Correlations at equally spaced times | [`moments`](examples/moments.json) | Whether three consecutive values contradict a proposed cutoff |
| Bounds on Bernstein bin weights | [`bins`](examples/bins.json) | Whether adjacent bins force weight beyond the cutoff |
| Real-time correlation bounds over whole intervals | [`band`](examples/cells.json) | Whether a weighted integral is positive inside a specified energy band |

## Quick start

From the repository root, run the synthetic example.

```sh
python3 -m edgescope moments examples/moments.json
```

Look for `result.verdict` and the first entry in `result.witnesses`.

```json
{
  "verdict": "CUTOFF VIOLATED IF INPUT VALID",
  "witnesses": [
    {"word": 1, "lag": 2, "lower": "1/120"}
  ]
}
```

This excerpt shows the first of four witnesses. The example contradicts the proposed gap. A smaller gap could still be possible on the basis of that witness alone.

- **`CUTOFF VIOLATED IF INPUT VALID`** or **`OCCUPIED IF INPUT VALID`** means the supplied assumptions force spectral weight in the tested interval.
- **`UNRESOLVED`** means the test could not decide. It gives no evidence that the interval is empty.
- **`INVALID INPUT`** means the checker rejected the data. Check the input contract before interpreting the physics.

All conclusions depend on valid input bounds and a positive spectral measure. The program cannot establish that a simulation represents continuum Yang–Mills theory or prove a global mass gap.

## How three measurements can rule out a gap

An excitation of energy $E$ contributes a factor $z=e^{-\\tau E}$ per time step $\\tau$. Low energies give $z$ close to one. A proposed gap $m$ says every positive-energy contribution should have $z\\leq c=e^{-\\tau m}$. The vacuum has $z=1$.

For the bundled example $\\tau=1$ and $c=1/2$, so the proposed empty energy interval is $(0,\\log 2)$. If that claim holds, $(z-c)(1-z)$ is nonpositive everywhere the spectrum has weight. The vacuum contributes zero. Multiplying by $z^2$ and averaging gives a simple test.

$$
(1+c)C(3)-cC(2)-C(4)
=\\frac32\\cdot\\frac14-\\frac12\\cdot\\frac13-\\frac15
=\\frac1{120}>0.
$$

That positive sign rules out the proposed empty interval. The number 1/120 is a lower bound on the weighted test value, not an energy estimate. For interval inputs the verifier uses the least favorable endpoints.

## Other ways to run

```sh
python3 build.py
python3 -IS dist/edgescope.pyz bins examples/bins.json
python3 -IS dist/edgescope.pyz band examples/cells.json --width 1/2
python3 -B -m unittest discover
python3 smoke.py
```

[Infinite Cube](https://github.com/richardsondx/infinite-cube/blob/main/EXPORT.md) can export moments and bins from supplied correlation bounds. EdgeScope checks the exported numbers independently. Both tools require you to justify the underlying measurements.

## Preview gallery

These screenshots show the three bundled synthetic examples. Click a screenshot to enlarge it. To explore the results locally, run `python3 preview.py` and open `dist/preview/moments.html`. The tabs switch examples and each page includes its full JSON report.

### Moments

Highlighted lags identify which sets of three consecutive measurements contradict the cutoff. [Input](examples/moments.json)

[![Moment test with four highlighted starting lags](docs/gallery/moments.png)](docs/gallery/moments.png)

### Bernstein bins

Positive adjacent-bin tests give a combined lower bound of 1/64 on the hinge integral. [Input](examples/bins.json) · [Method](BINS.md)

[![Degree-four histogram and lower bound of one sixty-fourth](docs/gallery/bins.png)](docs/gallery/bins.png)

### Energy band

The tent integral has a strictly positive lower bound, so the supplied data force weight into the open interval (0, 1/2). [Input](examples/cells.json)

[![Energy band test showing a tent integral enclosed between 0.148 and 0.245](docs/gallery/band.png)](docs/gallery/band.png)

## Interface v1

Use the fixtures for required field names. Supply integers or exact fractions
as strings with positive denominators and at most 1024 characters per number.
Use ordered pairs for inclusive intervals. Duplicate JSON keys, floating
point numbers and nonfinite literals are rejected. Each context fixes a group,
hierarchy, character, positive time step tau, word enumeration and source.
Words begin at index 1. Use synthetic or externally-enclosed as kind.
Inputs are local files. Use small trusted-size files and modest degrees.
Exact arithmetic has no resource sandbox. Never submit private data to CI.

- **moments** reads diagonal C(n)=∫zⁿ dμ with z=exp(−tau E), E≥0.
  It lower bounds (1+c)C(n+1)−cC(n)−C(n+2). A positive value
  forces weight where c<z<1. The vacuum cancels. A generator can
  supply several words with the same context. This accepts the default
  Infinite Cube Schwinger export.
- **bins** reads weighted Bernstein rows. See [the bin contract](BINS.md).
  This accepts the exporter's --bins format.
- **band** reads bounds for Re⟨v,exp(itH)v⟩ over every point of each
  successive closed cell from 0 to R. The norm_squared interval controls
  t=0. An optional tail bounds every t≥R. The default is ± the squared
  norm upper bound. The independent --width m specifies the energy band
  (0,m). Moment settings cut and last_lag are ignored. The reported
  unweighted tent integral encloses the spectral average of
  max(0,1−|2E/m−1|) per vector. See [the method](BINS.md).

Valid reports exit 0 and include schema edgescope/1, mode, SHA-256 of the
exact input bytes, assumptions and result. Read result.verdict. A positive
witness applies only under the input assumptions. UNRESOLVED gives no
exclusion. Malformed inputs detected by the checker exit 2. This is a
partial consistency check. It cannot verify provenance, physical units,
selection, input enclosures, full moment feasibility for interval data,
or a global spectral gap. A hash identifies bytes and provides no authentication.

## Release notes

This source tree packages only verifier logic, standalone checks and examples.
It uses no network or external project at runtime. Run smoke.py after building
to test the archive outside its source tree with Python isolated mode and site
packages disabled. [CI](https://github.com/richardsondx/EdgeScope/actions/workflows/test.yml) runs both the unit tests and isolated archive checks.

## Citing the project

```bibtex
@misc{dackam2026edgescope,
  author       = {Dackam, Richardson},
  title        = {{EdgeScope}: A Verifier for Spectral Gap Claims},
  year         = {2026},
  howpublished = {GitHub repository},
  url          = {https://github.com/richardsondx/EdgeScope}
}
```

For reproducibility, include the commit or release, command, and input SHA-256 from your report. GitHub citation metadata is in [CITATION.cff](CITATION.cff).

## Author

**[Richardson Dackam](https://richackam.com)** · Independent researcher in Toronto, Canada

[GitHub](https://github.com/richardsondx) · [LinkedIn](https://www.linkedin.com/in/richardsondx) · [X](https://x.com/RichardsonDx)
