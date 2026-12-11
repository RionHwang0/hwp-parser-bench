import unittest

from bench.report import summarize
from bench.score import score


def reference(*headings):
    return {"blocks": [{"type": "p", "text": text, "heading_level": 2} for text in headings]}


class HeadingScoreTests(unittest.TestCase):
    def test_markdown_headings_and_html_in_markdown(self):
        truth = reference("추진 계획", "내용 요약", "A & B")
        output = "   ### **추진 계획** ###\n\n[내용](url) 요약\n===\n\n<h1>A &amp; <em>B</em></h1>"
        self.assertEqual(score(truth, output, "markdown")["headings"], 1)

    def test_html_headings_are_structural(self):
        truth = reference("첫째", "둘째", "셋째")
        output = '<H6 class="heading">첫째</H6><p>둘째</p>\n# 셋째'
        scores = score(truth, output, "html")
        self.assertEqual(scores["headings"], 1 / 3)
        self.assertEqual(scores["text"], 1)
        self.assertEqual(scores["order"], 1)

    def test_outline_prefix_does_not_replace_heading_text(self):
        truth = reference("추진계획", "1. 세부 과제", "다음 단계")
        output = "# 1. 추진계획\n## 가. 1. 세부 과제\n# 다음 단계에 대한 소개"
        self.assertEqual(score(truth, output, "markdown")["headings"], 2 / 3)

    def test_plain_text_comments_and_code_are_not_headings(self):
        truth = reference("Title")
        cases = [
            "Title", "**Title**", "#Title", "####### Title", "    # Title",
            "```md\n# Title\n<h1>Title</h1>\n```", "~~~\n# Title\n~~~~",
            "`<h1>Title</h1>`", r"\<h1>Title\</h1>", "<!--\n# Title\n-->",
        ]
        for output in cases:
            with self.subTest(output=output):
                self.assertEqual(score(truth, output, "markdown")["headings"], 0)

    def test_one_output_heading_covers_one_reference_occurrence(self):
        for output in ["# Title\n\nTitle", "# <h1>Title</h1>"]:
            with self.subTest(output=output):
                self.assertEqual(score(reference("Title", "Title"), output, "markdown")["headings"], 0.5)

    def test_legacy_truth_has_no_heading_score(self):
        truth = {"blocks": [{"type": "p", "text": "Title"}]}
        self.assertIsNone(score(truth, "# Title", "markdown")["headings"])

    def test_report_averages_only_applicable_documents(self):
        rows = [
            {"doc": "with_headings", "parser": "a", "status": "ok", "headings": 0.75},
            {"doc": "without_headings", "parser": "a", "status": "ok"},
            {"doc": "with_headings", "parser": "b", "status": "error"},
            {"doc": "without_headings", "parser": "b", "status": "ok", "headings": None},
        ]
        for row in rows:
            row.update(corpus="synthetic", format="hwpx")
        _, summary = summarize(rows, "synthetic", "hwpx")
        self.assertEqual({row["parser"]: row["headings"] for row in summary}, {"a": 0.75, "b": 0.0})
