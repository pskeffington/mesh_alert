import configparser
import json
import os
from pathlib import Path
import queue
import threading
import tempfile
import unittest
from unittest.mock import patch

from monitor import Gate, SIZE, capture
from reliability import Reliability, check


class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.env = patch.dict(os.environ, {
            'STATE_DIRECTORY': tmp.name, 'RUNTIME_DIRECTORY': tmp.name,
            'NOTIFY_SOCKET': ''
        })
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_restart_keeps_suppression_not_partial_hits(self):
        with patch('time.monotonic', return_value=10), patch('time.time', return_value=500):
            service = Reliability('A', Gate(), live=True)
            self.assertFalse(service.update(1, 'drone', 10))
            service = Reliability('A', Gate(), live=True)
            self.assertFalse(service.update(1, 'drone', 10))
            self.assertTrue(service.update(2, 'drone', 10))
            self.assertFalse(Reliability('A', Gate()).gate.active)
        with patch('time.monotonic', return_value=5), patch('time.time', return_value=540):
            service = Reliability('A', Gate(), live=True)
            self.assertTrue(service.gate.active)
            for seq in range(1, 5):
                service.update(seq, 'ambient', 5)
            service = Reliability('A', Gate(), live=True)
            self.assertFalse(service.gate.active)
            self.assertFalse(service.update(1, 'drone', 8))
            self.assertFalse(service.update(2, 'drone', 84))
            self.assertTrue(service.update(3, 'drone', 85))

    def test_corruption_and_write_errors_fail_closed(self):
        service = Reliability('A', Gate())
        service.update(1, 'drone', 1)
        with patch('os.replace', side_effect=OSError):
            with self.assertRaises(OSError):
                service.update(2, 'drone', 2)
        self.assertEqual(list(self.root.iterdir()), [])
        service.path.write_text('{"active":false,"until":NaN}')
        with self.assertRaises(ValueError):
            Reliability('A', Gate())

    @patch('reliability.socket.socket')
    def test_watchdog_and_health(self, sock):
        os.environ['NOTIFY_SOCKET'] = '@test'
        health = self.root / 'health.json'
        self.assertEqual(check(health)['state'], 'unavailable')
        service = Reliability('A', Gate())
        row = dict(clip=1, label='unavailable', skipped=0, extra='private')
        service.record(row)
        self.assertEqual(check(health)['state'], 'degraded')
        self.assertNotIn('private', health.read_text())
        sock.return_value.__enter__.return_value.sendto.assert_called_once_with(
            b'WATCHDOG=1\nSTATUS=degraded clip=1 label=unavailable', '\0test')
        row.update(clip=2, label='ambient', radio='disconnected')
        service.record(row)
        self.assertEqual(check(health)['state'], 'degraded')
        row.update(clip=3, radio='connected')
        service.record(row)
        self.assertEqual(check(health)['state'], 'ok')
        with patch('time.monotonic', return_value=json.loads(health.read_text())['completed']+30):
            self.assertEqual(check(health)['state'], 'stalled')

    def test_fractional_deadline(self):
        path = self.root / 'health.json'
        completed = 2.001
        path.write_text(json.dumps(dict(completed=completed, state='ok')))
        for delta, state in [(-1, 'stalled'), (29.999, 'ok'), (30, 'stalled')]:
            with patch('time.monotonic', return_value=completed + delta):
                self.assertEqual(check(path)['state'], state)

    def test_slow_consumer_keeps_only_latest_full_clip(self):
        # Reuse one synthetic window. This tests backlog, not elapsed uptime.
        eof = threading.Event()
        clips = queue.Queue(maxsize=1)
        data = bytes(SIZE)

        class Source:
            remaining = 28800

            def read(self, size):
                if self.remaining:
                    self.remaining -= 1
                    return data
                eof.set()
                return b'partial'

        producer = threading.Thread(target=capture, args=(Source(), clips), daemon=True)
        producer.start()
        self.assertTrue(eof.wait(10))
        sequence, _, payload = clips.get(timeout=1)
        self.assertEqual(sequence, 28800)
        self.assertIs(payload, data)
        self.assertIsNone(clips.get(timeout=1))
        producer.join(timeout=1)
        self.assertFalse(producer.is_alive())

    def test_service(self):
        root = Path(__file__).resolve().parents[1]
        unit = (root / 'deploy/systemd/mesh-alert.service').read_text()
        self.assertEqual(unit, (root / 'mesh-alert.service').read_text())
        config = configparser.ConfigParser(interpolation=None)
        config.read_string(unit)
        service = config['Service']
        self.assertEqual(service['NotifyAccess'], 'all')
        self.assertEqual(service['WatchdogSec'], '30')
        self.assertEqual(service['Restart'], 'always')
        self.assertEqual(service['KillMode'], 'control-group')
