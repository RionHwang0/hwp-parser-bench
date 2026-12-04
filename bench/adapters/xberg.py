"""xberg (formerly kreuzberg), Markdown output with OCR off."""

import asyncio

NAME = "xberg"
FORMATS = ("hwp", "hwpx")
PACKAGE = "xberg"


def convert(path, work):
    import xberg

    config = xberg.ExtractionConfig(output_format="markdown", disable_ocr=True, use_cache=False)
    source = xberg.ExtractInput(kind="bytes", bytes=path.read_bytes(), filename=path.name)
    result = asyncio.run(xberg.extract(source, config=config))
    return result.results[0].content, "markdown"
