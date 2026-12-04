"""openhanji."""

NAME = "openhanji"
FORMATS = ("hwpx",)
PACKAGE = "openhanji"


def convert(path, work):
    import openhanji
    from openhanji.converters import to_markdown

    return to_markdown(openhanji.open(str(path))), "markdown"
