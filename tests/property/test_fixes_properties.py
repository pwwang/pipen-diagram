"""Property tests derived from historical fixes in pipen-diagram.

Each test encodes a general invariant restored by one of the historical fix
commits listed in mapping.json.
"""

import asyncio
import inspect
import tempfile
import types
from functools import partial
from pathlib import Path
from unittest.mock import MagicMock

from graphviz import Digraph
from hypothesis import HealthCheck, example, given, settings, strategies as st
from panpath import CloudPath, PanPath
from pipen.utils import desc_from_docstring

from pipen_diagram import diagram as diagram_mod
from pipen_diagram.diagram import THEMES, Diagram


HYP = settings(
    max_examples=50,
    deadline=None,
    database=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)


def _make_proc_node(name, desc, doc):
    """Create a hashable Proc-like class with a controlled desc/docstring."""
    return type(
        "FakeProc",
        (),
        {"__doc__": doc, "name": name, "desc": desc},
    )


class _CloudFile:
    """Emulates an a/sync cloud file path backed by a local directory."""

    def __init__(self, path, writes):
        self.path = path
        self.writes = writes

    def write_text(self, text):
        self.writes.append((self.path, text))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(text)
        return len(text)

    async def a_write_text(self, text):
        return self.write_text(text)

    async def a_read_text(self):
        return self.path.read_text()


def _make_cloud_outprefix(root, name, writes):
    """Create a CloudPath-like prefix whose sibling/join operations are tracked."""
    base = root / "cloud" / "dir"
    fake = MagicMock(spec=CloudPath)
    fake.name = name
    fake.parent = PanPath(base)
    fake.__str__.return_value = f"cloud://bucket/dir/{name}"
    fake.with_name = lambda newname: _CloudFile(base / newname, writes)
    fake.joinpath = lambda *parts: _CloudFile(
        base / name / "/".join(str(p) for p in parts), writes
    )
    return fake, base


@HYP
@given(
    name=st.text(
        alphabet=st.characters(
            blacklist_categories=("Cs", "Cc"),
            blacklist_characters="/\\\x00",
        ),
        min_size=1,
        max_size=12,
    ).filter(lambda s: s not in (".", "..") and not s.startswith("-") and bool(s.strip())),
    savedot=st.booleans(),
    theme=st.sampled_from(sorted(THEMES)),
)
@example(name="pipeline-alpha", savedot=True, theme="default")
def test_cloud_save_writes_rendered_artifacts_to_sibling_paths(
    name, savedot, theme, tmp_path, monkeypatch
):
    """Cloud saves write DOT/SVG rendered artifacts as siblings of outprefix."""
    root = tempfile.mkdtemp(dir=tmp_path)
    monkeypatch.setattr(
        diagram_mod,
        "mkdtemp",
        partial(tempfile.mkdtemp, dir=root),
    )
    writes = []
    outprefix, base = _make_cloud_outprefix(Path(root), name, writes)
    diagram = Diagram(f"pipeline-{name}", outprefix, savedot=savedot)
    diagram.set_theme(theme)
    diagram.add_node(_make_proc_node("NODE1", "desc", "doc"), role="start")
    diagram.build()

    result = diagram.save()
    if inspect.isawaitable(result):
        asyncio.run(result)

    svg_path = base / f"{name}.svg"
    dot_path = base / f"{name}.dot"
    assert svg_path.exists()
    svg = svg_path.read_text()
    assert "<svg" in svg and "</svg>" in svg
    if savedot:
        assert dot_path.exists()
        assert "digraph" in dot_path.read_text()
    else:
        assert not dot_path.exists()

    # All cloud writes must target direct siblings of outprefix, never a
    # subdirectory created via joinpath(outprefix.name / ...).
    assert writes
    for path, _ in writes:
        assert path.parent == base
    assert not (base / name).exists()


@HYP
@given(
    desc=st.one_of(st.none(), st.text(max_size=25)),
    doc=st.text(max_size=60),
    role=st.sampled_from([None, "start", "end"]),
    in_group=st.booleans(),
    theme=st.sampled_from(sorted(THEMES)),
)
@example(
    desc=None,
    doc="Docstring summary.\n\nMore detail.",
    role="start",
    in_group=True,
    theme="default",
)
@example(
    desc="explicit desc",
    doc="Docstring summary.\n\nMore detail.",
    role=None,
    in_group=False,
    theme="default",
)
def test_node_tooltips_use_desc_or_docstring_summary(
    desc, doc, role, in_group, theme, tmp_path
):
    """Node tooltips use explicit desc or fall back to the docstring summary."""
    node = _make_proc_node("TARGETNODE", desc, doc)
    expected = desc or desc_from_docstring(node, None) or ""

    diagram = Diagram("pipeline", tmp_path / "out", savedot=False)
    diagram.set_theme(theme)
    group = types.SimpleNamespace(name="grp1") if in_group else None
    diagram.add_node(node, group=group, role=role)
    diagram.build()

    ref = Digraph()
    ref.node("TARGETNODE", tooltip=expected)
    attr = ref.body[0].split("[", 1)[1][:-2]  # tooltip="..."
    source = diagram.graph.source
    assert "TARGETNODE" in source
    assert attr in source


@HYP
@given(theme_name=st.sampled_from(sorted(THEMES)))
def test_builtin_themes_define_consistent_role_shapes(theme_name, tmp_path):
    """All built-in themes exist and define diamond starts / rectangle ends."""
    assert {"default", "dark", "fancy", "fancy_dark"} <= set(THEMES)
    required_keys = {
        "graph",
        "node",
        "edge",
        "edge_hidden",
        "start",
        "end",
        "procgroup",
    }
    for tname in sorted(THEMES):
        theme = THEMES[tname]
        assert required_keys <= set(theme)
        assert theme["start"]["shape"] == "diamond"
        assert theme["end"]["shape"] == "rectangle"

    theme = THEMES[theme_name]
    diagram = Diagram("pipeline", tmp_path / "out", savedot=False)
    diagram.set_theme(theme_name)
    start_node = _make_proc_node("STARTNODE", "start desc", "start doc")
    end_node = _make_proc_node("ENDNODE", "end desc", "end doc")
    diagram.add_node(start_node, role="start")
    diagram.add_node(end_node, role="end")
    diagram.build()

    source = diagram.graph.source
    for node_name, node, role in (
        ("STARTNODE", start_node, "start"),
        ("ENDNODE", end_node, "end"),
    ):
        tooltip = node.desc or desc_from_docstring(node, None) or ""
        ref = Digraph()
        ref.node(node_name, tooltip=tooltip, **theme[role])
        assert ref.body[0].strip() in source


@HYP
@given(
    name=st.builds(
        lambda lead, core, trail: lead + core + trail,
        st.sampled_from(["", " ", "  ", "\t", "\n"]),
        st.text(max_size=12).filter(lambda s: bool(s.strip())),
        st.sampled_from(["", " ", "  ", "\t", "\n"]),
    )
)
@example(name="  MyPipeline \t")
def test_diagram_name_is_whitespace_normalized(name, tmp_path):
    """Diagram names are stripped consistently in graph identity and label."""
    stripped = name.strip()
    assert stripped
    diagram = Diagram(name, tmp_path / "out", savedot=False)
    canonical = Diagram(stripped, tmp_path / "out", savedot=False)
    assert diagram.graph.name == stripped
    assert diagram.graph.source == canonical.graph.source
