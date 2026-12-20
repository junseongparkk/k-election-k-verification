#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fetch_520.py — 원자료 내려받기 + 매니페스트(SHA-256) 기록.

18-21대 대선 데이터 분석 컴피티션(Electoral Insights Hub / OhMyCode LLC)이
공개한 네 개 아카이브에서 분석에 쓰는 CSV만 내려받는다.
로그인·API 키 불필요. 재실행하면 같은 파일을 덮어쓴다.

사용: python3 fetch_520.py     (raw/ 에 저장, manifest_fetch.json 갱신)
"""
import hashlib
import json
import os
import urllib.request
from datetime import datetime, timezone

RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw")

SOURCES = [
    ("k18_data.csv",      "https://storage.googleapis.com/k18-archive/data.csv"),
    ("k18_results.csv",   "https://storage.googleapis.com/k18-archive/results/results.csv"),
    ("k19_data.csv",      "https://storage.googleapis.com/k19-archive/data.csv"),
    ("k19_results.csv",   "https://storage.googleapis.com/k19-archive/results/results.csv"),
    ("k20_digitization.csv", "https://storage.googleapis.com/k20-tally-archive/results/digitization.csv"),
    ("k20_results.csv",   "https://storage.googleapis.com/k20-tally-archive/results/results.csv"),
    ("k21_digitization.csv", "https://storage.googleapis.com/k21-tally-archive/results/digitization.csv"),
    ("k21_results.csv",   "https://storage.googleapis.com/k21-tally-archive/results/results.csv"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(RAW, exist_ok=True)
    rows = []
    for name, url in SOURCES:
        dest = os.path.join(RAW, name)
        req = urllib.request.Request(url, headers={"User-Agent": "k-elections-verify/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
            f.write(r.read())
        rows.append({
            "file": name,
            "url": url,
            "bytes": os.path.getsize(dest),
            "sha256": sha256(dest),
            "fetched_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        })
        print(f"{name:24s} {rows[-1]['bytes']:>10,d} B  {rows[-1]['sha256'][:16]}…")

    out = os.path.join(RAW, "manifest_fetch.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "sources": rows}, f, ensure_ascii=False, indent=2)
    print("manifest →", out)


if __name__ == "__main__":
    main()
