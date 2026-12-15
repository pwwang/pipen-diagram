# Property tests for pipen-diagram

These tests turn historical bug fixes into general property tests for invariants
restored by the fixes: cloud-path artifact placement, node tooltip docstring
fallback, built-in theme role shapes, and diagram name normalization. See
`mapping.json` and `MAPPING.md` for the commit-to-test mapping and details.

Run from the repository root:

```bash
/home/pwwang/github/pipen-diagram/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q
```

Hypothesis uses `max_examples=50`, `deadline=None`, `database=None`, and suppresses the
function-scoped `tmp_path` health check. Tests are offline, deterministic, and order-independent.
