"""hwpx2md, which writes a bundle with tables in separate files."""

import re

NAME = "hwpx2md"
FORMATS = ("hwp", "hwpx")
PACKAGE = "hwpx2md"


def convert(path, work):
    from hwpx2md import bundle_document

    bundle = work / "bundle"
    bundle_document(path, output_dir=bundle)
    candidates = sorted(bundle.rglob("*.md"), key=lambda p: (p.name != "document.md", -p.stat().st_size))
    if not candidates:
        raise RuntimeError("no markdown file in bundle")
    main = candidates[0]
    text = main.read_text(encoding="utf-8")

    # Tables are written to tables/table-NNN.md and linked from the main file.
    # Inline them so the scorer sees what an LLM would get from the bundle.
    def inline(match):
        table = main.parent / "tables" / f"table-{match.group(1)}.md"
        return table.read_text(encoding="utf-8") if table.exists() else match.group(0)

    text = re.sub(r"\[table-(\d+)[^\]]*\]\(tables/table-\d+\.compact\.md\)", inline, text)
    return text, "markdown"
