# SPEAR-AHISSAR development

Use the existing checkout for cloud tasks. Bootstrap with `./scripts/bootstrap.sh`
using Python 3.12 and uv. Run `.venv/bin/python -m pytest` and
`.venv/bin/ruff check .` before handing off changes. Update `uv.lock` with
`uv lock` when dependency declarations change.

Keep the base installation lightweight. Declare specialist dependencies in the
relevant optional extra and keep imports that require those dependencies within
the relevant workflow. Use synthetic fixtures for infrastructure checks. Keep
generated data, simulation outputs, build artifacts, and virtual environments
out of version control.
