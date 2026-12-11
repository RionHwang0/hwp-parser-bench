"""Score a parser's output against ground truth.

Metrics (all between 0 and 1):

* ``text``: share of ground-truth paragraphs found in the output.
* ``order``: share of found paragraphs that appear in document order.
* ``headings``: share of tagged reference headings recovered as headings.
* ``footnotes``: share of footnote texts found in the output.
* ``table_cells``: share of table cells whose text appears at the right
  (row, column) of the matching output table. Positions covered by a merged
  cell count as correct when left empty or filled with the merged text, since
  Markdown has no spans and parsers legitimately choose either.
* ``table_exact``: share of tables reproduced with every cell right and the
  right shape.
* ``table_text``: share of non-empty table cells whose text appears anywhere
  in the output, whatever the layout. A parser that writes a key-value box
  as prose keeps the content but loses the grid; this separates the two.

Only *data tables* (at least two rows and two columns) are scored as tables.
Documents, press releases especially, use one-row or one-column tables as
layout boxes for titles and labels; a parser that turns those into plain text
is doing the right thing for retrieval. Text inside layout tables is scored
as ordinary paragraphs instead.

Text is compared after removing whitespace and Markdown/HTML markup, so
spacing and formatting choices do not count against a parser; only missing,
garbled or misplaced content does.
"""

from __future__ import annotations

import html
import re
from collections import Counter
from html.parser import HTMLParser
from typing import List, Optional

COVERED = object()  # grid position covered by a span in HTML output

# Real tags only: a literal "<" in text (Markdown escapes it as "\<") must not swallow
# everything up to the next ">".
_TAGS = re.compile(r"</?[A-Za-z][^<>]*>")
# Whitespace, Markdown/table markup, bullet glyphs (□ ○ ◦ ▶ …, which parsers render as
# list markers or drop) and Private Use Area characters (symbol-font bullets). Removed from
# both ground truth and output, so only real content differences count.
_NOISE = re.compile(
    "[\\s|*#`\\\\_~>\\-\u00b7\u2010-\u2015\u2022-\u2024\u2027\u2043\u30fb\u25a0-\u25ff\u2610\u2611\u27a2"
    "\ue000-\uf8ff\U000f0000-\U0010ffff]+"
)


# Markdown that carries no document text of its own: an image (``![alt](src)``, which a
# parser may place mid-sentence where the picture is anchored) goes; a link keeps only
# its label, since the URL is usually the label repeated; an autolink keeps its URL. An
# escaped bracket (``\[``) is text, not markup; an escaped parenthesis inside a URL
# (``(https://a.kr/\))``) belongs to the URL.
_MD_IMAGE = re.compile(r"(?<!\\)!\[[^\]\n]*\]\((?:\\.|[^)\s\\])*(?:\s+\"[^\"]*\")?\)")
_MD_LINK = re.compile(r"(?<!\\)\[((?:\\.|[^\]\\\n])*)\]\((?:\\.|[^)\s\\])*(?:\s+\"[^\"]*\")?\)")
_AUTOLINK = re.compile(r"<((?:https?|ftp|mailto):[^<>\s]+)>")


def norm(text: Optional[str], output: bool = False) -> str:
    """Text reduced to what is compared. ``output`` marks parser output: only there is
    ``[label](url)`` Markdown; in a document it is text (``[긴급](가칭) 신축공사``)."""
    if not text:
        return ""
    if output:
        text = _MD_IMAGE.sub("", text)
        text = _MD_LINK.sub(r"\1", text)
        text = _AUTOLINK.sub(r"\1", text)
    text = html.unescape(_TAGS.sub("", text))
    return _NOISE.sub("", text)


# --------------------------------------------------------------- headings


_HTML_HEADING_TAGS = {f"h{level}" for level in range(1, 7)}
_ATX_HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+(.*))?$")
_SETEXT_UNDERLINE = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
_CODE_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_CODE_SPAN = re.compile(r"(?<![\\`])(`+)(?!`).*?(?<!`)\1(?!`)", re.S)
_ESCAPED_TAG = re.compile(r"(?<!\\)(?:\\\\)*\\<")
_HTML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
_PARAGRAPH_BREAK = re.compile(
    r"^ {0,3}(?:[>|]|(?:[-+*]|\d{1,9}[.)])[ \t]+|</?[A-Za-z][A-Za-z0-9-]*[ \t>/])"
    r"|^[ \t]*([*_-])(?:[ \t]*\1){2,}[ \t]*$"
)
_OUTLINE_LABEL = re.compile(r"^\s*(?:\d+(?:\.\d+)*|[A-Za-z가-힣])[.)][ \t]+")


