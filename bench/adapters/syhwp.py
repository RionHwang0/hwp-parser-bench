"""Render HWP and HWPX through syhwp's Markdown API."""

NAME = "syhwp"
FORMATS = ("hwp", "hwpx")
PACKAGE = "syhwp"


def convert(path, work):
    import syhwp

    return syhwp.extract_markdown(str(path)), "markdown"
