"""Every transcribed number and every quoted sentence must still be on the cited line of Ritual's docs.

Needs the files from `python fetch_sources.py`. Without them (or if the docs changed since the audited snapshot)
these tests are skipped with a message; the results tests do not need them.
"""
import hashlib
import html
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ritualaudit.params import PARAMS, QUOTES, SRC  # noqa: E402

HTML_FILE = ROOT / "sources" / "docs-index-2026-11-28.html"
PINS = {}
for _l in (ROOT / "sources" / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    if _l.strip():
        _d, _n = _l.split(None, 1)
        PINS[_n.strip().lstrip("*")] = _d


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def skip_reason(path):
    if not path.exists():
        return f"{path.name} not fetched: run `python fetch_sources.py` to enable the provenance tests"
    if sha(path) != PINS[path.name]:
        return (f"{path.name} differs from the audited snapshot (SHA-256 mismatch): the docs changed after "
                "2026-11-28, so the line citations cannot be checked against it")
    return None


def norm(t):
    """Drop tags, entities and separators so a table cell split over tags still matches the text mirror."""
    return re.sub(r"[\s—]+", "", html.unescape(re.sub(r"<[^>]+>", "", t)))


TXT_SKIP = skip_reason(SRC)
HTML_SKIP = skip_reason(HTML_FILE)
LINES = SRC.read_text(encoding="utf-8").split("\n") if TXT_SKIP is None else []
RAW_TEXT = norm(HTML_FILE.read_text(encoding="utf-8")) if HTML_SKIP is None else ""


@unittest.skipIf(TXT_SKIP, TXT_SKIP or "")
class ProvenanceText(unittest.TestCase):
    def test_every_parameter_is_on_its_cited_line(self):
        for name, p in PARAMS.items():
            with self.subTest(param=name):
                self.assertIn(p.needle, LINES[p.line - 1], f"{name}: line {p.line} no longer contains {p.needle!r}")

    def test_every_quote_is_on_its_cited_line(self):
        for name, (line, needle) in QUOTES.items():
            with self.subTest(quote=name):
                self.assertIn(needle, LINES[line - 1])


@unittest.skipIf(HTML_SKIP, HTML_SKIP or "")
class ProvenanceHtml(unittest.TestCase):
    def test_every_quote_is_also_in_the_raw_html(self):
        for name, (_, needle) in QUOTES.items():
            with self.subTest(quote=name):
                self.assertTrue(norm(needle) in RAW_TEXT, f"{name}: not found in raw HTML")


class Transcription(unittest.TestCase):
    """Needs no download: a needle must contain the number we use, so a true quote cannot be unrelated to it."""

    def test_transcribed_value_equals_the_number_in_its_needle(self):
        words = {"llm.context_tokens", "text.cached_fraction", "precompiles.sync", "precompiles.async"}
        for name, p in PARAMS.items():
            if name in words:
                continue  # value written as '1M', '10%', 'four', 'eleven'
            with self.subTest(param=name):
                nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*(?:e\d+)?", p.needle)]
                self.assertIn(float(p.value), nums, f"{name}={p.value} not among numbers in {p.needle!r}")

    def test_pins_cover_both_files(self):
        self.assertEqual(sorted(PINS), ["docs-index-2026-11-28.html", "llms-full-2026-11-28.txt"])


if __name__ == "__main__":
    unittest.main()
