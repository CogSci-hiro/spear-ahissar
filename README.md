# SPEAR-AHISSAR

`ahissar` is a standalone Python package for research on Ahissar’s neuronal
phase-locked loop. This initial version provides the package structure and
environment checks. Scientific implementations are planned for later work.

## Development

Install Python 3.12 and uv, then run these commands from the checkout.

```sh
./scripts/bootstrap.sh
.venv/bin/python -m pytest
.venv/bin/ruff check .
UV_CACHE_DIR="$PWD/.uv-cache" uv build
```

The bootstrap installs the editable package, all extras, and development tools
using `uv.lock`. The smoke tests use synthetic inputs.

## Downstream installation

Install the wheel with `python -m pip install path/to/ahissar-0.1.0-py3-none-any.whl`.
The base package depends on NumPy, SciPy, and PyYAML. Wheel requirements can also
specify extras such as `path/to/ahissar-0.1.0-py3-none-any.whl[biophysical,audio]`.

| Extra | Libraries |
| --- | --- |
| `biophysical` | Brian2 |
| `acceleration` | Numba |
| `audio` | SoundFile |
| `results` | xarray and Zarr |
| `visualisation` | Matplotlib |

Python modules live in `src/ahissar/`. Use `reproductions/` and `experiments/`
for reproducible workflows, and `data/` and `outputs/` for local inputs and
generated artifacts. Keep generated files out of Git.

See the [shared backend contract](docs/core-contract.md) for sensory events,
configuration, provenance, and per-cycle results.
