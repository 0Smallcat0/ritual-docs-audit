"""Download the two public pages the audit cites into sources/ and compare them with the pinned SHA-256.

    python fetch_sources.py

The pages belong to Ritual and are not redistributed in this repo; sources/ is git-ignored.
Exit code 0: both files match the audited snapshot. Exit code 2: a file differs (the docs changed since
2026-11-28); the line citations in params.py then apply to the snapshot only and the provenance tests skip.
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

SRC = Path(__file__).resolve().parent / "sources"
FILES = {
    "llms-full-2026-11-28.txt": "https://docs.ritualfoundation.org/llms-full.txt",
    "docs-index-2026-11-28.html": "https://docs.ritualfoundation.org/",
}


def pinned():
    out = {}
    for line in (SRC / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            out[name.strip().lstrip("*")] = digest
    return out


def main():
    pins, bad = pinned(), 0
    for name, url in FILES.items():
        req = urllib.request.Request(url, headers={"user-agent": "ritual-docs-audit/1"})
        data = urllib.request.urlopen(req, timeout=60).read()
        (SRC / name).write_bytes(data)
        got = hashlib.sha256(data).hexdigest()
        ok = got == pins[name]
        bad += not ok
        print(f"{'MATCH   ' if ok else 'DIFFERS '}{name}  {len(data)} bytes  sha256 {got}")
        if not ok:
            print(f"         pinned {pins[name]}")
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
