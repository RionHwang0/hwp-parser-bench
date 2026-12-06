"""rhwp-python's document IR exported as Markdown."""

NAME = "rhwp-python"
FORMATS = ("hwp", "hwpx")
PACKAGE = "rhwp-python"


def convert(path, work):
    import rhwp

    return rhwp.parse(str(path)).to_ir().to_markdown(), "markdown"
