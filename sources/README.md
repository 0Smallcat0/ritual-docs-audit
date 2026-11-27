# sources/

Run `python fetch_sources.py` from the repo root. It downloads, from Ritual's public docs site:

| File | URL |
|---|---|
| `llms-full-2026-11-28.txt` | https://docs.ritualfoundation.org/llms-full.txt (the site's plain-text mirror of all pages) |
| `docs-index-2026-11-28.html` | https://docs.ritualfoundation.org/ (raw HTML of the single-page docs app) |

and compares each with `SHA256SUMS`, the hashes of the copies this audit was written against (fetched 2026-11-28).
Citations such as `llms-full:44` mean line 44 of the first file, lines counted by `\n`.
The fetched files are Ritual's text, so they are git-ignored and not redistributed here.
