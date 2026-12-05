"""Check one parser output against a synthetic ground truth, for example before a release."""

import argparse
import json

from .report import METRICS
from .score import score


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=argparse.FileType("r", encoding="utf-8"), help="ground-truth JSON")
    parser.add_argument("output", type=argparse.FileType("r", encoding="utf-8"), help="parser output, or - for stdin")
    parser.add_argument("--format", choices=("markdown", "html"), default="markdown")
    args = parser.parse_args()

    scores = score(json.load(args.reference), args.output.read(), args.format)
    applicable = {key: scores[key] for key in METRICS if scores[key] is not None}
    if not applicable:
        parser.error("the reference contains no scorable content")
    print(" ".join(f"{key}={value:.3f}" for key, value in applicable.items()))
    return 0 if all(value == 1 for value in applicable.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
