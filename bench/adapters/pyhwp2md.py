"""pyhwp2md."""

NAME = "pyhwp2md"
FORMATS = ("hwp", "hwpx")
PACKAGE = "pyhwp2md"


def convert(path, work):
    from pyhwp2md import convert as to_markdown

    return to_markdown(str(path)), "markdown"
