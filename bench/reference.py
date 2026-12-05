"""Reference content of an HWPX file, read straight from its OWPML XML.

HWPX is a ZIP of XML parts. Body text lives in ``Contents/section*.xml`` as
``<hp:t>`` runs inside ``<hp:p>`` paragraphs; tables are ``<hp:tbl>`` with
``<hp:tc>`` cells that carry their grid address (``<hp:cellAddr>``) and span
(``<hp:cellSpan>``). Reading these elements directly gives the document's
content independent of any parser under test. It is used to

* check that the synthetic ground truth matches the generated files, and
* score real-world HWPX documents, which have no hand-made ground truth.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _run_text(element) -> str:
    """Text of <hp:t> runs directly under this paragraph (not in nested objects)."""
    parts = []
    for run in element.iter():
        if _local(run.tag) != "t":
            continue
        parts.append("".join(run.itertext()))
    return "".join(parts)


def _paragraph_text(p) -> str:
    """Text of a paragraph, excluding tables and notes nested inside its runs."""
    parts = []

    def walk(node):
        for child in node:
            name = _local(child.tag)
            if name in ("tbl", "footNote", "endNote", "subList"):
                continue
            if name == "t":
                parts.append("".join(child.itertext()))
            else:
                walk(child)

    walk(p)
    return "".join(parts)


def _box_texts(p) -> list:
    """Paragraph texts of the text boxes (``<hp:drawText>``) and drawing captions anchored in
    a paragraph, outside its tables and notes, in document order. Parsers write them either
    inline or as paragraphs after the anchor; both read the same once whitespace is gone."""
    texts = []

    def walk(node, in_drawing=False):
        for child in node:
            name = _local(child.tag)
            if name in ("tbl", "footNote", "endNote"):
                continue
            if name == "drawText" or (name == "caption" and in_drawing):
                for q in child.iter(f"{HP}p"):
                    text = _paragraph_text(q).strip()
                    if text:
                        texts.append(text)
                continue
            if name == "subList":
                continue
            walk(child, in_drawing or name in ("rect", "ellipse", "polygon", "curve", "arc", "container", "pic", "line", "connectLine", "textart"))

    walk(p)
    return texts


def _cell(tc) -> dict:
    addr = tc.find(f"{HP}cellAddr")
    span = tc.find(f"{HP}cellSpan")
    sub = tc.find(f"{HP}subList")
    texts = []
    if sub is not None:
        for p in sub.findall(f"{HP}p"):
            text = _paragraph_text(p).strip()
            if text:
                texts.append(text)
            texts.extend(_box_texts(p))
    return {
        "row": int(addr.get("rowAddr")),
        "col": int(addr.get("colAddr")),
        "rowspan": int(span.get("rowSpan", 1)) if span is not None else 1,
        "colspan": int(span.get("colSpan", 1)) if span is not None else 1,
        "text": " ".join(texts),
    }


def _table(tbl) -> dict:
    cells = [_cell(tc) for tr in tbl.findall(f"{HP}tr") for tc in tr.findall(f"{HP}tc")]
    return {"type": "table", "rows": int(tbl.get("rowCnt")), "cols": int(tbl.get("colCnt")), "cells": cells}


def extract(path: Path) -> dict:
    """Return {"blocks": [...], "footnotes": [...], "all_text": str} for an HWPX file."""
    blocks: list = []
    footnotes: list = []
    all_text: list = []
    with zipfile.ZipFile(path) as zf:
        sections = sorted(
            (n for n in zf.namelist() if re.fullmatch(r"Contents/section\d+\.xml", n)),
            key=lambda n: int(re.search(r"(\d+)", n).group(1)),
        )
        for name in sections:
            root = ET.fromstring(zf.read(name))

            def visit_paragraph(p, nested_in=None):
                text = _paragraph_text(p).strip()
                if text and nested_in is None:
                    blocks.append({"type": "p", "text": text})
                if nested_in is None:
                    blocks.extend({"type": "p", "text": box} for box in _box_texts(p))
                for node in p.iter():
                    tag = _local(node.tag)
                    if tag in ("footNote", "endNote"):
                        note = " ".join(_paragraph_text(q).strip() for q in node.iter(f"{HP}p")).strip()
                        if note:
                            footnotes.append(note)
                # Tables directly inside this paragraph (not inside cells of those tables).
                for tbl in _direct_tables(p):
                    visit_table(tbl, nested_in)

            def visit_table(tbl, nested_in, nested_cell=None):
                truth = _table(tbl)
                if nested_in is not None:
                    truth["nested_in"] = nested_in
                    truth["nested_cell"] = nested_cell
                blocks.append(truth)
                index = len(blocks) - 1
                for tr in tbl.findall(f"{HP}tr"):
                    for tc in tr.findall(f"{HP}tc"):
                        sub = tc.find(f"{HP}subList")
                        if sub is None:
                            continue
                        addr = tc.find(f"{HP}cellAddr")
                        cell = [int(addr.get("rowAddr")), int(addr.get("colAddr"))]
                        for p in sub.findall(f"{HP}p"):
                            for inner in _direct_tables(p):
                                visit_table(inner, index, cell)

            for p in root.findall(f"{HP}p"):
                visit_paragraph(p)
            all_text.append(" ".join("".join(t.itertext()) for t in root.iter(f"{HP}t")))
    return {"blocks": blocks, "footnotes": footnotes, "all_text": " ".join(all_text)}


def _direct_tables(p):
    """<hp:tbl> elements in a paragraph's runs, not those nested in table cells."""
    found = []

    def walk(node):
        for child in node:
            name = _local(child.tag)
            if name == "tbl":
                found.append(child)
            elif name in ("subList",):
                continue
            else:
                walk(child)

    walk(p)
    return found


def extract_hwp_preview(path: Path) -> dict:
    """Reference text for an HWP 5.0 file from its ``PrvText`` stream.

    Hancom Office writes a plain-text preview of the start of the document
    into every HWP file it saves (UTF-16, table cells wrapped in ``<...>``).
    It covers only the first part of the document, but it is produced by
    Hancom itself, so it is independent of every parser under test. Each line
    or cell fragment of at least four characters becomes a paragraph to look
    for; tables are not scored on HWP files.
    """
    import olefile

    with olefile.OleFileIO(str(path)) as ole:
        if not ole.exists("PrvText"):
            return {"blocks": [], "footnotes": [], "all_text": ""}
        text = ole.openstream("PrvText").read().decode("utf-16-le", "replace").rstrip("\x00")
    pieces = [p.strip() for p in re.split(r"[\r\n<>]+", text)]
    # The preview is cut at a fixed length; drop the last fragment, which may be truncated.
    pieces = [p for p in pieces if len(re.sub(r"\s", "", p)) >= 4][:-1]
    return {"blocks": [{"type": "p", "text": p} for p in pieces], "footnotes": [], "all_text": text}
