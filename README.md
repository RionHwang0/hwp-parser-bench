# hwp-parser-bench

A reproducible benchmark of open-source HWP/HWPX → Markdown parsers, measured
the way a RAG pipeline uses them: does the text come through, in order, and do
tables keep their rows and columns?

[한국어 요약](#한국어-요약) · [Write-up (Korean)](https://ai-dev.selfdeveloper01.com/posts/hwp-parser-benchmark/)

Since May 2026, Korean government systems must exchange documents as HWPX, and
at least seven open-source parsers now convert HWP/HWPX to Markdown or HTML for
LLMs. Their READMEs all say "tables supported". This benchmark checks.

## Results (2026-12-05)

### Public documents: 50 government press releases

25 HWPX files published after the HWPX mandate and 25 HWP files from before it,
downloaded from [korea.kr](https://www.korea.kr). Scores in %.

**HWPX** (reference: the document's own OWPML XML)

| Parser | Text | Table text | Table cells | Tables exact | Median ms |
|---|---|---|---|---|---|
| [unhwp](https://github.com/iyulab/unhwp) 0.24.2 | **100.0** | **100.0** | 96.9 | **98.0** | **3** |
| [kordoc](https://github.com/chrisryugj/kordoc) 4.25.41 | **100.0** | **100.0** | 90.5 | 84.0 | 321 |
| [hwpx2md](https://pypi.org/project/hwpx2md/) 0.1.0 | 96.5 | 98.9 | **99.0** | 93.6 | 11 |
| [openhanji](https://pypi.org/project/openhanji/) 0.1.0 | 96.5 | 98.9 | **99.0** | 93.6 | 13 |
| [pyhwpxlib](https://pypi.org/project/pyhwpxlib/) 0.18.3 (HTML) | 99.9 | **100.0** | 75.1 | 50.5 | 103 |
| [xberg](https://github.com/xberg-io/xberg) 1.5.5 | **100.0** | **100.0** | 72.3 | 49.5 | 6 |
| [pyhwp2md](https://pypi.org/project/pyhwp2md/) 0.1.3 | 99.2 | 98.9 | 71.5 | 47.5 | 10 |
| [airun-hwp](https://pypi.org/project/airun-hwp/) 0.3.1 | 96.5 | 98.9 | 71.5 | 47.5 | 81 |

**HWP 5.0** (reference: the preview text Hancom Office stores in every HWP file)

| Parser | Text | Median ms |
|---|---|---|
| unhwp 0.24.2 | **100.0** | **1** |
| kordoc 4.25.41 | **100.0** | 256 |
| hwpx2md 0.1.0 | 99.7 | 9 |
| xberg 1.5.5 | 98.8 | 3 |
| [pyhwp](https://github.com/mete0r/pyhwp) 0.1b15 (`hwp5html`) | 82.6 | 303 |
| pyhwp 0.1b15 (`hwp5txt`) | 44.5 | 189 |
| pyhwp2md 0.1.3 | 23.7 | 97 |

Every parser opened every file; there were no crashes or timeouts.

### Synthetic documents: 12 cases with exact ground truth

Merged header cells, row-spanning category columns, an application-form
layout, multi-paragraph cells, a nested table, empty cells, footnotes,
interleaved text and tables, a 12-column table and a 260-block report. Each
case exists as HWPX and HWP. Full tables: [results/summary.md](results/summary.md).

| Parser | HWPX table cells | HWPX tables exact | Footnotes | HWP table cells |
|---|---|---|---|---|
| kordoc | 100.0 | 100.0 | 100.0 | 100.0 |
| unhwp | 100.0 | 100.0 | 100.0 | 100.0 |
| openhanji | 100.0 | 100.0 | 0.0 | – (HWPX only) |
| hwpx2md | 95.0 | 95.0 | 0.0 | 86.8 |
| pyhwpxlib | 91.8 | 70.0 | 0.0 | – (HWPX only) |
| pyhwp2md | 91.8 | 65.0 | 0.0 | 7.8 |
| airun-hwp | 86.8 | 60.0 | 0.0 | – (HWPX only) |
| xberg | 86.8 | 65.0 | 100.0 | 95.0 |
| pyhwp (`hwp5html`) | – (HWP only) | – | 0.0 | 100.0 |

## What the numbers say

- **unhwp and kordoc are the safest defaults.** Both read HWP and HWPX,
  lost no text and kept every footnote. unhwp is a native extension and two
  orders of magnitude faster; kordoc starts a Node.js process per call but
  also handles PDF, DOCX and scanned images.
- **Three HWPX parsers drop text after soft line breaks.** In OWPML a
  Shift+Enter inside a paragraph is `<hp:t>first line<hp:lineBreak/>second
  line</hp:t>`. hwpx2md, openhanji and airun-hwp keep only the text before
  the first `<hp:lineBreak/>`, which held their text score on real press
  releases to 96.5%: lists like "붙임 1. … 2. … 3. …" lose every item after the
  first, and figures such as "평균 39.6℃" disappear from sentences.
- **Merged cells separate the field.** pyhwpxlib, pyhwp2md and airun-hwp
  ignore `colSpan`/`rowSpan`, so a two-level header like
  `구분 | 2025년 | 2026년` lands over the wrong columns and every value below
  it is misattributed. The text is all there (98.9–100% table text) but an
  LLM reading the table will pair the wrong numbers with the wrong years.
- **Fixes submitted upstream:** line breaks in
  [openhanji#6](https://github.com/sxa-lab/openhanji/pull/6) and
  [airun-hwp#1](https://github.com/chaeya/airun-hwp/pull/1), merged cells in
  [airun-hwp#2](https://github.com/chaeya/airun-hwp/pull/2). With the patches,
  openhanji scores 99.8% text and 100% exact tables on the public HWPX set,
  and airun-hwp 100% on both. hwpx2md has no public repository to send a fix to.
  [xberg](https://github.com/xberg-io/xberg) has four pull requests open
  (#3742 merged cells in HWPX, #3743 HWP table order, #3744 nested tables,
  #3746 HWP spaces swallowing text): together they bring its public HWPX
  tables to 96.9% of cells and 98.0% exact, and its HWP text to 100% in
  reading order. Two [pyhwp](https://github.com/mete0r/pyhwp) pull requests
  (#248 text inside fields, #249 footnotes) take `hwp5html` from 82.6% to
  100% text on the public HWP set and from 0% to 100% footnotes.
  Results above are for the released versions.
- **On real tables, hwpx2md and openhanji place the most cells right**
  (99.0%), apart from the line-break issue above, and **unhwp gets the most
  tables exactly right** (98.0%).
- **Layout tables are handled differently.** Press releases use one-row or
  one-column tables as title boxes. kordoc and unhwp turn some boxes into
  prose; this benchmark treats that as correct (see Scoring) and only scores
  tables with at least two rows and two columns as tables.
- **xberg reads all the text but loses table structure and order.** Its
  HWPX path shifts cells under a vertically merged cell one column left, and
  its HWP path moves every table to the end of its section (55.2% of
  paragraphs in order).
- **pyhwp's `hwp5html` drops text inside fields.** Government templates put
  the body in click-here fields (누름틀), so whole body paragraphs disappear
  (82.6% text).
- **pyhwp2md's HWP path renders whole documents as table rows**, losing
  most text and all structure (23.7% text); its HWPX path works.

## Scoring

All text comparisons remove whitespace, Markdown/HTML markup, bullet glyphs
(□ ○ ◦ ․ -) and symbol-font characters from both sides, so formatting choices
never cost points; only missing, garbled or misplaced content does. Markdown
images are dropped (a parser may place one mid-sentence where the picture is
anchored), links count as their label and autolinks as their URL. The HWPX
reference includes the text of text boxes and drawing captions, as paragraphs
after the paragraph that anchors them (in a table cell, as part of the cell).

| Metric | Meaning |
|---|---|
| Text | Share of reference paragraphs found in the output |
| Order | Share of found paragraphs that appear in document order |
| Footnotes | Share of footnote texts found |
| Table text | Share of non-empty data-table cells whose text appears anywhere |
| Table cells | Share of data-table cells at the right (row, column) of the matching output table |
| Tables exact | Share of data tables reproduced with every cell right and the right shape |

- **Data tables** have at least two rows and two columns. Text in one-row
  or one-column tables (title boxes, labels) is scored as paragraphs.
- **Merged cells:** positions covered by a span count as correct when left
  empty or filled with the merged text, because Markdown has no spans.
  HTML output with `rowspan`/`colspan` is expanded before comparison.
- **Nested tables** are scored as separate tables; the cell that holds one
  may also contain its text.
- **Failures** count as 0 for every metric of that document.
- **Time** is the median of a second, warm call per document inside a fresh
  process; for kordoc it includes starting Node.js, as in normal CLI use.

### References

- **Synthetic:** ground truth is written by the generator and verified
  against the documents' XML ([`bench/synthetic.py`](bench/synthetic.py)).
- **Public HWPX:** paragraphs, tables (with spans) and footnotes are read
  from `Contents/section*.xml` ([`bench/reference.py`](bench/reference.py)).
  Text in drawing objects (text boxes) is not part of the reference.
- **Public HWP:** HWP 5.0 is a binary format with no independent reader, so
  the reference is the `PrvText` stream Hancom Office writes when saving. It
  covers only the start of each document and has no table structure, so HWP
  files are scored on text only.

## Limitations

- The synthetic HWP files come from python-hwpx's HWP 5.0 writer, which its
  authors mark experimental. kordoc, unhwp and pyhwp read them perfectly, so
  they are well-formed enough to separate parsers, but they are not Hancom
  output. Public HWP results do not have this caveat.
- The 25 public HWP files lean towards the agriculture ministry and RDA,
  whose releases dominated the pages sampled. The HWPX set comes from more
  than ten agencies.
- Press releases are short, table-heavy documents. Long reports, forms with
  fields, equations and drawings are not covered yet.
- Default options throughout; some parsers have flags that may change results.
- python-hwpx builds the synthetic corpus, so it is not benchmarked.

Corrections are welcome. If a parser is configured wrongly here, please open
an issue or a pull request against its adapter in [`bench/adapters/`](bench/adapters/).

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
(cd node && npm ci)

python -m bench.synthetic                 # write corpus/synthetic/
python -m bench.collect_public --from-manifest   # download the 50 public files (SHA-256 checked)
python -m bench.run                       # run all parsers, save outputs and results.json
python -m bench.report                    # write results/summary.md
```

Outputs of every parser for every document are kept under `results/outputs/`
after a run, so any score can be checked by hand.

## Add your parser

Each parser is one small file in [`bench/adapters/`](bench/adapters/). Copy
[`_template.py`](bench/adapters/_template.py), fill in four lines and a
`convert()` function, then run only your parser:

```bash
python -m bench.run --parsers my-parser   # other parsers' results are kept
python -m bench.report
```

Open a pull request with the adapter, the requirement line and the updated
`results/`. Parser authors are especially welcome; see
[CONTRIBUTING.md](CONTRIBUTING.md) for details, including how to propose test
documents.

## License

Code: MIT. Public documents are not redistributed; `corpus/public/manifest.json`
lists their korea.kr sources (Korea Open Government License) and checksums.

---

## 한국어 요약

공개된 HWP/HWPX → Markdown 파서 9종을 RAG 관점에서 비교했습니다. 대상은 실제 정부 보도자료 50건(HWPX 25, HWP 25)과 정답이 있는 합성 문서 12종입니다.

- **unhwp와 kordoc이 가장 무난합니다.** HWP와 HWPX를 모두 읽고, 본문 누락이 없고, 각주도 보존합니다. unhwp는 매우 빠르고(문서당 1~3ms), kordoc은 PDF·DOCX·스캔 이미지까지 처리합니다.
- **HWPX 파서 3종(hwpx2md, openhanji, airun-hwp)은 문단 안 줄바꿈(Shift+Enter) 뒤의 글자를 버립니다.** 실제 보도자료에서 본문 재현율이 96.5%에 그쳤습니다. "붙임 1. … 2. … 3. …" 목록이 첫 항목만 남는 식입니다.
- **병합 셀을 무시하는 파서(pyhwpxlib, pyhwp2md, airun-hwp)는** 2단 머리글 표에서 값이 엉뚱한 열에 붙습니다. 글자는 다 남아 있어도 LLM은 잘못된 숫자를 잘못된 연도와 짝지어 읽게 됩니다.
- **실제 표에서 칸을 가장 정확히 놓는 것은 hwpx2md와 openhanji(셀 99.0%)이고, 표 전체가 정답과 똑같은 비율은 unhwp가 가장 높습니다(98.0%).** hwpx2md와 openhanji에는 위의 줄바꿈 문제가 있습니다.

- **xberg는 글자는 다 읽지만 표 구조와 순서를 잃습니다.** HWPX에서는 세로 병합 셀 아래 칸이 왼쪽으로 밀리고, HWP에서는 표가 구역 끝으로 몰립니다. 고친 PR 4건을 올려 두었습니다.
- **pyhwp `hwp5html`은 누름틀 안의 글자를 버립니다.** 정부 서식은 본문을 누름틀에 넣는 경우가 많아 본문 문단이 통째로 빠집니다(82.6%). 고친 PR을 올려 두었습니다.

채점 방식, 정답 생성 방법, 한계는 위 영문 본문에 있습니다. 설정이 잘못된 파서가 있으면 이슈나 PR로 알려 주세요.

**파서를 직접 추가해 주세요.** 파서 하나가 [`bench/adapters/`](bench/adapters/)의 작은 파일 하나입니다. [`_template.py`](bench/adapters/_template.py)를 복사해 채우고 `python -m bench.run --parsers 내-파서`로 내 파서만 돌린 뒤 PR을 보내면 됩니다. 자세한 방법은 [CONTRIBUTING.md](CONTRIBUTING.md)에 있습니다.
