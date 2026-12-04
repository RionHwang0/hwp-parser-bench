"""airun-hwp's CLI."""

from ._util import console_script, run

NAME = "airun-hwp"
FORMATS = ("hwpx",)
PACKAGE = "airun-hwp"


def convert(path, work):
    run([console_script("airun-hwp"), str(path), "-f", "markdown", "-o", str(work)])
    files = sorted(work.rglob("*.md"), key=lambda p: -p.stat().st_size)
    if not files:
        raise RuntimeError("no markdown output")
    return files[0].read_text(encoding="utf-8"), "markdown"
