# hwp-parser-bench

A reproducible benchmark of open-source HWP/HWPX → Markdown parsers, measured
the way a RAG pipeline uses them: does the text come through, in order, and do
tables keep their rows and columns?

[한국어 요약](#한국어-요약) · [Write-up (Korean)](https://ai-dev.selfdeveloper01.com/posts/hwp-parser-benchmark/)

Since May 2026, Korean government systems must exchange documents as HWPX, and
at least seven open-source parsers now convert HWP/HWPX to Markdown or HTML for
LLMs. Their READMEs all say "tables supported". This benchmark checks.

## Results (2026-12-05)

### Public documents: 198 government press releases

105 HWPX and 93 HWP files attached to press releases on
[korea.kr](https://www.korea.kr), collected from its press-release listing in
two passes (newest releases, then older pages for HWP). The second pass added
the harder layouts: nested tables, text boxes, table captions, equations and
filled-in forms. Scores in %.

**HWPX** (reference: the document's own OWPML XML)

| Parser | Text | Table text | Table cells | Tables exact | Median ms |
|---|---|---|---|---|---|
| [unhwp](https://github.com/iyulab/unhwp) 0.24.2 | **100.0** | **100.0** | 99.3 | **99.5** | **2** |
| [kordoc](https://github.com/chrisryugj/kordoc) 4.25.41 | **100.0** | **100.0** | 95.1 | 88.9 | 373 |
| [rhwp-python](https://github.com/DanMeon/rhwp-python) 0.8.1 | 99.5 | 99.9 | **99.8** | 98.8 | 5 |
| [openhanji](https://pypi.org/project/openhanji/) 0.1.0 | 95.8 | 99.3 | 99.4 | 92.3 | 12 |
| [hwpx2md](https://pypi.org/project/hwpx2md/) 0.1.0 | 95.7 | 99.0 | 98.7 | 91.7 | 8 |
| [pyhwpxlib](https://pypi.org/project/pyhwpxlib/) 0.18.3 (HTML) | 99.8 | **100.0** | 82.5 | 55.5 | 105 |
| [xberg](https://github.com/xberg-io/xberg) 1.5.5 | 99.9 | 99.9 | 81.7 | 55.4 | 5 |
| [pyhwp2md](https://pypi.org/project/pyhwp2md/) 0.1.3 | 98.6 | 99.3 | 81.1 | 51.8 | 7 |
| [airun-hwp](https://pypi.org/project/airun-hwp/) 0.3.1 | 95.6 | 99.3 | 81.1 | 51.8 | 86 |

**HWP 5.0** (reference: the preview text Hancom Office stores in every HWP file)

| Parser | Text | Median ms |
|---|---|---|
| kordoc 4.25.41 | **99.6** | 271 |
| rhwp-python 0.8.1 | 98.9 | 3 |
| unhwp 0.24.2 | 98.6 | **1** |
| hwpx2md 0.1.0 | 98.3 | 9 |
| xberg 1.5.5 | 96.0 | 3 |
| [pyhwp](https://github.com/mete0r/pyhwp) 0.1b15 (`hwp5html`) | 90.2 | 296 |
| pyhwp 0.1b15 (`hwp5txt`) | 41.9 | 195 |
| pyhwp2md 0.1.3 | 8.3 | 100 |

No parser crashed. pyhwp's `hwp5html` ran past the 120-second limit on 3 HWP
files, which count as 0. On the distribution document (배포용), kordoc, rhwp-python
and pyhwp's `hwp5html` recovered all the reference paragraphs. Several parsers
returned only Hancom's "newer viewer needed" notice. One file's
stored preview text mixes in an earlier draft, which costs every parser the
same third of that file.

### Synthetic documents: 14 cases with exact ground truth

Merged header cells, row-spanning category columns, an application-form
layout, multi-paragraph cells, a nested table, empty cells, footnotes,
interleaved text and tables, a 12-column table, a 260-block report, a floating
picture with a caption, and a sentence that carries a hyperlink and a click-here
(누름틀) field. Each case exists as HWPX and HWP. Full tables: [results/summary.md](results/summary.md).

| Parser | HWPX table cells | HWPX tables exact | Footnotes | HWP table cells |
|---|---|---|---|---|
| kordoc | 100.0 | 100.0 | 100.0 | 100.0 |
| unhwp | 100.0 | 100.0 | 100.0 | 100.0 |
| openhanji | 100.0 | 100.0 | 0.0 | – (HWPX only) |
| rhwp-python | 95.0 | 95.0 | 100.0 | 95.0 |
| hwpx2md | 95.0 | 95.0 | 0.0 | 86.8 |
| pyhwpxlib | 91.8 | 70.0 | 0.0 | – (HWPX only) |
| pyhwp2md | 91.8 | 65.0 | 0.0 | 7.8 |
| airun-hwp | 86.8 | 60.0 | 0.0 | – (HWPX only) |
| xberg | 86.8 | 65.0 | 100.0 | 95.0 |
| pyhwp (`hwp5html`) | – (HWP only) | – | 0.0 | 100.0 |

### Check floating-caption reading order before a release

A picture is anchored between `도서관은 겨울에도` and `저녁까지 문을 연다.` in
the same paragraph. The picture floats on the right. A reader should get the
complete sentence, then the caption `그림 1. 야간 개관 안내`, then the next
paragraph (`안내문은 입구에 있다.`). Both files are generated from the same case.

[HWP fixture](corpus/synthetic/13_floating_caption.hwp) · [HWPX fixture](corpus/synthetic/13_floating_caption.hwpx) · [Expected paragraphs](corpus/synthetic/13_floating_caption.json)

From the repository root, run your installed parser on each file. This example
uses the OpenDocKit CLI. The check uses Python's standard library and returns
a nonzero exit status when a paragraph is missing, interrupted or out of order.

```bash
(
  set -e
  fixture=corpus/synthetic/13_floating_caption
  out=$(mktemp -d)
  trap 'rm -r "$out"' EXIT
  for ext in hwp hwpx; do
    opendockit "$fixture.$ext" > "$out/$ext.md"
    python -m bench.check "$fixture.json" "$out/$ext.md"
  done
)
```

To reproduce either revision with uv, set `rev` to the full commit SHA and
use `uvx --python 3.12 --from "git+https://github.com/hyeonsang010716/OpenDocKit.git@$rev" opendockit`
in place of `opendockit` in the loop.

The parent of OpenDocKit's fix produced `text=0.667 order=1.000` for both
files. Only the caption and final paragraph matched. After the fix, all three
paragraphs matched in order (`text=1.000 order=1.000`).
[Before](https://github.com/hyeonsang010716/OpenDocKit/commit/5f1f609b925b2bd7902d6ddd5e923b051930811f) · [After](https://github.com/hyeonsang010716/OpenDocKit/commit/bc26477dd9220ed92e3efbb75fe111401df29c2c) · [Upstream report and fix](https://github.com/hyeonsang010716/OpenDocKit/pull/270)

## What the numbers say

- **unhwp and kordoc are the safest defaults.** Both read HWP and HWPX,
  lost no text (unhwp apart from the encrypted distribution document) and
  kept every footnote. unhwp is a native extension and two
  orders of magnitude faster; kordoc starts a Node.js process per call but
  also handles PDF, DOCX and scanned images.
- **Three HWPX parsers drop text after soft line breaks.** In OWPML a
  Shift+Enter inside a paragraph is `<hp:t>first line<hp:lineBreak/>second
  line</hp:t>`. hwpx2md, openhanji and airun-hwp keep only the text before
  the first `<hp:lineBreak/>`, which held their text score on real press
  releases to 95.6–95.8%: lists like "붙임 1. … 2. … 3. …" lose every item after the
  first, and figures such as "평균 39.6℃" disappear from sentences.
- **Merged cells separate the field.** pyhwpxlib, pyhwp2md and airun-hwp
  ignore `colSpan`/`rowSpan`, so a two-level header like
  `구분 | 2025년 | 2026년` lands over the wrong columns and every value below
  it is misattributed. The text is all there (99.3–100% table text) but an
  LLM reading the table will pair the wrong numbers with the wrong years.
- **Fixes submitted upstream:** line breaks in
  [openhanji#6](https://github.com/sxa-lab/openhanji/pull/6) and
  [airun-hwp#1](https://github.com/chaeya/airun-hwp/pull/1), merged cells in
  [airun-hwp#2](https://github.com/chaeya/airun-hwp/pull/2). With the patches,
  openhanji scores 99.8% text and 100% exact tables on the first 25 public
  HWPX files, and airun-hwp 100% on both. hwpx2md has no public repository to send a fix to.
  [xberg](https://github.com/xberg-io/xberg) has four pull requests open
  (#3742 merged cells in HWPX, #3743 HWP table order, #3744 nested tables,
  #3746 HWP spaces swallowing text): together they bring its tables on the first 25
  public HWPX files to 96.9% of cells and 98.0% exact, and its HWP text there
  to 100% in reading order. [unhwp](https://github.com/iyulab/unhwp) has
  pull requests for a table whose caption holds a table (#8, the miss behind
  its 99.5%), text lost after a text box in the same run (#9) and reporting
  distribution documents to callers (#10). Two [pyhwp](https://github.com/mete0r/pyhwp) pull requests
  (#248 text inside fields, #249 footnotes) take `hwp5html` from 82.6% to
  100% text on the first 25 public HWP files and from 0% to 100% footnotes.
  Results above are for the released versions.
- **On the public HWPX files, rhwp-python places the most cells right**
  (99.8%, followed by openhanji at 99.4%), and **unhwp gets the most
  tables exactly right** (99.5%). kordoc drops empty rows and lifts a table's
  title row out as a paragraph above it, a reasonable choice for reading that
  this benchmark scores as misplaced cells (95.1%).
- **rhwp-python drops the inner table when exporting case 07 to Markdown.**
  Both files retain “2단계 / 세부 일정” from the outer table. The inner table still
  has six cells in the document IR, including “3월 / 설계 / 개발팀”. All six are
  missing from the Markdown. On case 13 the caption is present as image alt text,
  which the paragraph scorer strips. [Case 07 reference](corpus/synthetic/07_nested_table.json) ·
  [Reproduction on rhwp-python #35](https://github.com/DanMeon/rhwp-python/issues/35#issuecomment-7438362766)
- **Layout tables are handled differently.** Press releases use one-row or
  one-column tables as title boxes. kordoc and unhwp turn some boxes into
  prose; this benchmark treats that as correct (see Scoring) and only scores
  tables with at least two rows and two columns as tables.
- **xberg reads all the text but loses table structure and order.** Its
  HWPX path shifts cells under a vertically merged cell one column left, and
  its HWP path moves every table to the end of its section (60.8% of
  paragraphs in order).
- **pyhwp's `hwp5html` drops text inside fields.** Government templates put
  the body in click-here fields (누름틀), so whole body paragraphs disappear
  (90.2% text). The synthetic hyperlink/field case shows the same loss on a
  single sentence: the link label and the field content both go missing from
  `hwp5html`'s HWP output, so that document scores 0.5 text. llama-index-hwp
  keeps those words but leaves the field's control bytes in the text, so there
  the sentence does not match either.
- **pyhwp2md's HWP path renders whole documents as table rows**, losing
  most text and all structure (8.3% text); its HWPX path works.

## Scoring

Text comparisons remove whitespace, Markdown/HTML markup, bullet glyphs
(□ ○ ◦ ․ -) and symbol-font characters from both sides. Markdown
images are dropped (a parser may place one mid-sentence where the picture is
anchored), links count as their label and autolinks as their URL. The HWPX
reference includes the text of text boxes and drawing captions, as paragraphs
after the paragraph that anchors them (in a table cell, as part of the cell).

| Metric | Meaning |
|---|---|
| Text | Share of reference paragraphs found in the output |
| Order | Share of found paragraphs that appear in document order |
| Headings | Share of tagged synthetic headings retained as Markdown or HTML headings |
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
- **Headings** match by normalized text. Heading levels and automatic outline
  labels added by a parser do not affect the score. The metric applies to
  synthetic cases with explicitly tagged headings.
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
  covers only the start of each document. Public HWP scores use its paragraphs
  to measure text and reading order.

## Limitations

- The synthetic HWP files come from python-hwpx's HWP 5.0 writer, which its
  authors mark experimental. kordoc, unhwp and pyhwp read them perfectly, so
  they are well-formed enough to separate parsers, but they are not Hancom
  output. Public HWP results do not have this caveat.
- The first 25 public HWP files lean towards the agriculture ministry and RDA,
  whose releases dominated the pages sampled then.
- Press releases are short, table-heavy documents. The second collection pass
  brought in forms, nested tables, text boxes and a few equations, but long
  reports are not covered yet.
- Public HWP scores reflect the preview text stored by Hancom Office.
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
python -m bench.collect_public --from-manifest   # download the 198 public files (SHA-256 checked)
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

Looking for a place to start? The [good first issues](https://github.com/RionHwang0/hwp-parser-bench/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) are small and
self-contained: one parser adapter or one synthetic test document each.

## License

Code: MIT. Public documents are not redistributed; `corpus/public/manifest.json`
lists their korea.kr sources (Korea Open Government License) and checksums.

---

## 한국어 요약

공개된 HWP/HWPX → Markdown 파서 10종을 RAG 관점에서 비교했습니다. 대상은 실제 정부 보도자료 198건(HWPX 105, HWP 93)과 정답이 있는 합성 문서 14종입니다. 보도자료는 중첩 표, 글상자, 표 캡션, 수식, 서식이 들어간 까다로운 문서를 포함합니다. 새 합성 문서는 그림 캡션이 한 문장을 두 조각으로 가르는 오류를 검사합니다. [재현 방법](#check-floating-caption-reading-order-before-a-release) 하이퍼링크와 누름틀 안의 글자가 본문에 남는지 보는 문서도 하나 더 있습니다.

- **unhwp와 kordoc이 가장 무난합니다.** HWP와 HWPX를 모두 읽고, 본문 누락이 없고(unhwp는 암호화된 배포용 문서 1건 제외), 각주도 보존합니다. unhwp는 매우 빠르고(문서당 1~3ms), kordoc은 PDF·DOCX·스캔 이미지까지 처리합니다.
- **HWPX 파서 3종(hwpx2md, openhanji, airun-hwp)은 문단 안 줄바꿈(Shift+Enter) 뒤의 글자를 버립니다.** 실제 보도자료에서 본문 재현율이 95.6~95.8%에 그쳤습니다. "붙임 1. … 2. … 3. …" 목록이 첫 항목만 남는 식입니다.
- **병합 셀을 무시하는 파서(pyhwpxlib, pyhwp2md, airun-hwp)는** 2단 머리글 표에서 값이 엉뚱한 열에 붙습니다. 글자는 다 남아 있어도 LLM은 잘못된 숫자를 잘못된 연도와 짝지어 읽게 됩니다.
- **공개 HWPX에서 셀 위치 정확도는 rhwp-python이 99.8%로 가장 높았고, 표 전체가 정답과 일치한 비율은 unhwp가 99.5%로 가장 높았습니다.** hwpx2md와 openhanji에는 위의 줄바꿈 문제가 있습니다. kordoc은 빈 행을 생략하고 표의 제목 행을 표 위 문단으로 빼는데, 읽기에는 합리적이지만 이 벤치에서는 칸 위치 감점(95.1%)으로 나타납니다.

- **rhwp-python은 7번 합성 문서의 중첩 표에서 안쪽 셀 6개를 누락합니다.** HWP와 HWPX 모두 파싱된 표에는 값이 남아 있고 Markdown으로 내보낼 때 빠졌습니다. [재현 문서와 확인 명령](https://github.com/DanMeon/rhwp-python/issues/35#issuecomment-7438362766)
- **xberg는 글자는 다 읽지만 표 구조와 순서를 잃습니다.** HWPX에서는 세로 병합 셀 아래 칸이 왼쪽으로 밀리고, HWP에서는 표가 구역 끝으로 몰립니다. 고친 PR 4건을 올려 두었습니다.
- **pyhwp `hwp5html`은 누름틀 안의 글자를 버립니다.** 정부 서식은 본문을 누름틀에 넣는 경우가 많아 본문 문단이 통째로 빠집니다(90.2%). 고친 PR을 올려 두었습니다.

채점 방식, 정답 생성 방법, 한계는 위 영문 본문에 있습니다. 설정이 잘못된 파서가 있으면 이슈나 PR로 알려 주세요.

**파서를 직접 추가해 주세요.** 파서 하나가 [`bench/adapters/`](bench/adapters/)의 작은 파일 하나입니다. [`_template.py`](bench/adapters/_template.py)를 복사해 채우고 `python -m bench.run --parsers 내-파서`로 내 파서만 돌린 뒤 PR을 보내면 됩니다. 자세한 방법은 [CONTRIBUTING.md](CONTRIBUTING.md)에 있습니다. 처음이라면 [good first issue 목록](https://github.com/RionHwang0/hwp-parser-bench/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22)에서 시작해 보세요. 파서 하나, 합성 문서 하나 단위의 작은 작업입니다.
