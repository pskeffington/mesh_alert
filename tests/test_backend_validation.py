"""Backend-only tests. The HTTP peer is a test double and no radio is created."""
import base64
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import wave

from benchmarks.backend_controls import controls, summarize
import monitor
import review_store


def completion(label='drone', **extra):
    message = dict(content=label, role='assistant', **extra)
    return dict(choices=[dict(message=message, finish_reason='stop')])


def response(body, status=200):
    result = Mock(status=status, length=0)
    result.read.return_value = json.dumps(body).encode()
    return result


class BackendValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = dict(controls())
        with wave.open(io.BytesIO(cls.samples['fan'])) as audio:
            cls.pcm = audio.readframes(48000)

    def test_synthetic_wav_decode_control(self):
        decoded = []
        for name in ('fan', 'rain'):
            with wave.open(io.BytesIO(self.samples[name])) as audio:
                self.assertEqual(audio.getparams()[:4], (1, 2, 16000, 48000))
                decoded.append(audio.readframes(48000))
        self.assertEqual(len(decoded[0]), monitor.SIZE)
        self.assertNotEqual(*decoded)
        with self.assertRaises(wave.Error):
            wave.open(io.BytesIO(self.samples['invalid']))

    def test_invalid_container_never_reaches_provider(self):
        valid = self.samples['fan']
        cases = [self.samples['invalid'], self.samples['bad-wav'], valid[:-1],
                 valid + b'x', bytearray(valid), None]
        # Corrupt each canonical header field while preserving the payload.
        for offset in (0, 4, 8, 12, 16, 20, 22, 24, 28, 32, 34, 36, 40):
            cases.append(valid[:offset] + bytes([valid[offset] ^ 1]) + valid[offset+1:])
        for provider in ('input_audio', 'audio_url'):
            endpoint = Mock()
            endpoint.return_value.getresponse.return_value = response(completion())
            for i, data in enumerate(cases):
                with self.subTest(provider=provider, case=i), self.assertRaises(ValueError):
                    monitor.request_label(data, 'fixture', 8000, provider, endpoint)
            endpoint.assert_not_called()

    def test_invalid_transport_never_reaches_provider(self):
        endpoint = Mock()
        for provider in ('fft', 'unexpected', None):
            with self.subTest(provider=provider), self.assertRaises(ValueError):
                monitor.request_label(self.samples['rain'], 'fixture', 8000, provider, endpoint)
        endpoint.assert_not_called()

    def test_single_label_and_unknown(self):
        self.assertEqual(monitor.LABELS, ('drone', 'aircraft', 'vehicle', 'machinery',
                                          'ambient', 'unknown'))
        for label in monitor.LABELS:
            with self.subTest(label=label):
                endpoint = Mock()
                client = endpoint.return_value
                client.getresponse.return_value = response(completion(label))
                self.assertEqual(monitor.classify(self.pcm, 'fixture', 8000, endpoint=endpoint), label)
                client.close.assert_called_once()
                request = json.loads(client.request.call_args.args[2])
                attachment = request['messages'][0]['content'][0]['input_audio']['data']
                self.assertEqual(base64.b64decode(attachment, validate=True), self.samples['fan'])

    def run_clips(self, results, ages):
        args = monitor.configuration([])
        args.endpoint = Mock()
        args.endpoint.return_value.getresponse.side_effect = results
        queue = Mock()
        queue.get.side_effect = [(seq, 100 - age, self.pcm)
                                 for seq, age in enumerate(ages, 1)] + [None]
        output = io.StringIO()
        with patch('monitor.queue.Queue', return_value=queue), patch('monitor.threading.Thread'), \
                patch('monitor.time.monotonic', return_value=100), \
                patch.dict(os.environ, {'NOTIFY_SOCKET': '', 'RUNTIME_DIRECTORY': '',
                                        'STATE_DIRECTORY': ''}), contextlib.redirect_stdout(output):
            monitor.run(None, args)
        self.assertEqual(args.endpoint.return_value.close.call_count, len(ages))
        self.assertNotIn('SENSITIVE', output.getvalue())
        return [json.loads(line) for line in output.getvalue().splitlines()]

    def test_failure_breaks_confirmation(self):
        multiple = completion()
        multiple['choices'] *= 2
        cases = [
            ('multiple', response(multiple)), ('prose', response(completion('drone SENSITIVE'))),
            ('two labels', response(completion('drone aircraft'))),
            ('empty', response(completion(''))), ('wrong type', response(completion(['drone']))),
            ('refusal', response(completion(refusal='SENSITIVE'))),
            ('timeout', TimeoutError('SENSITIVE')), ('refused', ConnectionRefusedError('SENSITIVE')),
            ('unavailable', response(completion(), 503)),
        ]
        for name, invalid in cases:
            with self.subTest(name=name):
                rows = self.run_clips([response(completion()), invalid, response(completion())],
                                      [0.1, 0.1, 0.1])
                self.assertEqual([r['label'] for r in rows], ['drone', 'unavailable', 'drone'])
                self.assertTrue(all('alert' not in r and r['radio'] == 'disabled' for r in rows))

    def test_malformed_response_metadata(self):
        for metadata in (dict(function_call={'name': 'SENSITIVE'}), dict(tool_calls=False),
                         dict(refusal=0), dict(refusal={})):
            with self.subTest(metadata=list(metadata)):
                rows = self.run_clips([response(completion()), response(completion(**metadata))],
                                      [0.1, 0.1])
                self.assertEqual(rows[-1]['label'], 'unavailable')
                self.assertNotIn('alert', rows[-1])

    def test_malformed_json_numbers(self):
        raw = response(dict(completion(), extra=float('nan')))
        with self.assertRaises(ValueError):
            monitor.classify(self.pcm, 'fixture', 8000, endpoint=lambda _: Mock(
                getresponse=Mock(return_value=raw)))

    def test_cli_evidence_fail_closed(self):
        token = b'mtmd batch encoding done in 100 ms\naudio decoded (batch 1/1) in 33 ms'
        error = b'failed to decode buffer as either image/audio/video'
        good = Mock(stdout=b'ambient\n', stderr=token, returncode=0)
        self.assertTrue(summarize('fan', good)['passed'])
        self.assertFalse(summarize('invalid', good)['passed'])
        refused = Mock(stdout=b'', stderr=error, returncode=1)
        self.assertTrue(summarize('invalid', refused)['passed'])
        for code, log, out in ((0, b'', b'drone'), (1, token, b'drone'),
                               (0, token, b'drone SENSITIVE'), (0, error, b'drone')):
            result = Mock(stdout=out, stderr=log, returncode=code)
            report = summarize('fan', result)
            self.assertFalse(report['passed'])
            self.assertNotIn('SENSITIVE', str(report))
        for code, log in ((-9, error), (1, error + b' does not support audio input')):
            self.assertFalse(summarize('invalid', Mock(stdout=b'', stderr=log,
                                                       returncode=code))['passed'])

    def test_stale_and_boundary(self):
        rows = self.run_clips([response(completion()) for _ in range(4)], [0, 6.001, 6, 0])
        self.assertEqual([r['label'] for r in rows], ['drone', 'stale', 'drone', 'drone'])
        self.assertEqual([r.get('status') for r in rows], [None, None, None, 'dry-run'])

    def test_backend_round_trip(self):
        rows = self.run_clips([response(completion()) for _ in range(3)], [0.2] * 3)
        self.assertEqual([r.get('status') for r in rows], [None, 'dry-run', None])
        batch = [review_store.project(row) for row in rows]
        key = batch[1][0]
        with tempfile.TemporaryDirectory() as directory, patch('pathlib.Path.home',
                                                               return_value=Path(directory)):
            with contextlib.closing(review_store.connect()) as db:
                self.assertEqual(review_store.ingest(db, batch + batch), 3)
                review_store.decide(db, key, 'acknowledged')
            with contextlib.closing(review_store.connect()) as db:
                self.assertEqual(review_store.ingest(db, batch), 0)
                self.assertEqual(len(review_store.records(db)), 3)
                review_store.decide(db, key, 'acknowledged')
                review_store.decide(db, key, 'dismissed')
                row, = review_store.records(db, key)
                self.assertEqual((row['id'], row['label'], row['status'], row['state']),
                                 (key, 'drone', 'dry-run', 'dismissed'))
                self.assertEqual([event[0] for event in row['history']],
                                 ['acknowledged', 'dismissed'])
                with self.assertRaises(review_store.ReviewError):
                    review_store.decide(db, key, 'acknowledged')
