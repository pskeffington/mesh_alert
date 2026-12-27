import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock
import numpy as np
from rotor import RATE, monitor, score

t = np.arange(RATE) / RATE
rng = np.random.default_rng(42)
noise = rng.normal(0, 250, RATE)
silent = bytes(2 * RATE)


def tone(n):
    return (noise + sum(3000*np.sin(2*np.pi*180*i*t) for i in range(1,n+1))).astype('<i2').tobytes()


buzz = tone(7)


def run(data, radio=None):
    out = io.StringIO()
    with redirect_stdout(out):
        monitor(io.BytesIO(data), 'N1', radio, 2)
    return [json.loads(line) for line in out.getvalue().splitlines()]


class Tests(unittest.TestCase):
    def test_controls(self):
        for frame in [silent, tone(0), tone(1), tone(3)]:
            self.assertLess(score(frame), 5)

    def test_transient(self):
        self.assertEqual(run(buzz*2 + silent + buzz*2 + buzz[:400]), [])

    def test_latch(self):
        rows = run(buzz*9)
        self.assertEqual([r['audio_second'] for r in rows], [3])
        self.assertEqual(rows[0]['status'], 'dry-run')

    def test_radio(self):
        radio = Mock()
        rows = run(buzz*3 + silent*10 + buzz*3 + silent*110 + buzz*3, radio)
        self.assertEqual([r['audio_second'] for r in rows], [3,129])
        self.assertEqual(radio.sendText.call_count, 2)
        radio.sendText.assert_called_with(rows[-1]['text'], channelIndex=2, wantAck=False)

    def test_error(self):
        radio = Mock()
        radio.sendText.side_effect = OSError()
        with self.assertRaises(OSError):
            run(buzz*3, radio)

    def test_model_override(self):
        model = Mock()
        model.detect.return_value = {'drone_detected':False}
        out = io.StringIO()
        with redirect_stdout(out):
            monitor(io.BytesIO(buzz*3), 'N1', model=model)
        self.assertEqual(out.getvalue(), '')
        self.assertEqual(model.detect.call_count, 3)
