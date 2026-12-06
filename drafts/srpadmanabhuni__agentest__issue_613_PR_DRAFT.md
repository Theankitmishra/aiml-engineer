Fixes #613

## Summary

- **`examples/README.md`**: Added index table rows for `frameworks/`, `haystack_import/`, `mcp_proxy_import/`, and `multi_agent/` matching the existing table style and keeping `pip install agentest-ai` as the first install command.
- **`examples/multi_agent/README.md`**: Added a short README starting from `pip install agentest-ai`, summarizing the clean control and seeded-defect multi-agent folders (`triage_team_clean`, `triage_team_seeded`, `handoff_chain_clean`, `handoff_chain_seeded`), and linking to `docs/packs/MULTI-AGENT.md`.
- **`changelog.d/613.md`**: Added a one-line changelog fragment noting that the published count of 165 tests is unchanged.

No example traces, `src/` files, or pack code were modified.

## Verification

- `python -m pytest -q tests/test_haystack_import.py tests/test_mcp_proxy_import.py tests/test_framework_judge_examples.py tests/test_llms_full.py` → **32 passed**
- `python -m pytest -q tests/test_changelog*` → **2 passed**
- `python scripts/check_doc_links.py` → **doc link check passed (386 files checked, 0 issue(s))**
- `python scripts/check_catalog_pins.py` → **catalogue pin check passed**
- `ruff check examples/README.md examples/multi_agent/README.md` → **All checks passed!**
- `agentest std run --agents examples/multi_agent --agent triage_team_clean --pack ma` → **10 pass, 0 fail, 3 n/a**