class _HeadingParser(HTMLParser):
    """Extract heading text, including text inside inline elements."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.headings: list[str] = []
        self.tag: str | None = None
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in _HTML_HEADING_TAGS:
            self.tag = tag
            self.parts.clear()
        elif tag == "br" and self.tag:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag == self.tag:
            self.headings.append("".join(self.parts))
            self.tag = None

    def handle_data(self, data):
        if self.tag:
            self.parts.append(data)

    def handle_entityref(self, name):
        self.handle_data(f"&{name};")

    def handle_charref(self, name):
        self.handle_data(f"&#{name};")


def _markdown_lines(text: str):
    """Yield output lines outside fenced and indented code."""
    fence = ""
    for line in text.splitlines():
        marker = _CODE_FENCE.fullmatch(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
        elif marker and (marker[1].startswith("~") or "`" not in marker[2]):
            fence = marker[1]
        elif not line.startswith(("    ", "\t")):
            yield line
            continue
        yield ""


def output_headings(text: str, fmt: str) -> list[str]:
    """Read ATX and setext Markdown headings and HTML h1 through h6."""
    headings = []
    if fmt == "markdown":
        text = _HTML_COMMENT.sub(lambda m: "\n" * m[0].count("\n"), "\n".join(_markdown_lines(text)))
        paragraph = []
        html_lines = []
        for line in text.splitlines():
            atx = _ATX_HEADING.fullmatch(line)
            if atx:
                headings.append(atx[1] or "")
                paragraph.clear()
                html_lines.append("")
                continue
            html_lines.append(line)
            if _SETEXT_UNDERLINE.fullmatch(line):
                if paragraph:
                    headings.append(" ".join(paragraph))
                paragraph.clear()
            elif not line.strip() or _PARAGRAPH_BREAK.match(line):
                paragraph.clear()
            else:
                paragraph.append(line)
        text = _CODE_SPAN.sub("", "\n".join(html_lines))
        text = _ESCAPED_TAG.sub("&lt;", text)
    parser = _HeadingParser()
    parser.feed(text)
    parser.close()
    return headings + parser.headings


def _heading_counts(truth: dict, output: str, fmt: str) -> tuple[int, int]:
    expected = Counter(
        value for block in truth["blocks"] if block.get("heading_level") and (value := norm(block["text"]))
    )
    if not expected:
        return 0, 0
    found: Counter[str] = Counter()
    for text in output_headings(output, fmt):
        value = norm(text, output=True)
        if value not in expected:
            # Some converters add the document's automatic outline label to the heading.
            value = norm(_OUTLINE_LABEL.sub("", text), output=True)
        found[value] += 1
    return sum((expected & found).values()), sum(expected.values())


# ----------------------------------------------------------------- tables


class _TableParser(HTMLParser):
    """Collect every <table> (nested ones too) as a grid with spans expanded."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: List[list] = []
        self.stack: List[dict] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self.stack.append({"rows": [], "row": None, "cell": None})
        elif not self.stack:
            return
        elif tag == "tr":
            self.stack[-1]["row"] = []
        elif tag in ("td", "th"):
            top = self.stack[-1]
            if top["row"] is None:
                top["row"] = []
            top["cell"] = {
                "text": [],
                "rowspan": int(attrs.get("rowspan") or 1),
                "colspan": int(attrs.get("colspan") or 1),
            }
        elif tag == "br" and self.stack[-1]["cell"] is not None:
            self.stack[-1]["cell"]["text"].append(" ")

    def handle_endtag(self, tag):
        if not self.stack:
            return
        top = self.stack[-1]
        if tag in ("td", "th") and top["cell"] is not None:
            top["row"].append(top["cell"])
            top["cell"] = None
        elif tag == "tr" and top["row"] is not None:
            top["rows"].append(top["row"])
            top["row"] = None
        elif tag == "table":
            if top["row"]:
                top["rows"].append(top["row"])
            self.stack.pop()
            self.tables.append(_expand(top["rows"]))

    def handle_data(self, data):
        if self.stack and self.stack[-1]["cell"] is not None:
            self.stack[-1]["cell"]["text"].append(data)


def _expand(rows) -> list:
    grid: dict = {}
    for r, row in enumerate(rows):
        c = 0
        for cell in row:
            while (r, c) in grid:
                c += 1
            text = "".join(cell["text"])
            for dr in range(cell["rowspan"]):
                for dc in range(cell["colspan"]):
                    grid[(r + dr, c + dc)] = text if (dr, dc) == (0, 0) else COVERED
            c += cell["colspan"]
    if not grid:
        return []
    height = max(r for r, _ in grid) + 1
    width = max(c for _, c in grid) + 1
    return [[grid.get((r, c), "") for c in range(width)] for r in range(height)]


_SEPARATOR = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?$")


def _split_row(line: str) -> list:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)]


