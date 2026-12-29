"""Convert HWPX documents with HwpForge's default Markdown exporter."""

NAME = "hwpforge"
FORMATS = ("hwpx",)
PACKAGE = "hwpforge"


def convert(path, work):
    from hwpforge import Document

    return Document.open(path).to_md().text, "markdown"
