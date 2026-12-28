import base64
import json
import unittest
from unittest.mock import Mock, patch

from benchmarks.probe import probe
from monitor import SIZE


def response(status=200, label='ambient'):
    res = Mock(status=status, length=0)
    res.read.return_value = json.dumps({'choices': [
        {'finish_reason': 'stop', 'message': {'content': label}}]}).encode()
    return res


class ProbeTests(unittest.TestCase):
    clips = [bytes(SIZE), bytes([1]) * SIZE]

    @patch('monitor.HTTPConnection')
    def test_local_provider_cannot_qualify_server(self, connect):
        with self.assertRaises(ValueError):
            probe(self.clips, 'local', 8000, 'fft')
        connect.assert_not_called()

    @patch('monitor.HTTPConnection')
    def test_controls(self, connect):
        conn = connect.return_value
        conn.getresponse.side_effect = [response(), response(422), response(label='vehicle')]
        result = probe(self.clips, 'local', 8000, 'input_audio')
        self.assertEqual(result['labels'], ['ambient', 'vehicle'])
        self.assertEqual(result['invalid_wav_status'], 422)
        bodies = [json.loads(call.args[2]) for call in conn.request.call_args_list]
        headers = [base64.b64decode(b['messages'][0]['content'][0]['input_audio']['data'])[:4]
                   for b in bodies]
        self.assertEqual(headers, [b'RIFF', b'INVA', b'RIFF'])

    @patch('monitor.HTTPConnection')
    def test_no_false_qualification(self, connect):
        for status in (200, 401, 429, 500):
            connect.return_value.getresponse.side_effect = [response(), response(status)]
            with self.assertRaises(ValueError):
                probe(self.clips, 'local', 8000, 'audio_url')
        with self.assertRaises(ValueError):
            probe([self.clips[0]] * 2, 'local', 8000, 'input_audio')
