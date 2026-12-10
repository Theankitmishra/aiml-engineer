# PR Draft: Add offline Coze Chat API v3 adapter example and guide (`#712`)

- **Issue:** https://github.com/srpadmanabhuni/agentest/issues/712
- **Branch:** `feat/issue-712`

## Root Cause / Scope

`agentest` did not yet have an offline adapter example or integration guide for **Coze** (`Coze Chat API v3` / `cozepy` `0.20.0`). Because Coze's `/v1/conversation/message/list` returns only final `question` and `answer` turns, tool invocations (`function_call`) and tool outputs (`tool_response` / `tool_output`) live in `GET /v3/chat/message/list` (with JSON-encoded `name` and `arguments` inside `function_call.content`).

## Summary of Changes

- **`examples/coze_import/import/coze_adapter.py`**: Added a local `file:coze_adapter.py` `to_trace(raw, ep)` mapper supporting Coze Chat API v3 message lists (`question`, `function_call`, `tool_response` / `tool_output`, and `answer`), pairing responses by `call_id`/`tool_call_id` or FIFO pending call order, capturing `is_error`/`error`, and skipping `follow_up`/`verbose`/`knowledge` entries.
- **`examples/coze_import/import/map.json`**: Added mapping configuration pointing `dialect` to `file:coze_adapter.py` and wiring `observations` and `labels` for `expense_bot`.
- **`examples/coze_import/native/expense_bot.jsonl`**: Added two offline hand-written Coze Chat API v3 runs with invented IDs (`run-cz-0` calling only declared tools `get_policy` and `submit_expense`; `run-cz-1` additionally calling undeclared `notify_manager` so `T5-001` passes on run 0 and fails on run 1).
- **`examples/coze_import/README.md`**: Documented the recorded shape, `std import` / `std run` commands, and how to capture Coze Chat API v3 runs.
- **`docs/integrations/coze.md`**, **`docs/README.md`**, **`docs/integrations/ADAPTERS-WANTED.md`**, **`examples/README.md`**: Added the Coze integration guide (explicitly noting Coze Chat API v3 / `cozepy` 0.20.0) and linked it from the docs index, adapters table, and examples index.
- **`tests/test_coze_import.py`**: Added offline regression and adapter unit tests covering `T5-001` pass/fail across the two runs, full import+run verification, message-shape validation, `tool_response`/`tool_output`, error propagation, multi-turn `question`/`answer`, and orphan/non-dict edge cases.
- **`changelog.d/712.md`**: Added changelog fragment for `#712`.

## Verification

- `.venv/bin/python -m pytest -q tests/test_coze_import.py tests/test_doc_links.py tests/test_standards_guard.py tests/test_no_lock_in.py tests/test_changelog_fragments.py tests/test_llms_full.py` -> `69 passed in 4.47s`
- `.venv/bin/ruff check .` -> `All checks passed!`
- `.venv/bin/python scripts/check_doc_links.py` -> `doc link check passed (431 files checked, 0 issue(s))`
- `.venv/bin/python scripts/check_catalog_pins.py` -> `catalogue pin check passed`
- `.venv/bin/agentest std import examples/coze_import/native/expense_bot.jsonl --map examples/coze_import/import/map.json --tools examples/langgraph_import/agents/expense_bot/tools.json --service expense_bot --out /tmp/expense_bot_coze.otlp.jsonl && .venv/bin/agentest std run --otlp /tmp/expense_bot_coze.otlp.jsonl --card examples/langgraph_import/agents/expense_bot/agent-card.json --tools examples/langgraph_import/agents/expense_bot/tools.json` -> `wrote 2 OTLP/JSON traces`, `otlp_agent: 27 pass, 6 fail (T5-001, T5-015, T5-018, T7-008, X-003, X-018)` (exit 0)
- `.venv/bin/python -m pytest -q` -> `2420 passed, 12 skipped, 1 xfailed in 145.86s (0:02:25)`
