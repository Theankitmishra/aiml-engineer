# Fix: Show available step timings when the run summary reports incomplete data

Closes https://github.com/traceopt-ai/traceml/issues/718

## Root Cause
1. In `src/traceml_ai/reporting/terminal_card/card.py`, `_append_run_body()` suppressed the entire Step Timing pane (`show_timing=not degraded`) whenever `primary["kind"] == "INSUFFICIENT_STEP_TIME_DATA"`, hiding measured durations even when `step_time` reported `INCOMPLETE_DATA` with partial timings.
2. In `src/traceml_ai/reporting/terminal_card/step_time.py`, `_tree_rows()` returned `[]` whenever `step_time_ms` was `None` or `<= 0` (such as when `input_wait` was never measured), `_compute_child_rows()` was only emitted when `compute_ms` was non-`None`, `_timing_source()` did not fall back to `median.traced_step_time_ms` for multi-rank incomplete runs, and `build_run_step_time_pane()` used `tree.rows[0].value_ms` as the percentage denominator instead of requiring `step_time_ms`.

## Changes
- **`src/traceml_ai/reporting/terminal_card/step_time.py`**:
  - Added `is_incomplete_step_time()` (shared between `format_run_why()`, `step_timing_tree()`, and `card.py`) to distinguish `INCOMPLETE_DATA` from `NO_DATA`/`WARMUP`.
  - Updated `_tree_row_specs()` and `_tree_rows()` so incomplete timing summaries with unavailable `step_time_ms` render available durations rooted at `Traced Step Time` (or flat top-level phases when neither `step_time_ms` nor `traced_step_time_ms` is positive), and promote measured `Forward`/`Backward`/`Optimizer` rows when `compute_ms` is `None`.
  - Updated `_timing_source()` so multi-rank incomplete runs fall back from `median.step_time_ms` to `median.traced_step_time_ms` (keeping single-row coherence), while leaving all-null incomplete payloads blank.
  - Updated `build_run_step_time_pane()` and `_tree_row_text()` to compute share percentages only when `step_time_ms` is present in the tree and omit percentage columns/trailing padding when total Step Time is unavailable.
- **`src/traceml_ai/reporting/terminal_card/card.py`**:
  - Kept `show_timing=True` when `INSUFFICIENT_STEP_TIME_DATA` is caused by `INCOMPLETE_DATA` (while keeping `NO_DATA` and `WARMUP` hidden).
- **Tests**:
  - `tests/reporting/summary/test_card_golden.py`: Added regression tests alongside `run_step_timing_incomplete` verifying `INSUFFICIENT STEP-TIME DATA`, `Missing timing signals: input_wait.`, and available `Traced Step Time` / `Compute` / `Forward` / `Backward` / `Optimizer` / `H2D` / `Residual` durations without percentages or fabricated `Input Wait`/`Step Time` (plus partial-compute phase promotion).
  - `tests/reporting/summary/test_step_timing_tree.py`: Added unit tests for incomplete trees with `traced_step_time_ms`, envelope-less flat phases, and multi-rank `traced_step_time_ms` median selection.
  - `tests/reporting/html/test_training_report.py`: Added a regression test for the compact HTML tracker card rendering incomplete traced step timings without percentages.

## Verification
- `.venv/bin/pytest tests/reporting tests/arch tests/config tests/regression tests/samplers tests/core tests/step_time tests/diagnostics tests/docs tests/renderers -q` -> `1396 passed, 7 skipped in 10.35s` (the 7 skips are pre-existing environment/CUDA skips outside reporting).
- `.venv/bin/ruff check src/` -> `All checks passed!`
- `.venv/bin/isort --check-only --diff src/traceml_ai/reporting/terminal_card/card.py src/traceml_ai/reporting/terminal_card/step_time.py` -> passed (`0` exit code).
- `.venv/bin/black --check --diff src/traceml_ai/reporting/terminal_card/card.py src/traceml_ai/reporting/terminal_card/step_time.py tests/reporting/summary/test_card_golden.py tests/reporting/summary/test_step_timing_tree.py tests/reporting/html/test_training_report.py` -> `5 files would be left unchanged.`
- `.venv/bin/codespell --ignore-words-list traceml,deques src/traceml_ai/reporting/terminal_card/card.py src/traceml_ai/reporting/terminal_card/step_time.py tests/reporting/summary/test_card_golden.py tests/reporting/summary/test_step_timing_tree.py tests/reporting/html/test_training_report.py` -> passed (`0` exit code).
