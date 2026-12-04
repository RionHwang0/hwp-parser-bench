"""unhwp's Python binding."""

NAME = "unhwp"
FORMATS = ("hwp", "hwpx")
PACKAGE = "unhwp"


def convert(path, work):
    import unhwp

    return unhwp.to_markdown(str(path)), "markdown"
