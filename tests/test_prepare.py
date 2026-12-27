from pathlib import Path
import tempfile
import unittest
import wave
import json

from prepare_esc import prepare


class ImportTests(unittest.TestCase):
    def test_local_conversion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'audio').mkdir()
            (root / 'meta').mkdir()
            (root / 'LICENSE').write_text('synthetic test')
            (root / 'meta/esc50.csv').write_text(
                'filename,fold,category,src_file\nexample.wav,4,wind,101\n')
            with wave.open(str(root / 'audio/example.wav'), 'wb') as f:
                f.setparams((1, 2, 44100, 0, 'NONE', ''))
                f.writeframes(bytes(441000))
            prepare(root, root / 'private', 'fixture only')
            row, = json.loads((root / 'private/candidates.json').read_text())
            self.assertEqual((row['split'], row['labels']), ('validation', ['wind']))
            self.assertEqual(row['source'], 'freesound-101')
