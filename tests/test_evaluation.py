import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave

import evaluation as ev


class Corpus(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.row = self.record('a', ['wind', 'traffic', 'drone', 'drone'])

    def record(self, name, labels):
        path = self.root / (name + '.wav')
        with wave.open(str(path), 'wb') as stream:
            stream.setparams((1, 2, 16000, 0, 'NONE', ''))
            stream.writeframes(name.encode() * ev.SIZE * len(labels))
        return dict(session=name, source=name, license='test', permission='generated',
                    path=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    labels=labels, split='validation')

    def test_provenance(self):
        ev.validate(self.root, [self.row])
        for change in [dict(license=''), dict(labels=['wind']), dict(sha256='wrong'),
                       dict(labels=['invalid']), dict(path='../outside.wav')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                ev.validate(self.root, [self.row | change])

    def test_leakage(self):
        other = self.record('b', ['wind'])
        for row in [other | dict(source='a', split='test'), self.row | dict(session='b')]:
            with self.assertRaises(ValueError):
                ev.validate(self.root, [self.row, row])

    def test_duplicate_manifest_keys_rejected_before_inference(self):
        path = self.root / 'manifest.json'
        for key in ('split', 'source', 'permission'):
            path.write_text('[{"' + key + '":"test",' + json.dumps(self.row)[1:] + ']')
            with self.subTest(key=key), patch('sys.argv', ['evaluation', str(path), '--fft']), \
                    patch('evaluation.evaluate', return_value={'unavailable': 0}) as evaluate, \
                    patch('builtins.print'):
                with self.assertRaisesRegex(ValueError, 'duplicate field'):
                    ev.main()
                evaluate.assert_not_called()

    def test_unambiguous_ids(self):
        for field in ('session', 'source'):
            for value in (' a', 'a ', 'a\u00a0', 'a\nline', 'a\u200b', 'e\u0301'):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    ev.validate(self.root, [self.row | {field: value}])
        ev.validate(self.root, [self.row | dict(session='אחד', source='джерело')])

    def test_partial_clip_overlap(self):
        other = self.record('b', ['wind', 'traffic'])
        path = self.root / other['path']
        data = path.read_bytes()[:-ev.SIZE] + b'a' * ev.SIZE
        path.write_bytes(data)
        other['sha256'] = hashlib.sha256(data).hexdigest()
        ev.validate(self.root, [self.row, other])
        for split in ('train', 'test'):
            for reverse in (True, False):
                rows = [self.row, other | dict(split=split)]
                with self.subTest(split=split, reverse=reverse), self.assertRaisesRegex(
                        ValueError, 'PCM clip crosses splits'):
                    ev.validate(self.root, rows[::-1] if reverse else rows)

    def test_invalid_row_types(self):
        for row in (None, [], self.row | dict(labels=[{}])):
            with self.subTest(row_type=type(row)), self.assertRaises(ValueError):
                ev.validate(self.root, [row])

    def test_metrics(self):
        preds = iter(['unknown', 'drone', 'drone', 'drone'])
        result = ev.evaluate(self.root, [self.row], lambda pcm: next(preds))
        self.assertEqual(result['uncertain'], 1)
        self.assertEqual(result['confusion']['vehicle']['drone'], 1)
        self.assertEqual(result['drone_false_positive_rate'], .5)
        self.assertEqual(result['first_alert_seconds'], [3])
        self.assertEqual(result['classes']['drone']['f1'], .8)
        self.assertIsNone(result['classes']['aircraft']['recall'])

    def test_failure_breaks_confirmation(self):
        preds = iter(['drone', 'drone', 'invalid', 'drone'])
        result = ev.evaluate(self.root, [self.row], lambda pcm: next(preds), binary=True)
        self.assertEqual(result['false_alerts_per_negative_hour'], 600)
        self.assertEqual(result['unavailable'], 1)
        self.assertEqual(result['event_recall'], 0)
        self.assertEqual(result['confusion']['other']['drone'], 2)

    def test_holdout(self):
        labels = list(ev.CATEGORIES)
        rows = [self.record(name, labels) | dict(split=split)
                for name, split in zip('abc', ev.SPLITS)]
        manifest = self.root / 'manifest.json'
        manifest.write_text(json.dumps(rows))
        digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
        for flags, name in [([], 'b'), (['--test-sha256', digest], 'c')]:
            with patch('sys.argv', ['evaluation', str(manifest), '--model', 'local', *flags]), \
                    patch('evaluation.classify', return_value='ambient') as mock, patch('builtins.print'):
                self.assertEqual(ev.main(), 0)
                self.assertEqual(mock.call_count, len(labels))
                self.assertEqual(mock.call_args.args[0], name.encode() * ev.SIZE)
