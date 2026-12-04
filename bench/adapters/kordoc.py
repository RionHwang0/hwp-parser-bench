"""kordoc, through its Node CLI (installed by ``npm ci`` in ``node/``)."""

from __future__ import annotations

import json

from ._util import NODE_DIR, run

NAME = "kordoc"
FORMATS = ("hwp", "hwpx")
PACKAGE = "npm:kordoc"


def version() -> str:
    pkg = NODE_DIR / "node_modules" / "kordoc" / "package.json"
    return json.loads(pkg.read_text())["version"] if pkg.exists() else "?"


def convert(path, work):
    out = work / "out.md"
    run([str(NODE_DIR / "node_modules" / ".bin" / "kordoc"), str(path), "-o", str(out)])
    return out.read_text(encoding="utf-8"), "markdown"