def markdown_tables(text: str) -> list:
    tables, current = [], []
    for line in text.splitlines() + [""]:
        stripped = line.strip()
        if stripped.startswith("|"):
            if not _SEPARATOR.match(stripped):
                current.append(_split_row(stripped))
            continue
        if current:
            width = max(len(r) for r in current)
            tables.append([r + [""] * (width - len(r)) for r in current])
            current = []
    return tables


def output_tables(text: str, fmt: str) -> list:
    parser = _TableParser()
    parser.feed(text)
    tables = parser.tables
    if fmt == "markdown":
        tables = tables + markdown_tables(_TAGS.sub(lambda m: m.group(0) if m.group(0).lower().startswith("<br") else "", text))
    return tables


def _cell_matches(out, expected: str, lenient_prefix: bool) -> bool:
    if out is COVERED or out is None:
        return expected == ""
    got, want = norm(out, output=True), norm(expected)
    if got == want:
        return True
    return lenient_prefix and want != "" and got.startswith(want)


def score_table(expected: dict, grid: list, has_nested: set) -> tuple:
    """Return (correct anchor cells, total anchor cells, exact)."""
    correct = 0
    anchors = expected["cells"]
    covered_ok = True
    for cell in anchors:
        r, c = cell["row"], cell["col"]
        out = grid[r][c] if r < len(grid) and c < len(grid[r]) else None
        if _cell_matches(out, cell["text"], (r, c) in has_nested):
            correct += 1
        for dr in range(cell["rowspan"]):
            for dc in range(cell["colspan"]):
                if (dr, dc) == (0, 0):
                    continue
                rr, cc = r + dr, c + dc
                value = grid[rr][cc] if rr < len(grid) and cc < len(grid[rr]) else None
                if not (value is COVERED or value is None or norm(value, output=True) in ("", norm(cell["text"]))):
                    covered_ok = False
    shape_ok = len(grid) == expected["rows"] and all(len(row) == expected["cols"] for row in grid)
    return correct, len(anchors), bool(correct == len(anchors) and covered_ok and shape_ok)


# ----------------------------------------------------------------- document


def is_data_table(block: dict) -> bool:
    return block["type"] == "table" and block["rows"] >= 2 and block["cols"] >= 2


def score(truth: dict, output: str, fmt: str) -> dict:
    plain = norm(output, output=True)
    paragraphs = []
    for block in truth["blocks"]:
        if block["type"] == "p":
            paragraphs.append(block["text"])
        elif not is_data_table(block):
            paragraphs.extend(cell["text"] for cell in block["cells"])
    paragraphs = [text for text in paragraphs if norm(text)]
    found = in_order = 0
    position = 0
    for text in paragraphs:
        needle = norm(text)
        index = plain.find(needle, position)
        if index >= 0:
            found += 1
            in_order += 1
            position = index + len(needle)
        elif needle in plain:
            found += 1

    notes = [n for n in truth.get("footnotes", []) if norm(n)]
    notes_found = sum(1 for n in notes if norm(n) in plain)
    headings_found, headings_total = _heading_counts(truth, output, fmt)

    tables = [b for b in truth["blocks"] if is_data_table(b)]
    grids = output_tables(output, fmt)
    used: set = set()
    cells_correct = cells_total = exact = 0
    for table in tables:
        # A cell holding a nested table may also carry that table's text; accept a prefix match there.
        nested_cells = {
            tuple(block["nested_cell"])
            for block in truth["blocks"]
            if block.get("nested_in") is not None and truth["blocks"][block["nested_in"]] is table
        }
        best = (-1, 0, False, None)
        for g_index, grid in enumerate(grids):
            if g_index in used:
                continue
            c_ok, c_total, is_exact = score_table(table, grid, nested_cells)
            if c_ok > best[0]:
                best = (c_ok, c_total, is_exact, g_index)
        total = len(table["cells"])
        if best[3] is not None and best[0] > 0:
            used.add(best[3])
            cells_correct += best[0]
            exact += int(best[2])
        cells_total += total

    table_cells_text = [c["text"] for t in tables for c in t["cells"] if norm(c["text"])]
    table_text_found = sum(1 for text in table_cells_text if norm(text) in plain)

    def ratio(a, b):
        return a / b if b else None

    return {
        "text": ratio(found, len(paragraphs)),
        "order": ratio(in_order, found),
        "headings": ratio(headings_found, headings_total),
        "footnotes": ratio(notes_found, len(notes)),
        "table_cells": ratio(cells_correct, cells_total),
        "table_exact": ratio(exact, len(tables)),
        "table_text": ratio(table_text_found, len(table_cells_text)),
        "tables_expected": len(tables),
        "tables_in_output": len(grids),
    }
