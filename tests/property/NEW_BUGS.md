# New bugs found

## Missing f-string in hidden end-process error message

- Location: `pipen_diagram/entry.py:79-81`
- The message `"Cannot hide end process {node} from diagram."` is a plain string
  literal, so the node placeholder is never interpolated.

Minimal reproducer:

```python
from pathlib import Path
from pipen import Pipen, Proc
from pipen_diagram import PipenDiagram

class NormalProc(Proc):
    input = "a"
    output = "b:{{in.a}}"

class HiddenProc(NormalProc):
    plugin_opts = {"diagram_hide": True}

p1 = Proc.from_proc(NormalProc, input_data=[1])
p2 = Proc.from_proc(HiddenProc, requires=p1)
try:
    Pipen(
        "bug_demo",
        plugins=[PipenDiagram],
        outdir=Path("/tmp/bug_demo"),
    ).set_starts(p1).run()
except Exception as exc:
    cause = getattr(exc, "__cause__", None)
    print(cause if cause is not None else exc)
```

Expected: the error message interpolates the hidden node class, e.g.
`Cannot hide end process <class '...HiddenProc'> from diagram.`
Actual: `Cannot hide end process {node} from diagram.`
