"""Adapters that run each parser on one file and return its text output.

Every adapter takes an input path and an empty scratch directory and returns
``(output_text, output_format)`` where the format is ``"markdown"`` or
``"html"``. Adapters call each tool the way its README documents, with
default options. The runner executes every adapter in a separate process with
a timeout, so a crash or hang only fails that one document.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, Tuple

Output = Tuple[str, str]
NODE_DIR = Path(os.environ.get("HWPBENCH_NODE_DIR", Path(__file__).resolve().parents[1] / "node"))


def _run(cmd, cwd=None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True)


def _bin(name: str) -> str:
    """Console script installed next to the current interpreter."""
    candidate = Path(sys.executable).parent / name
    return str(candidate) if candidate.exists() else name


def kordoc(path: Path, work: Path) -> Output:
    out = work / "out.md"
    _run([str(NODE_DIR / "node_modules" / ".bin" / "kordoc"), str(path), "-o", str(out)])
    return out.read_text(encoding="utf-8"), "markdown"


def unhwp(path: Path, work: Path) -> Output:
    import unhwp as lib

    return lib.to_markdown(str(path)), "markdown"


def pyhwp2md(path: Path, work: Path) -> Output:
    from pyhwp2md import convert

    return convert(str(path)), "markdown"


def hwpx2md(path: Path, work: Path) -> Output:
    from hwpx2md import bundle_document

    bundle = work / "bundle"
    bundle_document(path, output_dir=bundle)
    candidates = sorted(bundle.rglob("*.md"), key=lambda p: (p.name != "document.md", -p.stat().st_size))
    if not candidates:
        raise RuntimeError("no markdown file in bundle")
    main = candidates[0]
    text = main.read_text(encoding="utf-8")

    # Tables are written to tables/table-NNN.md and linked from the main file.
    # Inline them so the scorer sees what an LLM would get from the bundle.
    def inline(match):
        table = main.parent / "tables" / f"table-{match.group(1)}.md"
        return table.read_text(encoding="utf-8") if table.exists() else match.group(0)

    text = re.sub(r"\[table-(\d+)[^\]]*\]\(tables/table-\d+\.compact\.md\)", inline, text)
    return text, "markdown"


def airun_hwp(path: Path, work: Path) -> Output:
    _run([_bin("airun-hwp"), str(path), "-f", "markdown", "-o", str(work)])
    files = sorted(work.rglob("*.md"), key=lambda p: -p.stat().st_size)
    if not files:
        raise RuntimeError("no markdown output")
    return files[0].read_text(encoding="utf-8"), "markdown"


def openhanji(path: Path, work: Path) -> Output:
    import openhanji as lib
    from openhanji.converters import to_markdown

    return to_markdown(lib.open(str(path))), "markdown"


def pyhwpxlib(path: Path, work: Path) -> Output:
    out = work / "out.html"
    _run([_bin("pyhwpxlib"), "hwpx2html", str(path), "-o", str(out)])
    return out.read_text(encoding="utf-8"), "html"


def pyhwp(path: Path, work: Path) -> Output:
    out = work / "html"
    _run([_bin("hwp5html"), "--output", str(out), str(path)])
    html = out / "index.xhtml"
    return html.read_text(encoding="utf-8"), "html"


def pyhwp_txt(path: Path, work: Path) -> Output:
    """pyhwp's plain-text mode: no table structure, but reads some text that hwp5html skips."""
    return _run([_bin("hwp5txt"), str(path)]).stdout, "markdown"


# name -> (function, formats it claims to read)
PARSERS: Dict[str, Tuple[Callable[[Path, Path], Output], Tuple[str, ...]]] = {
    "kordoc": (kordoc, ("hwp", "hwpx")),
    "unhwp": (unhwp, ("hwp", "hwpx")),
    "pyhwp2md": (pyhwp2md, ("hwp", "hwpx")),
    "hwpx2md": (hwpx2md, ("hwp", "hwpx")),
    "airun-hwp": (airun_hwp, ("hwpx",)),
    "openhanji": (openhanji, ("hwpx",)),
    "pyhwpxlib": (pyhwpxlib, ("hwpx",)),
    "pyhwp": (pyhwp, ("hwp",)),
    "pyhwp-txt": (pyhwp_txt, ("hwp",)),
}


def run_one(name: str, path: str, work: str) -> Output:
    func, _ = PARSERS[name]
    work_dir = Path(work)
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True)
    return func(Path(path), work_dir)
