"""Summarize results/results.json into results/summary.md.

    python -m bench.report

Scores are averaged over documents where the metric applies (for example,
table scores only over documents that contain tables). A failed or timed-out
run counts as 0 for every metric of that document, so unreliable parsers are
not flattered by averaging only their successes.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
METRICS = ["text", "order", "headings", "footnotes", "table_text", "table_cells", "table_exact"]
GROUPS = [
    ("synthetic", "hwpx", "Synthetic HWPX (generated ground truth)"),
    ("synthetic", "hwp", "Synthetic HWP (experimental HWP writer, see notes)"),
    ("public", "hwpx", "Public HWPX (government press releases, reference from the document XML)"),
    ("public", "hwp", "Public HWP (government press releases, reference from Hancom's preview text)"),
]


def summarize(rows, corpus, fmt):
    subset = [r for r in rows if r["corpus"] == corpus and r["format"] == fmt]
    parsers = sorted({r["parser"] for r in subset})
    docs = sorted({r["doc"] for r in subset})
    table = []
    for parser in parsers:
        mine = [r for r in subset if r["parser"] == parser]
        ok = [r for r in mine if r["status"] == "ok"]
        line = {"parser": parser, "docs": len(mine), "ok": len(ok)}
        for metric in METRICS:
            values = []
            for r in mine:
                if r["status"] == "ok":
                    if r.get(metric) is not None:
                        values.append(r[metric])
                else:
                    # Count a failure as 0 where the metric would have applied.
                    peer = next((p for p in subset if p["doc"] == r["doc"] and p.get(metric) is not None), None)
                    if peer is not None:
                        values.append(0.0)
            line[metric] = statistics.mean(values) if values else None
        times = [r["seconds"] for r in ok if r.get("seconds") is not None]
        line["median_ms"] = 1000 * statistics.median(times) if times else None
        table.append(line)
    table.sort(key=lambda l: (-(l["table_cells"] or 0), -(l["text"] or 0)))
    return docs, table


def fmt(value, pct=True):
    if value is None:
        return "–"
    return f"{100 * value:.1f}" if pct else f"{value:,.0f}"


def render(data) -> str:
    rows = data["rows"]
    out = ["# Results", "", "Parser versions: " + ", ".join(f"{k} {v}" for k, v in sorted(data["versions"].items())), ""]
    for corpus, file_format, title in GROUPS:
        docs, table = summarize(rows, corpus, file_format)
        if not table:
            continue
        out += [f"## {title}", "", f"{len(docs)} documents. Scores in %, failures count as 0.", ""]
        out += ["| Parser | Succeeded | Text | Order | Headings | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for l in table:
            out.append(
                f"| {l['parser']} | {l['ok']}/{l['docs']} | {fmt(l['text'])} | {fmt(l['order'])} "
                f"| {fmt(l['headings'])} | {fmt(l['footnotes'])} "
                f"| {fmt(l['table_text'])} | {fmt(l['table_cells'])} | {fmt(l['table_exact'])} | {fmt(l['median_ms'], pct=False)} |"
            )
        out.append("")
    failures = [r for r in rows if r["status"] != "ok"]
    if failures:
        out += ["## Failures", "", "| Corpus | Document | Parser | Status | Error |", "|---|---|---|---|---|"]
        for r in failures:
            error = (r.get("error") or "").replace("|", "\\|")
            out.append(f"| {r['corpus']} | {r['doc']} | {r['parser']} | {r['status']} | {error[:160]} |")
        out.append("")
    return "\n".join(out)


def main():
    data = json.loads((RESULTS / "results.json").read_text(encoding="utf-8"))
    text = render(data)
    (RESULTS / "summary.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
