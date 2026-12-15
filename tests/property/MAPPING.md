# Commit-to-test mapping: pipen-diagram

- Repo: `pipen-diagram`
- Branch: `property-tests`
- Base: `origin/master`
- Command: `/home/pwwang/github/pipen-diagram/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- Test count: 4

## Tests

### `tests/property/test_fixes_properties.py::test_cloud_save_writes_rendered_artifacts_to_sibling_paths`

- **Invariant:** Saving a Diagram to a cloud output prefix writes DOT (when savedot) and rendered SVG artifacts to sibling paths named via with_name(outprefix.name + suffix), never into a joinpath subdirectory.
- **Primary fix:** `ce250543c762dc5acb20ee1a252bf85c6d847134`
- **Pre-fix commit:** `9f02db71df5088dfc958746086e0dbef1bef8525`
- **Pre-fix buggy behaviour the test should expose:** At the pre-fix commit 9f02db7 the DOT artifact for a cloud prefix was written through self.outprefix.joinpath(f"{outprefix.name}.dot") (nested under a directory named like the outprefix) instead of self.outprefix.with_name(f"{outprefix.name}.dot"), and SVG content was read from a derived path rather than the file returned by graph.render; the earlier parent 8aa6cb2 likewise used joinpath for the cloud SVG path. The test expects sibling artifacts and no nested subdirectory writes, so it exposes the wrong cloud output paths.
- **Related commits:** `9f02db71df5088dfc958746086e0dbef1bef8525`, `ce250543c762dc5acb20ee1a252bf85c6d847134`

### `tests/property/test_fixes_properties.py::test_node_tooltips_use_desc_or_docstring_summary`

- **Invariant:** Every node tooltip in the built DOT equals its explicit desc if set, otherwise the summary derived from its docstring, otherwise the empty string, consistently across normal, start and end roles and process groups.
- **Primary fix:** `0f3e9323809bf184436f009b154facb05eb33992`
- **Pre-fix commit:** `210ac5990b9a3700ff1243957c96b8a76d6d6ba8`
- **Pre-fix buggy behaviour the test should expose:** Before 0f3e932, Diagram and Group node tooltips were computed as node.desc or "" only. A node with desc=None (or empty) and a docstring therefore rendered tooltip="" instead of the docstring summary returned by pipen.utils.desc_from_docstring.
- **Related commits:** `0f3e9323809bf184436f009b154facb05eb33992`

### `tests/property/test_fixes_properties.py::test_builtin_themes_define_consistent_role_shapes`

- **Invariant:** All built-in themes (default, dark, fancy, fancy_dark) exist with the full theme schema and render start nodes with shape diamond and end nodes with shape rectangle.
- **Primary fix:** `210ac5990b9a3700ff1243957c96b8a76d6d6ba8`
- **Pre-fix commit:** `77f17623c6d6a42da8896f47f8398a0597e9c36b`
- **Pre-fix buggy behaviour the test should expose:** Before 210ac599, THEMES contained only default and dark (no fancy or fancy_dark), and start/end roles used shapes Mdiamond/Msquare instead of diamond/rectangle. The test asserts the complete built-in theme set, required theme keys, and diamond/rectangle role shapes.
- **Related commits:** `210ac5990b9a3700ff1243957c96b8a76d6d6ba8`

### `tests/property/test_fixes_properties.py::test_diagram_name_is_whitespace_normalized`

- **Invariant:** Diagram strips leading and trailing whitespace from its name consistently in both graph identity and label so Diagram(name) and Diagram(name.strip()) produce identical graphs.
- **Primary fix:** `210ac5990b9a3700ff1243957c96b8a76d6d6ba8`
- **Pre-fix commit:** `77f17623c6d6a42da8896f47f8398a0597e9c36b`
- **Pre-fix buggy behaviour the test should expose:** Before 210ac599, Diagram passed the unstripped name to Digraph(name) and used label=f"{name}\n ", so names with leading or trailing whitespace produced a graph name and label that differed from Diagram(name.strip()) instead of being normalized consistently.
- **Related commits:** `210ac5990b9a3700ff1243957c96b8a76d6d6ba8`

## All fix commits

| SHA | Date | Module | Subject | Test / Reason |
| --- | --- | --- | --- | --- |
| `ce250543c762dc5acb20ee1a252bf85c6d847134` | 2025-03-04 | `pipen_diagram/diagram.py` | fix: update path handling for rendered SVG and DOT files in Diagram class | `tests/property/test_fixes_properties.py::test_cloud_save_writes_rendered_artifacts_to_sibling_paths` |
| `9f02db71df5088dfc958746086e0dbef1bef8525` | 2025-03-04 | `pipen_diagram/diagram.py` | fix: correct cloud path handling for SVG output in Diagram class | `tests/property/test_fixes_properties.py::test_cloud_save_writes_rendered_artifacts_to_sibling_paths` |
| `0f3e9323809bf184436f009b154facb05eb33992` | 2023-08-07 | `pipen_diagram/diagram.py` | 🐛 Fix tooltip of nodes | `tests/property/test_fixes_properties.py::test_node_tooltips_use_desc_or_docstring_summary` |
| `210ac5990b9a3700ff1243957c96b8a76d6d6ba8` | 2023-08-07 | `pipen_diagram/diagram.py` | ✨ Fix end node to be sqaure and add fancy theme | `tests/property/test_fixes_properties.py::test_builtin_themes_define_consistent_role_shapes` |
| `1a6271e4d045b9fbb338f4a0af16c9631df21d66` | 2023-04-15 | `-` | ✅ Fix tests | tests only - test updates and pyproject test dependency config; no library runtime change |

## New bugs discovered

While writing these tests a bug in the current code was found and is documented with a minimal reproducer in `tests/property/NEW_BUGS.md`; library code was not patched here:

- Missing f-string in hidden end-process error message

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_fixes_properties.py::test_cloud_save_writes_rendered_artifacts_to_sibling_paths` | `9f02db71df5088dfc958746086e0dbef1bef8525` | errored at pre-fix | E   ModuleNotFoundError: No module named 'yunpath' |
| `tests/property/test_fixes_properties.py::test_node_tooltips_use_desc_or_docstring_summary` | `210ac5990b9a3700ff1243957c96b8a76d6d6ba8` | failed (assertion) at pre-fix | E       desc=None, |
| `tests/property/test_fixes_properties.py::test_builtin_themes_define_consistent_role_shapes` | `77f17623c6d6a42da8896f47f8398a0597e9c36b` | failed (assertion) at pre-fix | E     'fancy_dark' |
| `tests/property/test_fixes_properties.py::test_diagram_name_is_whitespace_normalized` | `77f17623c6d6a42da8896f47f8398a0597e9c36b` | failed (assertion) at pre-fix | E     +   MyPipeline |

Summary: 4 mapped tests; errored: 1, failed (assertion): 3.
