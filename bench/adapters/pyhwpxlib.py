"""pyhwpxlib's HTML output."""

from ._util import console_script, run

NAME = "pyhwpxlib"
FORMATS = ("hwpx",)
PACKAGE = "pyhwpxlib"


def convert(path, work):
    out = work / "out.html"
    run([console_script("pyhwpxlib"), "hwpx2html", str(path), "-o", str(out)])
    return out.read_text(encoding="utf-8"), "html"
