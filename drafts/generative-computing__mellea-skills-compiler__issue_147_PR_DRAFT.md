## Summary

Fixes https://github.com/generative-computing/mellea-skills-compiler/issues/147

### Root Cause
In `src/mellea_skills_compiler/export/targets/mcp.py`, `_render_pyproject_toml` configured `[tool.setuptools.packages.find]` with `include = ["<package_name>*"]` and registered `[project.scripts]` entry `<tool>-server = "server:mcp.run"`, without declaring the top-level `server` module in `[tool.setuptools]`. As a result, building or non-editably installing (`pip install .`) an exported MCP adapter omitted `server.py` from the wheel/site-packages, causing `<tool>-server` to fail with `ModuleNotFoundError: No module named 'server'`.

### Changes
- `src/mellea_skills_compiler/export/targets/mcp.py`: Added `[tool.setuptools]` with `py-modules = ["server"]` in `_render_pyproject_toml` so `server.py` is packaged alongside `<package_name>` while keeping `[tool.setuptools.packages.find]` restricted to `<package_name>*`.
- `tests/mellea_skills_compiler/export/test_export_mcp.py`: Added regression tests verifying:
  - `_render_pyproject_toml` includes `py-modules = ["server"]`, `packages.find.include`, and the `<tool>-server` script entry (with and without a policy manifest).
  - Non-editable `pip install --no-build-isolation --no-deps --target ...` installs `server.py` and `<package_name>` (excluding `scripts/`) and running the installed `<tool>-server` console script exits 0 without `ModuleNotFoundError: No module named 'server'`.
  - Building a wheel with `setuptools.build_meta.build_wheel` includes `server.py`, `<package_name>/pipeline.py`, and the `entry_points.txt` console script while excluding `scripts/`.

### Verification
- `.venv/bin/pytest tests/mellea_skills_compiler/export/test_export_mcp.py -v` — 4 passed
- `.venv/bin/pytest tests/ -q` — 696 passed in 13.81s
