import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from localize_report import CATALOG, LABELS, STATUSES, MAX_LINE_BYTES, read_rows, render


def stream(*rows):
    return io.BytesIO("".join(json.dumps(row) + "\n" for row in rows).encode())


class LocalizationTests(unittest.TestCase):
    def test_catalog_parity(self):
        expected = LABELS | STATUSES | {"title", "note", "record", "label", "status"}
        for language, catalog in CATALOG.items():
            with self.subTest(language=language):
                self.assertEqual(set(catalog), expected)
                self.assertTrue(all(value.strip() for value in catalog.values()))

    def test_enum_coverage(self):
        rows = read_rows(stream(*({"label": label} for label in LABELS),
                                *({"label": "drone", "status": status} for status in STATUSES)))
        for language, catalog in CATALOG.items():
            html = render(rows, language)
            for key in LABELS | STATUSES:
                self.assertIn(catalog[key], html)

    def test_language_and_direction(self):
        for language, direction in (("en", "ltr"), ("uk", "ltr"), ("he", "rtl")):
            html = render([("unknown", "none")], language)
            self.assertIn(f'lang="{language}" dir="{direction}"', html)
            self.assertIn('<bdi dir="ltr">1</bdi>', html)
            self.assertIn('charset="utf-8"', html)
            self.assertEqual(html.encode().decode(), html)

    def test_untrusted_fields_omitted(self):
        rows = read_rows(stream({"label": "unknown", "station": "<script>bad</script>",
                                 "model": "private", "alert": "untrusted"}))
        html = render(rows, "he")
        for token in ("<script>", "private", "untrusted"):
            self.assertNotIn(token, html)

    def test_invalid_data_rejected(self):
        for row in ({"label": []}, {"label": "unknown", "status": "submitted"},
                    {"label": "not_a_label"}, {"label": "drone", "status": {}}, []):
            with self.subTest(row=row), self.assertRaises(ValueError):
                read_rows(stream(row))
        for payload in (b"\xff\n", b"not JSON\n", b" " * (MAX_LINE_BYTES + 1)):
            with self.subTest(payload=len(payload)), self.assertRaises(ValueError):
                read_rows(io.BytesIO(payload))

    def test_cli_utf8_and_failure(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.jsonl"
            path.write_bytes(stream({"label": "unknown"}).getvalue())
            for lang in ("en", "he", "uk"):
                result = subprocess.run(
                    [sys.executable, str(root / "localize_report.py"), "--lang", lang, str(path)],
                    capture_output=True, check=True)
                self.assertIn(CATALOG[lang]["unknown"], result.stdout.decode("utf-8"))
            path.write_bytes(b"invalid")
            result = subprocess.run(
                [sys.executable, str(root / "localize_report.py"), str(path)], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")

    def test_unsupported_language(self):
        with self.assertRaises(ValueError):
            render([], "invalid")


if __name__ == "__main__":
    unittest.main()
