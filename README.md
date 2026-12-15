# EdgeScope verifier

A standalone checker for finite spectral witnesses. Python 3.11+ with no
third-party runtime dependencies. MIT licensed. Scope covers these verifier
sources and synthetic fixtures. Legacy dashboards, notebooks and upstream
projects are outside this distribution.

## Run

    python3 build.py
    python3 -IS dist/edgescope.pyz moments examples/moments.json
    python3 -IS dist/edgescope.pyz bins examples/bins.json
    python3 -IS dist/edgescope.pyz band examples/cells.json --width 1/2
    python3 -B -m unittest discover
    python3 smoke.py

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
packages disabled. CI configuration is supplied for source hosting.
