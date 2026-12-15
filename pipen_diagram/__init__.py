"""A plugin for pipen to draw pipeline diagrams"""

from .entry import PipenDiagram

__version__ = "1.1.3"

PipenDiagram.__version__ = __version__


def __getattr__(name: str):
    if name == "diagram":
        from importlib import import_module

        module = import_module(".diagram", __name__)
        globals()[name] = module
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
