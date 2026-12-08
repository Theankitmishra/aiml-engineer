## Summary

Fixes https://github.com/srpadmanabhuni/agentest/issues/659

### Root Cause
`_t5_009` (`T5-009` / `X-004`) in `src/agentest/standards/rules.py` returned a fixed `"no retry storm"` detail whenever no run exceeded 3 consecutive identical tool calls, hiding how close a run came to the threshold and how many identical immediate repeats occurred (including repeats immediately following an error).

### Changes
- **`src/agentest/standards/rules.py` (`_t5_009`)**: Compute across all runs (resetting consecutive streaks at each run boundary):
  - `longest`: longest consecutive identical `(tool_name, args)` call run (of 3 allowed),
  - `repeats`: total identical immediate repeats across all runs,
  - `after_error`: count of those identical immediate repeats where the preceding call failed (`prev_tool.error or result_failed(prev_tool.result)`).
  Include `(longest identical run: <N> of 3 allowed; <R> identical immediate repeat(s) (<E> after an error))` in the `detail` string for both pass and fail outcomes without altering any verdicts.
- **`docs/integrations/otel-genai-compatibility.md`**: Regenerated via `python scripts/otel_genai_matrix.py --write` so `T5-009` and `X-004` reflect reading `gen_ai.tool.call.result` and `error.type` / span status for repeat-after-error detection.
- **`tests/test_noncore_x_extensions.py`**: Added `test_x_004_detail_reports_longest_run_and_repeats` covering the `agentest.record` reproduction case (`X-004` and `T5-009`), 0-repeat and at-limit (`3 of 3`) runs, failing retry storm detail, run-boundary resets, and JSON error payloads.
- **`tests/test_contribute_trace.py`**: Updated `test_retry_storm_has_a_pass_and_a_fail` to pin the updated `X-004` detail strings for `retry_within_limit` and `retry_storm`.
- **`changelog.d/659.md`**: Added changelog fragment noting the `X-004` / `T5-009` detail update and unchanged verdicts/test count (165 tests).

### Verification
- `.venv/bin/ruff check src tests scripts` — `All checks passed!`
- `.venv/bin/python scripts/check_catalog_pins.py` — `catalogue pin check passed`
- `.venv/bin/python scripts/check_doc_links.py` — `doc link check passed (391 files checked, 0 issue(s))`
- `.venv/bin/python -m pytest -q` — `2352 passed, 12 skipped, 1 xfailed in 128.65s` (including `tests/test_verdict_snapshot.py`, confirming zero verdict changes)
