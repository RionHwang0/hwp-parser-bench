# Results

Parser versions: airun-hwp 0.3.1, hwpx2md 0.1.0, kordoc 4.25.41, openhanji 0.1.0, pyhwp 0.1b15, pyhwp-txt 0.1b15, pyhwp2md 0.1.3, pyhwpxlib 0.18.3, unhwp 0.24.2

## Synthetic HWPX (12 documents with ground truth)

12 documents. Scores in %, failures count as 0.

| Parser | Succeeded | Text | Order | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |
|---|---|---|---|---|---|---|---|---|
| kordoc | 12/12 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 270 |
| openhanji | 12/12 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | 100.0 | 3 |
| unhwp | 12/12 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 1 |
| hwpx2md | 12/12 | 100.0 | 100.0 | 0.0 | 100.0 | 95.0 | 95.0 | 3 |
| pyhwp2md | 12/12 | 100.0 | 100.0 | 0.0 | 100.0 | 91.8 | 65.0 | 3 |
| pyhwpxlib | 12/12 | 100.0 | 100.0 | 0.0 | 100.0 | 91.8 | 70.0 | 83 |
| airun-hwp | 12/12 | 100.0 | 100.0 | 0.0 | 100.0 | 86.8 | 60.0 | 74 |

## Synthetic HWP (same 12 documents; experimental HWP writer, see notes)

12 documents. Scores in %, failures count as 0.

| Parser | Succeeded | Text | Order | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |
|---|---|---|---|---|---|---|---|---|
| kordoc | 12/12 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 232 |
| pyhwp | 12/12 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | 100.0 | 121 |
| unhwp | 12/12 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 1 |
| hwpx2md | 12/12 | 100.0 | 100.0 | 0.0 | 100.0 | 86.8 | 65.0 | 3 |
| pyhwp2md | 12/12 | 81.0 | 84.5 | 100.0 | 78.8 | 7.8 | 0.0 | 84 |
| pyhwp-txt | 12/12 | 100.0 | 100.0 | 100.0 | 1.8 | 0.0 | 0.0 | 112 |

## Public HWPX (government press releases, reference from the document XML)

25 documents. Scores in %, failures count as 0.

| Parser | Succeeded | Text | Order | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |
|---|---|---|---|---|---|---|---|---|
| hwpx2md | 25/25 | 96.4 | 99.8 | – | 98.9 | 99.0 | 93.6 | 11 |
| openhanji | 25/25 | 96.4 | 99.8 | – | 98.9 | 99.0 | 93.6 | 13 |
| unhwp | 25/25 | 100.0 | 100.0 | – | 100.0 | 95.5 | 87.4 | 3 |
| kordoc | 25/25 | 100.0 | 100.0 | – | 100.0 | 89.7 | 84.0 | 321 |
| pyhwpxlib | 25/25 | 99.7 | 97.5 | – | 100.0 | 75.1 | 50.5 | 103 |
| pyhwp2md | 25/25 | 99.2 | 36.7 | – | 98.9 | 71.5 | 47.5 | 10 |
| airun-hwp | 25/25 | 96.4 | 99.8 | – | 98.9 | 71.5 | 47.5 | 81 |

## Public HWP (government press releases, reference from Hancom's preview text)

25 documents. Scores in %, failures count as 0.

| Parser | Succeeded | Text | Order | Footnotes | Table text | Table cells | Tables exact | Median time (ms) |
|---|---|---|---|---|---|---|---|---|
| hwpx2md | 25/25 | 99.1 | 100.0 | – | – | – | – | 8 |
| unhwp | 25/25 | 99.1 | 100.0 | – | – | – | – | 1 |
| kordoc | 25/25 | 99.0 | 100.0 | – | – | – | – | 246 |
| pyhwp | 25/25 | 82.6 | 100.0 | – | – | – | – | 310 |
| pyhwp-txt | 25/25 | 44.8 | 96.1 | – | – | – | – | 189 |
| pyhwp2md | 25/25 | 23.7 | 100.0 | – | – | – | – | 97 |
