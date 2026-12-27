import base64
import io
import json
import unittest
import wave
from unittest.mock import patch

from monitor import SIZE, classify


class Providers(unittest.TestCase):
    @patch('monitor.HTTPConnection')
    def test_audio_transport(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status, response.length = 200, 0
        response.read.return_value = b'{"choices":[{"finish_reason":"stop","message":{"content":"unknown"}}]}'
        pcm = bytes(range(256)) * 375
        for provider in ('input_audio', 'audio_url'):
            self.assertEqual(classify(pcm, 'local', 8080, provider), 'unknown')
            connection.assert_called_with('127.0.0.1', 8080, timeout=6)
            body = json.loads(connection.return_value.request.call_args.args[2])
            part = body['messages'][0]['content'][0][provider]
            encoded = part.get('data') or part['url'].split(',')[1]
            with wave.open(io.BytesIO(base64.b64decode(encoded))) as wav:
                self.assertEqual(wav.getparams()[:4], (1, 2, 16000, 48000))
                self.assertEqual(wav.readframes(48000), pcm)

    @patch('monitor.HTTPConnection')
    def test_fail_closed(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status, response.length = 200, 0
        good = '{"choices":[{"finish_reason":"stop","message":{"content":"drone"}}]}'
        for raw in (good.replace('stop', 'length'), good.replace('"stop"', 'null'),
                    good.replace('drone', 'drone!'),
                    good.replace('{"content":"drone"}', 'null'),
                    good.replace('"message"', '"error":{},"message"'),
                    good.replace('"content"', '"error":{},"content"'), '{"error":{},' + good[1:],
                    '{"choices":[],' + good[1:], good + ' '*16384, '{}', 'null'):
            response.read.return_value = raw.encode()
            with self.assertRaises((ValueError, KeyError)):
                classify(bytes(SIZE), 'local', 8000)
        with self.assertRaises(ValueError):
            classify(b'', 'local', 8000)
