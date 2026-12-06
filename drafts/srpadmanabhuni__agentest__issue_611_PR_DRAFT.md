# feat(examples): add offline CrewAI `agentest.record()` example

Fixes #611
Issue: https://github.com/srpadmanabhuni/agentest/issues/611

## Root Cause / Gap

`examples/frameworks/` provided offline `agentest.record()` examples for LangGraph, OpenAI Agents SDK, and Pydantic AI against the shared refund-desk scenario (`examples/frameworks/shared/`), but lacked a matching `agentest.record()` example for CrewAI's task-output shape.

## Summary of Changes

- Added `examples/frameworks/crewai/recorded_tasks.json`: an offline recorded CrewAI task list for example order `A-1001` where the crew calls `issue_refund` without calling `lookup_order`.
- Added `examples/frameworks/crewai/judge.py` (28 lines, <= 35): maps each task's tool steps to `rec.tool(...)` and task output to `rec.answer(...)`, checks `ids="T2-001,T2-002,T2-013"` against `examples/frameworks/shared/agent-card.json` and `examples/frameworks/shared/tools.json`, and supports `--strict`.
- Updated `tests/test_framework_judge_examples.py` to include `"crewai"` in `EXAMPLES`.
- Added the `crewai/` row to `examples/frameworks/README.md`.
- Added a top-level link in `docs/integrations/crewai.md` pointing to `docs/integrations/crewai-record.md` and `examples/frameworks/crewai/`, plus the short guide in `docs/integrations/crewai-record.md`.
- Added `changelog.d/611.md` (no rule or verdict changes; published count of 165 tests is unchanged).
- Left `src/`, `examples/crewai_import/`, and `tests/test_crewai_import.py` untouched.

## Verification

- `.venv/bin/python examples/frameworks/crewai/judge.py`:
  - Exited `0` and printed `otlp_agent: 0 pass, 3 fail (T2-001, T2-002, T2-013)` with `issue_refund before ['lookup_order']`.
- `.venv/bin/python examples/frameworks/crewai/judge.py --strict`:
  - Exited `1` (`strict_exit=1`).
- `.venv/bin/pytest -q tests/test_framework_judge_examples.py`:
  - `12 passed in 1.21s`
- `.venv/bin/pytest -q tests/test_framework_judge_examples.py tests/test_no_lock_in.py tests/test_doc_links.py tests/test_check_doc_links.py tests/test_changelog_fragments.py tests/test_crewai_import.py tests/test_llms_full.py tests/test_standards_guard.py tests/test_first_use_assets.py`:
  - `144 passed in 36.34s`
- `.venv/bin/ruff check .`:
  - `All checks passed!`
- `.venv/bin/python scripts/check_doc_links.py`:
  - `doc link check passed (482 files checked, 0 issue(s))`
- `.venv/bin/python scripts/check_catalog_pins.py`:
  - `catalogue pin check passed`
