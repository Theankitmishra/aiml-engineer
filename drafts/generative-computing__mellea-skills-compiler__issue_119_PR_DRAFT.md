Fixes https://github.com/generative-computing/mellea-skills-compiler/issues/119

## Root Cause

`lint_import_soundness()` in `src/mellea_skills_compiler/compile/lints.py` already skipped `module == "mellea"` in the `ast.ImportFrom` branch (since `intermediate/mellea_api_ref.json:.modules` indexes sub-modules only), but the `ast.Import` branch did not skip `name == "mellea"`, causing plain `import mellea` (or `import mellea as m`) to fail the lint.

## Changes

- `src/mellea_skills_compiler/compile/lints.py`:
  - Accepted `name == "mellea"` in the `ast.Import` branch of `lint_import_soundness()`.
  - Verified `_is_start_session_call()` already handles `mellea.start_session(...)` via `ast.Attribute(attr="start_session")`, and no lint restricts `@generative` to bare `Name`.
- `tests/mellea_skills_compiler/compile/test_lints.py`:
  - Added `TestImportSoundness.test_plain_import_mellea_accepted` covering `import mellea`, `import mellea as m`, `@mellea.generative`, and `mellea.start_session(...)`.

## Verification

- `.venv/bin/pytest tests/ -q` → **708 passed** in 15.72s.
