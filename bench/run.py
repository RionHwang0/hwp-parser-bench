"""Run every parser on every document, then score the outputs.

    python -m bench.run                       # all corpora
    python -m bench.run --corpus synthetic    # one corpus
    python -m bench.run --parsers unhwp kordoc   # rerun some parsers, keep the others' results

Each (parser, document) pair runs in its own process with a timeout. Inside
that process the parser is called once to warm up (imports, JIT, caches) and
then timed on a second call; for kordoc both calls spawn the Node CLI, which
is how it is normally used. Outputs are saved under results/outputs/ so
scores can be re-checked by hand.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from .parsers import PARSERS, parser_version
from .reference import extract, extract_hwp_preview
from .score import score

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
TIMEOUT = int(os.environ.get("HWPBENCH_TIMEOUT", "120"))

_CHILD = r"""
import json, sys, time
sys.path.insert(0, sys.argv[1])
from bench.parsers import run_one
name, path, work, out = sys.argv[2:6]
run_one(name, path, work)                      # warm-up
start = time.perf_counter()
text, fmt = run_one(name, path, work)
elapsed = time.perf_counter() - start
open(out, "w", encoding="utf-8").write(text)
print(json.dumps({"format": fmt, "seconds": elapsed}))
"""

def documents(corpus: str):
    """Yield (doc_id, path, truth) for a corpus."""
    base = ROOT / "corpus" / corpus
    if corpus == "synthetic":
        for truth_path in sorted(base.glob("*.json")):
            truth = json.loads(truth_path.read_text(encoding="utf-8"))
            for suffix in (".hwpx", ".hwp"):
                yield f"{truth_path.stem}{suffix}", truth_path.with_suffix(suffix), truth
        return
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    for item in manifest["documents"]:
        path = base / "files" / item["file"]
        if not path.exists():
            continue
        with open(path, "rb") as handle:
            magic = handle.read(4)
        if magic == b"PK\x03\x04":
            truth = extract(path)
        elif magic == bytes.fromhex("d0cf11e0"):
            truth = extract_hwp_preview(path)
        else:
            continue
        yield item["file"], path, truth


def run(corpora, parsers):
    RESULTS.mkdir(exist_ok=True)
    rows = []
    # Results of the parsers and corpora not rerun are kept, so a contributor can run
    # just the parser they are adding.
    previous = RESULTS / "results.json"
    kept_rows, versions = [], {}
    if previous.exists():
        data = json.loads(previous.read_text(encoding="utf-8"))
        kept_rows = [r for r in data["rows"] if not (r["parser"] in parsers and r["corpus"] in corpora)]
        versions = {name: v for name, v in data["versions"].items() if name in PARSERS}
    for corpus in corpora:
        for doc_id, path, truth in documents(corpus):
            fmt_in = path.suffix.lstrip(".")
            for name in parsers:
                if fmt_in not in PARSERS[name][1]:
                    continue
                out_dir = RESULTS / "outputs" / corpus / name
                out_dir.mkdir(parents=True, exist_ok=True)
                out = out_dir / f"{doc_id}.out"
                work = RESULTS / "work" / name
                row = {"corpus": corpus, "doc": doc_id, "format": fmt_in, "parser": name}
                started = time.perf_counter()
                try:
                    proc = subprocess.run(
                        [sys.executable, "-c", _CHILD, str(ROOT), name, str(path), str(work), str(out)],
                        capture_output=True, text=True, timeout=TIMEOUT,
                    )
                except subprocess.TimeoutExpired:
                    row.update(status="timeout", seconds=None)
                else:
                    if proc.returncode != 0:
                        last = (proc.stderr.strip().splitlines() or ["?"])[-1]
                        row.update(status="error", error=last[:300], seconds=None)
                    else:
                        meta = json.loads(proc.stdout.strip().splitlines()[-1])
                        row.update(status="ok", seconds=meta["seconds"], output_format=meta["format"])
                        if truth is not None:
                            row.update(score(truth, out.read_text(encoding="utf-8"), meta["format"]))
                row["wall_seconds"] = time.perf_counter() - started
                rows.append(row)
                print(f"{corpus:10} {doc_id:32} {name:10} {row['status']:7}"
                      f" text={_fmt(row.get('text'))} cells={_fmt(row.get('table_cells'))}", flush=True)
    versions.update({name: parser_version(name) for name in parsers})
    kept_rows = [r for r in kept_rows if r["parser"] in PARSERS]
    order = {name: i for i, name in enumerate(PARSERS)}
    all_rows = sorted(kept_rows + rows, key=lambda r: (r["corpus"], r["doc"], order.get(r["parser"], 0)))
    (RESULTS / "results.json").write_text(
        json.dumps({"versions": versions, "rows": all_rows}, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return rows


def rescore():
    """Recompute scores from saved outputs (after changing the scorer), without rerunning parsers."""
    data = json.loads((RESULTS / "results.json").read_text(encoding="utf-8"))
    truths = {}
    for corpus in {r["corpus"] for r in data["rows"]}:
        for doc_id, _path, truth in documents(corpus):
            truths[(corpus, doc_id)] = truth
    for row in data["rows"]:
        if row["status"] != "ok":
            continue
        truth = truths.get((row["corpus"], row["doc"]))
        out = RESULTS / "outputs" / row["corpus"] / row["parser"] / f"{row['doc']}.out"
        if truth is not None and out.exists():
            row.update(score(truth, out.read_text(encoding="utf-8"), row["output_format"]))
    (RESULTS / "results.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def _fmt(value):
    return "  -  " if value is None else f"{value:.3f}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", nargs="*", default=["synthetic", "public"])
    parser.add_argument("--parsers", nargs="*", default=list(PARSERS))
    parser.add_argument("--rescore", action="store_true", help="re-score saved outputs only")
    args = parser.parse_args()
    if args.rescore:
        rescore()
        return
    corpora = [c for c in args.corpus if (ROOT / "corpus" / c).exists()]
    run(corpora, args.parsers)


if __name__ == "__main__":
    main()
