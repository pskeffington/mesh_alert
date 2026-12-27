import base64
import io
import json
import threading
import unittest
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch
from monitor import classify, Gate, SIZE


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.server.body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.route = self.path
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"choices":[{"finish_reason":"stop","message":{"content":"drone"}}]}')


class AudioTests(unittest.TestCase):
    def test_wav(self):
        data = b'\x01\x00' * (SIZE//2)
        try:
            listener = HTTPServer(('127.0.0.1', 0), Handler)
        except PermissionError:
            self.skipTest('loopback forbidden')
        with listener as server:
            worker = threading.Thread(target=server.handle_request, daemon=True)
            worker.start()
            self.assertEqual(classify(data, 'local', server.server_port), 'drone')
            worker.join()
            self.assertEqual(server.route, '/v1/chat/completions')
            clip = server.body['messages'][0]['content'][0]['input_audio']
            with wave.open(io.BytesIO(base64.b64decode(clip['data']))) as wav:
                self.assertEqual(wav.getparams()[:4], (1, 2, 16000, 48000))
                self.assertEqual(wav.readframes(48000), data)

    def test_invalid(self):
        with patch('monitor.HTTPConnection') as conn:
            res = conn.return_value.getresponse.return_value
            res.length = 0
            res.status = 200
            res.read.return_value = b'{"choices":[{"finish_reason":"stop","message":{"content":"drone or vehicle"}}]}'
            with self.assertRaises(ValueError):
                classify(bytes(SIZE), 'local', 8000)

    def test_gap(self):
        gate = Gate()
        for i, label in [(1,'drone'), (3,'drone'), (4,'unavailable'), (5,'drone')]:
            self.assertFalse(gate.update(i, label, i))
        self.assertTrue(gate.update(6, 'drone', 6))
        self.assertFalse(gate.update(7, 'drone', 200))
        for i in range(8,12):
            gate.update(i, 'ambient', 210+i)
        self.assertFalse(gate.update(12, 'drone', 230))
        self.assertTrue(gate.update(13, 'drone', 233))
