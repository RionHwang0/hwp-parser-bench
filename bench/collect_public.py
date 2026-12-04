"""Collect public HWP/HWPX press-release attachments from korea.kr.

Press releases on the Korea Policy Briefing site (www.korea.kr) are
published by government ministries under the Korea Open Government License
(KOGL). This script does not redistribute them: it records each file's source
URL and SHA-256 in corpus/public/manifest.json and downloads the files into
corpus/public/files/, which is git-ignored.

    python -m bench.collect_public --hwpx 25 --hwp 25          # build a new manifest
    python -m bench.collect_public --from-manifest              # re-download a manifest

Re-downloading checks every file against the recorded SHA-256, so results
can be reproduced exactly as long as the originals stay online.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "corpus" / "public"
SITE = "https://www.korea.kr"
UA = "hwp-parser-bench/0.1 (+https://github.com/RionHwang0/hwp-parser-bench)"


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def list_ids(page: int):
    text = get(f"{SITE}/briefing/pressReleaseList.do?pageIndex={page}").decode("utf-8", "replace")
    return list(dict.fromkeys(re.findall(r"pressReleaseView\.do\?newsId=(\d+)", text)))


def attachments(news_id: str):
    """Yield (filename, absolute download URL) for HWP/HWPX attachments of a press release."""
    text = get(f"{SITE}/briefing/pressReleaseView.do?newsId={news_id}").decode("utf-8", "replace")
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    for match in re.finditer(r'<a[^>]+href="([^"]*(?:download|fileDown)[^"]*)"[^>]*>(.*?)</a>', text, re.S | re.I):
        href, label = html.unescape(match.group(1)), re.sub(r"<[^>]+>|\s+", " ", match.group(2)).strip()
        name = label
        if not re.search(r"\.(hwpx?|HWPX?)\b", name):
            continue
        name = re.search(r"[^\s]*?[^/\\]*\.(?:hwpx|hwp)\b", label, re.I)
        yield (title.group(1).strip() if title else news_id), (name.group(0) if name else label), urllib.parse.urljoin(SITE, href)


def build(n_hwpx: int, n_hwp: int, max_pages: int, start_page: int = 1, append: bool = False) -> dict:
    files_dir = BASE / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    wanted = {"hwpx": n_hwpx, "hwp": n_hwp}
    docs, seen_hashes = [], set()
    manifest_path = BASE / "manifest.json"
    if append and manifest_path.exists():
        docs = json.loads(manifest_path.read_text(encoding="utf-8"))["documents"]
        seen_hashes = {d["sha256"] for d in docs}
        wanted = {k: v + sum(d["format"] == k for d in docs) for k, v in wanted.items()}
    for page in range(start_page, start_page + max_pages):
        if all(sum(d["format"] == k for d in docs) >= v for k, v in wanted.items()):
            break
        for news_id in list_ids(page):
            try:
                found = list(attachments(news_id))
            except Exception as exc:  # network hiccup: skip this release
                print("skip", news_id, exc)
                continue
            for title, name, url in found:
                fmt = "hwpx" if name.lower().endswith(".hwpx") else "hwp"
                if sum(d["format"] == fmt for d in docs) >= wanted[fmt]:
                    continue
                try:
                    data = get(url)
                except Exception as exc:
                    print("download failed", url, exc)
                    continue
                digest = hashlib.sha256(data).hexdigest()
                if digest in seen_hashes or len(data) < 1024:
                    continue
                seen_hashes.add(digest)
                file_name = f"{news_id}_{len(docs):03d}.{fmt}"
                (files_dir / file_name).write_bytes(data)
                docs.append({"file": file_name, "format": fmt, "news_id": news_id, "title": title,
                             "original_name": name, "url": url, "sha256": digest, "bytes": len(data)})
                print(f"{len(docs):3} {fmt:4} {len(data):>9,} {name[:60]}")
                time.sleep(0.5)
            time.sleep(0.5)
    manifest = {"source": SITE, "license": "Korea Open Government License (KOGL); see each source page",
                "collected": time.strftime("%Y-%m-%d"), "documents": docs}
    (BASE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


def from_manifest() -> None:
    manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    files_dir = BASE / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    for doc in manifest["documents"]:
        target = files_dir / doc["file"]
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == doc["sha256"]:
            continue
        data = get(doc["url"])
        if hashlib.sha256(data).hexdigest() != doc["sha256"]:
            print("changed upstream, skipped:", doc["file"])
            continue
        target.write_bytes(data)
        print("downloaded", doc["file"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hwpx", type=int, default=25)
    parser.add_argument("--hwp", type=int, default=25)
    parser.add_argument("--max-pages", type=int, default=60)
    parser.add_argument("--start-page", type=int, default=1)
    parser.add_argument("--append", action="store_true", help="add to the existing manifest")
    parser.add_argument("--from-manifest", action="store_true")
    args = parser.parse_args()
    if args.from_manifest:
        from_manifest()
    else:
        build(args.hwpx, args.hwp, args.max_pages, args.start_page, args.append)


if __name__ == "__main__":
    main()
