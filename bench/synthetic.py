"""Generate the synthetic corpus: HWPX/HWP documents with known content.

Each case targets one thing that breaks HWP parsers in practice (merged
cells, nested tables, multi-paragraph cells, footnotes, reading order).
For every case this writes ``<case>.hwpx``, ``<case>.hwp`` and
``<case>.json`` (the ground truth) into ``corpus/synthetic/``.

Documents are built with python-hwpx. python-hwpx is therefore excluded from
the parsers under test. Its HWP 5.0 writer is marked experimental by its
authors, so HWP results on this corpus are reported separately.

    python -m bench.synthetic
"""

from __future__ import annotations

import base64
import json
import random
import warnings
from pathlib import Path

from hwpx import HwpxDocument

OUT = Path(__file__).resolve().parents[1] / "corpus" / "synthetic"

SENTENCES = [
    "행정안전부는 2026년부터 공공기관 문서를 개방형 형식으로 작성하도록 했다.",
    "신청 기간은 3월 2일(월)부터 3월 20일(금)까지이며, 온라인으로만 접수한다.",
    "※ 제출 서류가 미비한 경우 접수가 취소될 수 있습니다.",
    "지원 대상은 중소기업·소상공인 및 예비창업자로 한정한다.",
    "예산은 총 1,234억 원이며 전년 대비 12.5% 증가했다.",
    "「개인정보 보호법」 제15조에 따라 수집·이용에 동의해야 한다.",
    "① 사업 개요 ② 추진 일정 ③ 기대 효과 순서로 작성한다.",
    "문의: 디지털정책과(044-205-1234), 담당자 홍길동 주무관",
    "본 계획은 국무회의 심의를 거쳐 확정되었다.",
    "참고로 AI 기반 문서 처리 시범사업은 하반기에 시작된다.",
    "漢字 표기는 괄호 안에 병기한다(例: 공문서(公文書)).",
    "세부 내용은 붙임 자료를 참고하시기 바랍니다.",
]


class Case:
    """Builds one document and its ground truth at the same time."""

    def __init__(self, name: str, description: str) -> None:
        self.name = name
        self.description = description
        self.doc = HwpxDocument.new()
        self.blocks: list = []
        self.footnotes: list = []

    def heading(self, text: str, level: int = 1) -> None:
        self.doc.add_heading(text, level)
        self.blocks.append({"type": "p", "text": text, "heading_level": level})

    def para(self, text: str):
        paragraph = self.doc.add_paragraph(text)
        self.blocks.append({"type": "p", "text": text})
        return paragraph

    def footnote(self, paragraph, text: str) -> None:
        self.doc.notes.add_footnote(text, paragraph=paragraph)
        self.footnotes.append(text)

    def table(self, rows: int, cols: int, cells, merges=(), container=None, nested_in=None, nested_cell=None) -> dict:
        """cells: {(r, c): text or [paragraph, ...]}; merges: [(r1, c1, r2, c2)]."""
        table = (container or self.doc).add_table(rows, cols)
        for r1, c1, r2, c2 in merges:
            table.merge_cells(r1, c1, r2, c2)
        spans = {(r1, c1): (r2 - r1 + 1, c2 - c1 + 1) for r1, c1, r2, c2 in merges}
        covered = {
            (r, c)
            for r1, c1, r2, c2 in merges
            for r in range(r1, r2 + 1)
            for c in range(c1, c2 + 1)
            if (r, c) != (r1, c1)
        }
        truth_cells = []
        for r in range(rows):
            for c in range(cols):
                if (r, c) in covered:
                    continue
                value = cells.get((r, c), "")
                paragraphs = value if isinstance(value, list) else [value]
                if len(paragraphs) == 1:
                    table.set_cell_text(r, c, paragraphs[0])
                else:
                    table.set_cell_text(r, c, "\n".join(paragraphs), split_paragraphs=True)
                rowspan, colspan = spans.get((r, c), (1, 1))
                truth_cells.append(
                    {"row": r, "col": c, "rowspan": rowspan, "colspan": colspan, "text": " ".join(p for p in paragraphs if p)}
                )
        truth = {"type": "table", "rows": rows, "cols": cols, "cells": truth_cells}
        if nested_in is not None:
            truth["nested_in"] = nested_in
            truth["nested_cell"] = list(nested_cell)
        self.blocks.append(truth)
        return {"table": table, "truth": truth}

    def save(self) -> None:
        report = self.doc.validate()
        if report.issues:
            raise SystemExit(f"{self.name}: invalid document: {report.issues}")
        OUT.mkdir(parents=True, exist_ok=True)
        for suffix in (".hwpx", ".hwp"):
            (OUT / f"{self.name}{suffix}").unlink(missing_ok=True)
        self.doc.save(OUT / f"{self.name}.hwpx")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.doc.save(OUT / f"{self.name}.hwp", format="hwp")
        truth = {"name": self.name, "description": self.description, "blocks": self.blocks, "footnotes": self.footnotes}
        (OUT / f"{self.name}.json").write_text(json.dumps(truth, ensure_ascii=False, indent=1), encoding="utf-8")


