from html.parser import HTMLParser
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from localize_report import CATALOG
from review_view import TEXT, render
from review_store import read_saved


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / 'tests/fixtures/review.jsonl'


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.values = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.values.append(data)


class ReviewCLI(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.key = read_saved(SAMPLE)[0][0]

    def cli(self, *args, expected=0):
        run = subprocess.run([sys.executable, str(ROOT / 'review.py'), *args],
                             env=dict(os.environ, HOME=str(self.home)), cwd=self.home,
                             capture_output=True, timeout=10)
        self.assertEqual(run.returncode, expected, run.stderr)
        self.assertFalse(run.stdout if expected else run.stderr)
        return (run.stderr if expected else run.stdout).decode('utf-8')

    def test_offline_cycle(self):
        self.assertIn(TEXT['en']['empty'], self.cli('list'))
        self.assertIn('4', self.cli('import', SAMPLE))
        self.assertIn(TEXT['en']['acknowledged'], self.cli('acknowledge', self.key))
        self.assertIn('0', self.cli('import', SAMPLE))
        self.assertNotIn(self.key, self.cli('list', '--state', 'pending'))
        self.cli('dismiss', self.key)
        self.assertIn(TEXT['en']['transition'], self.cli('acknowledge', self.key, expected=1))
        self.assertIn(TEXT['en']['missing'], self.cli('show', '0'*24, expected=1))
        page = self.cli('show', self.key, '--html')
        self.assertEqual(page.count('<li>'), 2)
        self.assertIn(TEXT['en']['unconfirmed'], page)
        self.assertNotIn('<code', page)

    def test_locales_and_html(self):
        self.cli('import', SAMPLE)
        self.cli('acknowledge', self.key)
        for lang, direction in [('en', 'ltr'), ('he', 'rtl'), ('uk', 'ltr')]:
            self.assertEqual(TEXT[lang].keys(), TEXT['en'].keys())
            self.assertTrue(all(TEXT[lang].values()))
            page = self.cli('--lang', lang, 'list', '--html')
            parser = Markup()
            parser.feed(page)
            self.assertIn(('html', dict(lang=lang, dir=direction)), parser.tags)
            self.assertIn(('bdi', dict(dir='ltr')), parser.tags)
            self.assertIn("default-src 'none'", page)
            self.assertEqual(page.count('<article '), 4)
            self.assertEqual(page.count(TEXT[lang]['unconfirmed']), 4)
            for key in ('acknowledged', 'pending', 'unavailable', 'expired',
                        'uncertain', 'gap', 'history', 'note'):
                self.assertIn(TEXT[lang][key], page)
            self.assertIn(CATALOG[lang]['dry-run'], page)
            self.assertIn(CATALOG[lang]['unknown'], page)
            for tag, attrs in parser.tags:
                self.assertNotIn(tag, ('script', 'link', 'iframe', 'audio', 'img', 'form'))
                self.assertFalse({'src', 'href'} & attrs.keys())
            pretty = self.cli('--lang', lang, 'show', self.key)
            self.assertIn(TEXT[lang]['unconfirmed'], pretty)
            if lang == 'he':
                self.assertIn('\u2066' + self.key + '\u2069', pretty)

    def test_pages_and_atomic_rejection(self):
        source = self.home / 'batch'
        item = json.loads(SAMPLE.read_bytes().splitlines()[0])
        batch = '\n'.join(json.dumps(dict(item, clip=i)) for i in range(2, 54))
        source.write_text(batch + '\ninvalid')
        self.cli('import', source, expected=2)
        self.assertIn(TEXT['en']['empty'], self.cli('list'))
        source.write_text(batch)
        self.cli('import', source)
        self.cli('acknowledge', self.key)
        page = self.cli('list', '--state', 'pending', '--html')
        self.assertIn('--page 2 --state pending --html', page)
        self.assertEqual(page.count('<article '), 50)
        page2 = self.cli('list', '--page', '2', '--state', 'pending', '--html')
        self.assertEqual(page2.count('<article '), 1)
        self.assertNotIn(self.key, page2)
        self.assertEqual(self.cli('list', '--state', 'acknowledged').count(self.key), 2)

    def test_redaction_and_errors(self):
        marker = 'PRIVATE_MARKER'
        source = self.home / marker
        row = json.loads(SAMPLE.read_bytes().splitlines()[0])
        row.update(model=marker, alert=marker, audio=marker, station=marker,
                   arbitrary='<script>bad()</script>', token=marker)
        source.write_text(json.dumps(row))
        self.cli('import', source)
        page = self.cli('list', '--html')
        self.assertNotIn(marker, page)
        self.assertNotIn('<script>', page)
        self.assertNotIn('2026-01-01', page)
        row.update(label=marker)
        source.write_text(json.dumps(row))
        error = self.cli('--lang', 'uk', 'import', source, expected=2)
        self.assertEqual(error.strip(), TEXT['uk']['invalid'])
        self.assertNotIn(marker, self.cli('list', marker, expected=2))
        self.assertNotIn(marker, self.cli('show', marker, expected=1))
        with self.assertRaises(ValueError):
            render([dict(label=marker)], 'en', html=True)
