# Fix #231: Evaluate SplitKCI wild-bootstrap quadratic form in `O(n^2 + batch * n)` memory

- **Issue:** https://github.com/bloomberg/causal-ts/issues/231
- **Branch:** `feat/issue-231`

## Root Cause

`_wild_bootstrap_pvalue` in `causalts/ci_tests/splitkci_gpu.py` materialized two `(batch, n, n)` intermediate tensors (`QQ = Q.unsqueeze(2) * Q.unsqueeze(1)` and `KQ = QQ * K.unsqueeze(0)`) inside each bootstrap chunk before contracting with `L` via `torch.einsum("bij,ij->b", KQ, L) / (n**2)`. At `n = 900` and default `chunk_size = 500`, those two float32 tensors alone occupied 3.24 GB.

## Changes

- **`causalts/ci_tests/splitkci_gpu.py` (`_wild_bootstrap_pvalue`):**
  - Precompute `KL = K * L` once outside the chunk loop (`O(n^2)` memory).
  - Resolve the floating-point working dtype from `KL` (`KL.dtype` when floating-point, `torch.float32` fallback otherwise) and cast the CPU-drawn multiplier signs `Q` to `(dtype, device)` so `float32`, `float64`, and mixed-dtype kernel inputs work consistently.
  - Anchor the CPU generator explicitly with `torch.Generator(device="cpu")` to preserve seeded draws even when an accelerator default device is active.
  - Evaluate `((Q @ KL) * Q).sum(dim=1) / (n**2)` per chunk so working memory stays `O(n^2 + batch * n)` and does not grow with `n_samples`.
  - Preserve chunking (including partial trailing chunks), strict `boot_stats > stat` exceedance counts, and `pval_count / total` return values.
- **`tests/test_splitkci.py`:**
  - Added `torch.profiler` (`profile_memory=True, record_shapes=True`) regression test verifying no `(batch, n, n)` allocations occur on CPU and single-allocation bounds remain invariant when `n_samples` triples at fixed `chunk_size`.
  - Added parity tests against the original `(batch, n, n)` formulation across `float32`/`float64`, mixed dtypes, seeds, `chunk_size` edge cases (`1`, non-divisible `7`, exact `20`, oversized `50`), MPS/CUDA device parity, an exact IEEE-754 dyadic tie fixture verifying strict `>` behavior, and seeded `splitkci_uind` / `splitkci_cind` repeatability plus `gamma` default checks.
- **`CHANGELOG.md`:**
  - Added entry under `## [Unreleased] -> ### Changed` referencing `#231`.

## Verification

- **Unit & regression tests:**
  ```bash
  .venv/bin/pytest tests/test_splitkci.py tests/test_ci_seed_and_cache_keys.py -v
  ```
  Result: `86 passed, 3 warnings in 7.28s` (all 35 tests in `tests/test_splitkci.py` including MPS parity + all 51 tests in `tests/test_ci_seed_and_cache_keys.py`).

- **Linters & formatters:**
  ```bash
  .venv/bin/black --check .
  .venv/bin/isort --check .
  .venv/bin/flake8 --max-line-length=88 --extend-ignore=E203,E226,E501,W503 causalts/ci_tests/splitkci_gpu.py tests/test_splitkci.py
  ```
  Result: all passed with exit code 0.

- **CPU smoke check & `torch.profiler` allocation evidence (`n = 2000, n_samples = 500, chunk_size = 500, float32`):**
  - Before fix (at `n = 120, batch = 10`): `torch.profiler` recorded `aten::mul` with shapes `[[10, 120, 1], [10, 1, 120]]` and `[[10, 120, 120], [1, 120, 120]]` allocating `576,000` bytes per op (`1,152,000` bytes across 2 chunks).
  - After fix (at `n = 2000, n_samples = 500, chunk_size = 500`): completed in `0.801s` (`p = 0.018`), with max single CPU allocation `16.00 MB` (just the `(2000, 2000)` `KL` matrix) and loop tensor shapes `[(500,), (500, 2000), (2000, 2000)]` (vs. 16.00 GB for two `(500, 2000, 2000)` intermediates).