def grid(rows, cols, fn):
    return {(r, c): fn(r, c) for r in range(rows) for c in range(cols)}


def floating_caption() -> Case:
    c = Case(
        "13_floating_caption",
        "A floating picture anchored between words has its caption after the complete paragraph",
    )
    before, after = "도서관은 겨울에도 ", "저녁까지 문을 연다."
    caption = "그림 1. 야간 개관 안내"
    paragraph = c.doc.add_paragraph(before)
    # A one-pixel grey PNG supplies the picture without an external asset.
    png = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptV"
        "AAAACklEQVR4nGMIAAAAUgBR9yHZtwAAAABJRU5ErkJggg=="
    )
    image = c.doc.media.add_image(png, "png")
    picture = paragraph.add_picture(image, width=2800, height=2000)
    picture.set_position(treat_as_char=False, horizontal_relative_to="PARA", horizontal_alignment="RIGHT")
    picture.set_caption(caption, side="BOTTOM")
    paragraph.add_run(after)

    c.blocks.extend([{"type": "p", "text": before + after}, {"type": "p", "text": caption}])
    c.para("안내문은 입구에 있다.")
    return c


def hyperlink_field() -> Case:
    c = Case(
        "15_hyperlink_field",
        "One sentence whose text runs through a hyperlink and a filled-in click-here field (누름틀)",
    )
    before, link_text = "자세한 내용은 ", "정부24 안내"
    between, field_text, after = "에서 확인하고, 담당자 ", "홍길동", "에게 문의한다."
    paragraph = c.doc.add_paragraph(before)
    paragraph.add_hyperlink("https://www.gov.kr/portal/main", link_text)
    paragraph.add_run(between)
    field = c.doc.fields.add("담당자", prompt="이름을 입력하세요", paragraph=paragraph)
    field.value = field_text
    paragraph.add_run(after)

    # The sentence is one paragraph: link label and field content stay in place.
    c.blocks.append({"type": "p", "text": before + link_text + between + field_text + after})
    c.para("문의 전화는 044-205-1234이다.")
    return c


