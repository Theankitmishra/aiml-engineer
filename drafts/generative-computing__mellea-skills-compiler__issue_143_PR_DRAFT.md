# PR Draft: Trace inline `.instruct()` helper arguments and sync KB12 lint docs (`generative-computing/mellea-skills-compiler#143`)

- **Issue:** https://github.com/generative-computing/mellea-skills-compiler/issues/143
- **Branch:** `fix/issue-143`

## Root Cause

1. In `src/mellea_skills_compiler/compile/lints.py`, `lint_raw_llm_json_parse` propagated taint across same-file helper calls using `_uses_names(argument, tainted)` for positional and keyword arguments. Because `_uses_names` only checks already-tainted variable names, passing an inline `.instruct(...)` expression directly to a helper (e.g. `h(m.instruct("x").value)` or `h(raw=m_fix.instruct("x").value)`) did not taint the callee parameter, allowing `json.loads(raw)` inside `h` to pass unflagged.
2. In `.bob/skills/mellea-fy-behaviours/SKILL.md`, `.claude/commands/mellea-fy-behaviours.md`, and `.pi/prompts/mellea-fy-behaviours.md`, the KB12 **Lint check** paragraph still stated that `raw-llm-json-parse` recognizes only "assigned `m.instruct()` results", lagging behind the actual lint behavior and `mellea-fy-validate` (which cover any `.instruct()` receiver name, assigned values, `for` loop targets, `:=` assignments, and inline `.instruct()` helper arguments).

## Summary of Changes

1. **`src/mellea_skills_compiler/compile/lints.py`:**
   - Added `_is_unparsed_raw_llm_value(node, tainted_names, json_modules, json_loaders)` sharing the boundary exclusion (`_call_name(node) != _LLM_JSON_HELPER` and `not _is_json_load_call(...)`) between `_scope_tainted_names` and same-file call argument propagation.
   - Updated `lint_raw_llm_json_parse` positional and keyword argument taint propagation to evaluate `_is_unparsed_raw_llm_value(...)` uniformly so inline `.instruct()` expressions passed to helpers are flagged while expressions already wrapped in `_parse_llm_json(...)` remain allowed.
2. **Prompt & KB documentation (`.bob/skills/`, `.claude/commands/`, `.pi/prompts/`):**
   - Updated the KB12 **Lint check** paragraph in all three `mellea-fy-behaviours` copies to match `mellea-fy-validate` (any `.instruct()` receiver name, values assigned from it, `for` loop targets, `:=` assignments, and inline `.instruct()` arguments).
   - Updated `mellea-fy-validate` across Bob, Claude, and Pi to also mention inline `.instruct()` arguments.
3. **`tests/mellea_skills_compiler/compile/test_lints.py`:**
   - Added `test_fails_direct_load_through_inline_instruct_helper_arg`, `test_fails_direct_load_through_inline_instruct_helper_kwarg`, and `test_passes_inline_parse_llm_json_helper_arg` to `TestRawLlmJsonParse`.

## Verification

- `.venv/bin/pytest tests/ -q` -> **695 passed in 11.24s** (0 failures).
- `.venv/bin/pytest tests/mellea_skills_compiler/compile/test_lints.py tests/mellea_skills_compiler/test_prompt_template_parity.py -q` -> **187 passed in 2.95s** (0 failures).

Fixes #143
