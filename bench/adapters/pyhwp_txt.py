"""pyhwp's plain-text mode: no table structure, but reads some text that hwp5html skips."""

from ._util import console_script, run

NAME = "pyhwp-txt"
FORMATS = ("hwp",)
PACKAGE = "pyhwp"


def convert(path, work):
    return run([console_script("hwp5txt"), str(path)]).stdout, "markdown"
