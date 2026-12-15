# Implicit invariants — `pipen-diagram`

Scope: `pipen-diagram` diagram construction and theming. The default theme is a shared module global.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | Two `Diagram` instances have independent themes; mutating one does not affect subsequent diagrams | `pipen_diagram/diagram.py:26-189, 258-290` | counterexample found | YES — global mutable state; caching or parallel rendering would observe leaked themes | Argument: `Diagram.__init__` assigns `self.theme = THEMES['default']` (268) without copying, and `set_theme(dict)` assigns the caller's dict directly (284-285). Mutating `d1.theme['node']['shape']` changes the global default observed by a new `Diagram`. Minimized `xfail` test `test_theme_isolation_between_diagrams`. |
| INV-2 | Adding a visible edge removes any previously added hidden edge for the same node pair | `pipen_diagram/diagram.py:205-218, 316-342` | proven | No | Argument: when `has_hidden` is False, both `Group.add_edge` (212-217) and `Diagram.add_edge` (336-342) first try to discard `(node1,node2,True)` then add `(node1,node2,False)`. Passing test `test_visible_edge_replaces_hidden_edge`. |
| INV-3 | Adding a hidden edge after a visible edge leaves two entries for the same pair (the visible edge is not upgraded) | `pipen_diagram/diagram.py:205-218, 336-342` | argued-only | No | Argument: the non-hidden branch removes the hidden edge; the hidden branch only `add`s `(node1,node2,True)` (217, 342). If the same pair is later added with `has_hidden=True`, both `(_,_,False)` and `(_,_,True)` remain in the set and the dot output contains both edges. Design question — recorded here, not asserted as a failing test. |
| INV-4 | Hidden-process chains are collapsed into a single visible edge with `has_hidden=True`, and a hidden end or branch process is rejected | `pipen_diagram/entry.py:16-34, 70-90` | proven | No | Argument: `_get_mate` recurses through hidden `nexts` yielding their mates with `has_hidden=True` (26-34); `on_start` raises `ValueError` if a hidden process has no nexts or has both multiple requires and nexts (77-89). Existing suite `tests/test_diagram.py` covers diagram generation. |
| INV-5 | Diagram node/edge ordering in the generated dot/graph is deterministic across processes | `pipen_diagram/diagram.py:198-199, 231, 250, 269-273` | argued-only | YES — if diagram output is cached by content/hash, set iteration order of class objects can change | Argument: nodes and edges are stored in Python `set`s (198-199, 273) and iterated directly when emitting subgraph nodes/edges (231, 250). Set iteration order depends on object hashes (memory addresses for type objects), hence can vary across runs/processes. Argued-only from code; not reproduced within one process. |

## Details
### INV-1
- Invariant: Two `Diagram` instances have independent themes; mutating one does not affect subsequent diagrams
- Location: `pipen_diagram/diagram.py:26-189, 258-290`
- Status: **counterexample found**
- Optimization relevance: YES — global mutable state; caching or parallel rendering would observe leaked themes
- Evidence: Argument: `Diagram.__init__` assigns `self.theme = THEMES['default']` (268) without copying, and `set_theme(dict)` assigns the caller's dict directly (284-285). Mutating `d1.theme['node']['shape']` changes the global default observed by a new `Diagram`. Minimized `xfail` test `test_theme_isolation_between_diagrams`.

### INV-2
- Invariant: Adding a visible edge removes any previously added hidden edge for the same node pair
- Location: `pipen_diagram/diagram.py:205-218, 316-342`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: when `has_hidden` is False, both `Group.add_edge` (212-217) and `Diagram.add_edge` (336-342) first try to discard `(node1,node2,True)` then add `(node1,node2,False)`. Passing test `test_visible_edge_replaces_hidden_edge`.

### INV-3
- Invariant: Adding a hidden edge after a visible edge leaves two entries for the same pair (the visible edge is not upgraded)
- Location: `pipen_diagram/diagram.py:205-218, 336-342`
- Status: **argued-only**
- Optimization relevance: No
- Evidence: Argument: the non-hidden branch removes the hidden edge; the hidden branch only `add`s `(node1,node2,True)` (217, 342). If the same pair is later added with `has_hidden=True`, both `(_,_,False)` and `(_,_,True)` remain in the set and the dot output contains both edges. Design question — recorded here, not asserted as a failing test.

### INV-4
- Invariant: Hidden-process chains are collapsed into a single visible edge with `has_hidden=True`, and a hidden end or branch process is rejected
- Location: `pipen_diagram/entry.py:16-34, 70-90`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `_get_mate` recurses through hidden `nexts` yielding their mates with `has_hidden=True` (26-34); `on_start` raises `ValueError` if a hidden process has no nexts or has both multiple requires and nexts (77-89). Existing suite `tests/test_diagram.py` covers diagram generation.

### INV-5
- Invariant: Diagram node/edge ordering in the generated dot/graph is deterministic across processes
- Location: `pipen_diagram/diagram.py:198-199, 231, 250, 269-273`
- Status: **argued-only**
- Optimization relevance: YES — if diagram output is cached by content/hash, set iteration order of class objects can change
- Evidence: Argument: nodes and edges are stored in Python `set`s (198-199, 273) and iterated directly when emitting subgraph nodes/edges (231, 250). Set iteration order depends on object hashes (memory addresses for type objects), hence can vary across runs/processes. Argued-only from code; not reproduced within one process.