def build() -> list:
    rng = random.Random(20261204)
    cases = []

    c = Case("01_paragraphs", "Headings and paragraphs with Korean punctuation, numbers, Hanja and circled digits")
    c.heading("2026년 디지털 행정 추진계획", 1)
    for i, sentence in enumerate(SENTENCES):
        if i % 4 == 0:
            c.heading(f"{i // 4 + 1}. 세부 과제", 2)
        c.para(sentence)
    cases.append(c)

    c = Case("02_simple_table", "A plain 5x4 table with a header row and numbers")
    c.para("다음은 분기별 실적이다.")
    header = ["구분", "1분기", "2분기", "3분기"]
    names = ["매출액", "영업이익", "순이익", "고객 수"]
    c.table(5, 4, {**{(0, j): header[j] for j in range(4)}, **{(i + 1, 0): names[i] for i in range(4)},
                   **{(i + 1, j): f"{rng.randint(100, 9999):,}" for i in range(4) for j in range(1, 4)}})
    c.para("단위는 백만 원이다.")
    cases.append(c)

    c = Case("03_colspan_header", "Two-level header with horizontally merged cells")
    cells = {(0, 0): "구분", (0, 1): "2025년", (0, 3): "2026년",
             (1, 1): "상반기", (1, 2): "하반기", (1, 3): "상반기", (1, 4): "하반기"}
    for i, name in enumerate(["서울", "부산", "대구"]):
        cells[(i + 2, 0)] = name
        for j in range(1, 5):
            cells[(i + 2, j)] = str(rng.randint(10, 99))
    c.table(5, 5, cells, merges=[(0, 0, 1, 0), (0, 1, 0, 2), (0, 3, 0, 4)])
    cases.append(c)

    c = Case("04_rowspan_groups", "Category column with vertically merged cells, as in budget tables")
    cells = {(0, 0): "분야", (0, 1): "사업명", (0, 2): "예산(억 원)"}
    groups = [("디지털", ["AI 바우처", "클라우드 전환", "데이터 댐"]), ("복지", ["돌봄 지원", "주거 급여"]), ("교육", ["디지털 교과서", "AI 튜터", "교원 연수"])]
    row = 1
    merges = []
    for group, items in groups:
        cells[(row, 0)] = group
        merges.append((row, 0, row + len(items) - 1, 0))
        for k, item in enumerate(items):
            cells[(row + k, 1)] = item
            cells[(row + k, 2)] = str(rng.randint(5, 500))
        row += len(items)
    c.table(row, 3, cells, merges=merges)
    cases.append(c)

    c = Case("05_form_layout", "Application-form layout mixing row and column spans")
    cells = {(0, 0): "신청서", (1, 0): "성명", (1, 1): "홍길동", (1, 2): "생년월일", (1, 3): "1990. 1. 1.",
             (2, 0): "주소", (2, 1): "세종특별자치시 도움6로 42", (3, 0): "연락처", (3, 1): "전화", (3, 2): "010-1234-5678",
             (4, 1): "이메일", (4, 2): "hong@example.go.kr", (5, 0): "신청 내용", (5, 1): "디지털 역량 강화 교육 수강을 신청합니다."}
    c.table(6, 4, cells, merges=[(0, 0, 0, 3), (2, 1, 2, 3), (3, 0, 4, 0), (3, 2, 3, 3), (4, 2, 4, 3), (5, 1, 5, 3)])
    cases.append(c)

    c = Case("06_multiline_cells", "Cells that contain several paragraphs")
    cells = {(0, 0): "항목", (0, 1): "내용"}
    for i in range(1, 4):
        cells[(i, 0)] = f"과제 {i}"
        cells[(i, 1)] = [SENTENCES[i], SENTENCES[i + 4], SENTENCES[i + 7]]
    c.table(4, 2, cells)
    cases.append(c)

    c = Case("07_nested_table", "A table inside a table cell")
    c.para("세부 일정은 아래 표와 같다.")
    outer = c.table(3, 2, {(0, 0): "단계", (0, 1): "내용", (1, 0): "1단계", (1, 1): "기획", (2, 0): "2단계", (2, 1): "세부 일정"})
    cell = outer["table"].cell(2, 1)
    c.table(2, 3, {(0, 0): "월", (0, 1): "작업", (0, 2): "담당", (1, 0): "3월", (1, 1): "설계", (1, 2): "개발팀"},
            container=cell, nested_in=len(c.blocks) - 1, nested_cell=(2, 1))
    cases.append(c)

    c = Case("08_empty_cells", "A sparse table with many empty cells")
    cells = {(0, 0): "번호", (0, 1): "점검 항목", (0, 2): "적합", (0, 3): "부적합", (0, 4): "비고"}
    for i in range(1, 6):
        cells[(i, 0)] = str(i)
        cells[(i, 1)] = ["전원 차단", "비상구 확보", "소화기 비치", "안전 표지", "교육 실시"][i - 1]
        cells[(i, 2 if i % 2 else 3)] = "○"
    cells[(3, 4)] = "보완 필요"
    c.table(6, 5, cells)
    cases.append(c)

    c = Case("09_footnotes", "Paragraphs with footnotes")
    p = c.para("디지털플랫폼정부 실현계획을 발표했다.")
    c.footnote(p, "2023년 4월 14일 대통령 주재 회의에서 발표")
    p = c.para("공공 초거대 AI 활용 지침을 마련한다.")
    c.footnote(p, "행정안전부·과학기술정보통신부 공동 지침")
    c.para("자세한 사항은 별도로 안내한다.")
    cases.append(c)

    c = Case("10_reading_order", "Text and tables interleaved; checks that order is kept")
    for k in range(3):
        c.para(f"{k + 1}번째 표 앞의 설명 문단이다.")
        c.table(2, 2, {(0, 0): f"표{k + 1} 항목", (0, 1): f"표{k + 1} 값", (1, 0): f"표{k + 1}-가", (1, 1): str(rng.randint(1, 99))})
        c.para(f"{k + 1}번째 표 뒤의 해설 문단이다.")
    cases.append(c)

    c = Case("11_wide_table", "A 12-column monthly table")
    months = [f"{m}월" for m in range(1, 13)]
    cells = {(0, j): months[j] for j in range(12)}
    cells.update({(1, j): str(rng.randint(100, 999)) for j in range(12)})
    c.table(2, 12, cells)
    cases.append(c)

    c = Case("12_long_document", "A long report: 240 paragraphs and 20 tables")
    for section in range(20):
        c.heading(f"제{section + 1}장 추진 현황", 1)
        for _ in range(12):
            c.para(rng.choice(SENTENCES))
        c.table(4, 3, {(0, 0): "지표", (0, 1): "목표", (0, 2): "실적",
                       **{(i, 0): f"지표 {section + 1}-{i}" for i in range(1, 4)},
                       **{(i, j): f"{rng.randint(1, 100)}%" for i in range(1, 4) for j in (1, 2)}})
    cases.append(c)

    cases.append(floating_caption())
    cases.append(hyperlink_field())

    for case in cases:
        case.save()
    return [case.name for case in cases]


if __name__ == "__main__":
    for name in build():
        print("wrote", name)
