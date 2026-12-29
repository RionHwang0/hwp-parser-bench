# Results

Parser versions: airun-hwp 0.3.1, hwpforge 0.20.4, hwpx2md 0.1.0, kordoc 4.25.41, llama-index-hwp 0.7.0, openhanji 0.1.0, pyhwp 0.1b15, pyhwp-txt 0.1b15, pyhwp2md 0.1.3, pyhwpxlib 0.18.3, rhwp-python 0.8.1, syhwp 0.0.8, unhwp 0.24.2, xberg 1.5.5

## Synthetic HWPX (generated ground truth)

13 documents. Scores in %, failures count as 0.

| Parser | Succeeded | Text | Order | Headings | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |
|---|---|---|---|---|---|---|---|---|---|
| kordoc | 13/13 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 269 |
| hwpforge | 13/13 | 95.2 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 3 |
| openhanji | 13/13 | 95.2 | 100.0 | 37.5 | 0.0 | 100.0 | 100.0 | 100.0 | 3 |
| unhwp | 13/13 | 95.2 | 100.0 | 40.0 | 100.0 | 100.0 | 100.0 | 100.0 | 1 |
| hwpx2md | 13/13 | 95.2 | 100.0 | 37.5 | 0.0 | 100.0 | 95.0 | 95.0 | 2 |
| rhwp-python | 13/13 | 95.2 | 100.0 | 0.0 | 100.0 | 95.0 | 95.0 | 95.0 | 1 |
| pyhwp2md | 13/13 | 95.2 | 100.0 | 100.0 | 0.0 | 100.0 | 91.8 | 65.0 | 3 |
| pyhwpxlib | 13/13 | 95.2 | 100.0 | 0.0 | 0.0 | 100.0 | 91.8 | 70.0 | 83 |
| airun-hwp | 13/13 | 95.2 | 100.0 | 0.0 | 0.0 | 100.0 | 86.8 | 60.0 | 74 |
| xberg | 13/13 | 95.2 | 100.0 | 37.5 | 100.0 | 95.0 | 86.8 | 65.0 | 2 |
| syhwp | 13/13 | 90.5 | 100.0 | 0.0 | 100.0 | 100.0 | 86.8 | 65.0 | 1 |

## Synthetic HWP (experimental HWP writer, see notes)

13 documents. Scores in %, failures count as 0.

| Parser | Succeeded | Text | Order | Headings | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |
|---|---|---|---|---|---|---|---|---|---|
| kordoc | 13/13 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 233 |
| pyhwp | 13/13 | 100.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 122 |
| unhwp | 13/13 | 100.0 | 100.0 | 40.0 | 100.0 | 100.0 | 100.0 | 100.0 | 1 |
| syhwp | 13/13 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | 95.0 | 95.0 | 1 |
| xberg | 13/13 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | 95.0 | 95.0 | 2 |
| rhwp-python | 13/13 | 95.2 | 100.0 | 0.0 | 100.0 | 95.0 | 95.0 | 95.0 | 1 |
| hwpx2md | 13/13 | 95.2 | 100.0 | 37.5 | 0.0 | 100.0 | 86.8 | 65.0 | 3 |
| pyhwp2md | 13/13 | 83.7 | 86.7 | 0.0 | 100.0 | 78.8 | 7.8 | 0.0 | 85 |
| llama-index-hwp | 13/13 | 95.2 | 100.0 | 0.0 | 100.0 | 100.0 | 0.0 | 0.0 | 1 |
| pyhwp-txt | 13/13 | 90.5 | 100.0 | 0.0 | 100.0 | 1.8 | 0.0 | 0.0 | 111 |

## Public HWPX (government press releases, reference from the document XML)

105 documents. Scores in %, failures count as 0.

| Parser | Succeeded | Text | Order | Headings | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |
|---|---|---|---|---|---|---|---|---|---|
| hwpforge | 101/101 | 99.9 | 99.5 | – | – | 100.0 | 100.0 | 99.3 | 17 |
| rhwp-python | 105/105 | 99.5 | 98.4 | – | – | 99.9 | 99.8 | 98.8 | 5 |
| openhanji | 105/105 | 95.8 | 98.9 | – | – | 99.3 | 99.4 | 92.3 | 12 |
| unhwp | 105/105 | 100.0 | 100.0 | – | – | 100.0 | 99.3 | 99.5 | 2 |
| hwpx2md | 105/105 | 95.7 | 99.3 | – | – | 99.0 | 98.7 | 91.7 | 8 |
| kordoc | 105/105 | 100.0 | 99.5 | – | – | 100.0 | 95.1 | 88.9 | 373 |
| pyhwpxlib | 105/105 | 99.8 | 98.0 | – | – | 100.0 | 82.5 | 55.5 | 105 |
| xberg | 105/105 | 99.9 | 100.0 | – | – | 99.9 | 81.7 | 55.4 | 5 |
| pyhwp2md | 105/105 | 98.6 | 40.2 | – | – | 99.3 | 81.1 | 51.8 | 7 |
| airun-hwp | 105/105 | 95.6 | 98.9 | – | – | 99.3 | 81.1 | 51.8 | 86 |

## Public HWP (government press releases, reference from Hancom's preview text)

93 documents. Scores in %, failures count as 0.

| Parser | Succeeded | Text | Order | Headings | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |
|---|---|---|---|---|---|---|---|---|---|
| kordoc | 93/93 | 99.6 | 99.7 | – | – | – | – | – | 271 |
| rhwp-python | 93/93 | 98.9 | 99.6 | – | – | – | – | – | 3 |
| unhwp | 93/93 | 98.6 | 99.1 | – | – | – | – | – | 1 |
| hwpx2md | 93/93 | 98.3 | 99.7 | – | – | – | – | – | 9 |
| llama-index-hwp | 93/93 | 98.3 | 99.7 | – | – | – | – | – | 1 |
| xberg | 93/93 | 96.0 | 60.8 | – | – | – | – | – | 3 |
| pyhwp | 90/93 | 90.2 | 96.2 | – | – | – | – | – | 296 |
| pyhwp-txt | 93/93 | 41.9 | 94.1 | – | – | – | – | – | 195 |
| pyhwp2md | 93/93 | 8.3 | 88.0 | – | – | – | – | – | 100 |

## Failures

| Corpus | Document | Parser | Status | Error |
|---|---|---|---|---|
| public | 156790505_142.hwp | pyhwp | timeout |  |
| public | 156790506_143.hwp | pyhwp | timeout |  |
| public | 156790706_154.hwp | pyhwp | timeout |  |
