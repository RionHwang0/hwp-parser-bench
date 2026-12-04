"""pyhwp's ``hwp5html``."""

from ._util import console_script, run

NAME = "pyhwp"
FORMATS = ("hwp",)
PACKAGE = "pyhwp"


def convert(path, work):
    out = work / "html"
    run([console_script("hwp5html"), "--output", str(out), str(path)])
    return (out / "index.xhtml").read_text(encoding="utf-8"), "html"
