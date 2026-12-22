# Systematic Bias Indicator (SBI)

A statistical indicator that tells demand planners, at **any level of the
product / customer hierarchy**, whether forecast error is *systematically* in
one direction or just noise.

| SBI | Meaning |
|---|---|
| > 1 | Evidence of over-forecasting |
| 0.75 … 1 | Tendency to over-forecast |
| −0.75 … 0.75 | No systematic bias |
| −1 … −0.75 | Tendency to under-forecast |
| < −1 | Evidence of under-forecasting |

**New to SBI?** Start with the
[visual explanation](https://jmconsultingpoland-coder.github.io/omp-sbi/) –
interactive, no statistics needed (source: [`docs/index.html`](docs/index.html)).

The repository has two parts:

* **`core/`** – tool-agnostic: methodology, implementation blueprint, a
  dependency-free Python reference implementation, synthetic test data and
  golden results. Usable for any planning system.
* **`platforms/`** – step-by-step build guides per planning system.
  Available: **[OMP Unison Planner](platforms/omp/README.md)**. Others
  (Kinaxis, Blue Yonder, SAP IBP, …) can be added following
  [`platforms/_template`](platforms/_template/README.md).

## Layout

| Path | Content |
|---|---|
| `docs/index.html` | visual explanation for non-statisticians (GitHub Pages) |
| `core/docs/methodology.md` | definitions, formulas, interpretation, minimum observations |
| `core/docs/implementation-blueprint.md` | what a platform must provide; measure architecture; alerts; validation |
| `core/reference/` | Python reference implementation (stdlib only) |
| `core/tests/` | unit tests, synthetic dataset, golden outputs |
| `core/tools/` | synthetic data generator |
| `platforms/omp/` | OMP build guide (checklist, Version History line, macros, conflicts, optional key-figure line, validation) and macro library |

## Quick start (reference implementation)

```bash
cd core
python -m unittest discover -s tests -t .
python tools/make_synthetic.py
python -m reference.cli tests/data/synthetic_obs.csv --window 12 --out tests/data
```

## Status

| Part | Status |
|---|---|
| Methodology, blueprint, reference + tests | ✅ |
| OMP build guide (conflict-centric, v2) | 🟡 draft – a few ⚠ Verify points |
| OMP macro library | 🟡 earlier version uploaded and parsed in OMP; current version not yet tested |
| Other platforms | open for contribution |

## Client data

Never commit client line names, data or configuration exports. Client
settings (the SETTINGS block of `SBI_Core`, answered checklists) belong in
the client's environment, not in this repository.

## License

MIT – see [LICENSE](LICENSE).
