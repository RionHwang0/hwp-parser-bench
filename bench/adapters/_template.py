"""Copy this file to add a parser: see CONTRIBUTING.md.

Name the copy after the parser (``my_parser.py``); files starting with ``_`` are not
loaded.
"""

NAME = "my-parser"          # shown in the results; use the project's own name
FORMATS = ("hwp", "hwpx")   # the formats the parser claims to read
PACKAGE = "my-parser"       # pip requirement, or "npm:<package>"


def convert(path, work):
    """Return ``(text, "markdown")`` or ``(text, "html")`` for one file.

    Call the parser the way its README documents, with default options. ``work`` is an
    empty directory you may write to.
    """
    import my_parser

    return my_parser.to_markdown(str(path)), "markdown"
