from copy import deepcopy
import pytest

from pipen_diagram.diagram import Diagram, Group, THEMES


def test_visible_edge_replaces_hidden_edge():
    class A: pass
    class B: pass
    g = Group("g")
    g.add_edge(A, B, has_hidden=True)
    assert g.edges == {(A, B, True)}
    g.add_edge(A, B, has_hidden=False)
    assert g.edges == {(A, B, False)}


def test_set_theme_unknown_raises(tmp_path):
    d = Diagram("p", tmp_path / "a", False)
    with pytest.raises(ValueError):
        d.set_theme("no-such-theme")


@pytest.mark.xfail(strict=True, reason=(
    "Diagram.__init__ aliases THEMES['default'] instead of copying it "
    "(pipen_diagram/diagram.py:268), so mutating one diagram's theme changes "
    "the global default theme seen by all later diagrams."
))
def test_theme_isolation_between_diagrams(tmp_path):
    original = THEMES["default"]["node"]["shape"]
    try:
        d1 = Diagram("p1", tmp_path / "a", False)
        d1.theme["node"]["shape"] = "MUTATED"
        d2 = Diagram("p2", tmp_path / "b", False)
        assert d2.theme["node"]["shape"] != "MUTATED"
    finally:
        THEMES["default"]["node"]["shape"] = original
