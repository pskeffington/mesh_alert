"""Private-network boundaries using synthetic audio and isolated test transports."""
import contextlib
import io
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import shutil
import socket
import ssl
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

import monitor


class NetworkRadioTests(unittest.TestCase):
    def test_explicit_transport(self):
        tcp = ['--tcp', '10.1.2.3']
        args = monitor.configuration(tcp + ['--channel', '2'])
        self.assertEqual(args.tcp, '10.1.2.3')
        self.assertIsNone(args.port)
        for flags in [tcp, ['--check-radio'], tcp + ['--check-radio', '--channel', '1'],
                      tcp + ['--port', '/dev/ttyUSB0', '--channel', '1'],
                      tcp + ['--provider', 'fft', '--channel', '1'],
                      ['--tcp', 'example.org', '--channel', '1'],
                      ['--tcp', '8.8.8.8', '--check-radio']]:
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                monitor.configuration(flags)

    @patch('monitor.run')
    def test_handshake_only(self, run):
        module = Mock()
        radio = module.TCPInterface.return_value
        args = ['--tcp', '10.1.2.3', '--check-radio']
        with patch.dict('sys.modules', {'meshtastic.tcp_interface': module}):
            for connected in (True, False):
                radio.isConnected.is_set.return_value = connected
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(monitor.main(args), 0 if connected else 1)
                self.assertEqual(json.loads(output.getvalue())['radio'],
                                 'connected' if connected else 'unavailable')
            module.TCPInterface.assert_called_with(hostname='10.1.2.3', portNumber=4403,
                                                    timeout=12, noNodes=True)
            self.assertEqual(radio.close.call_count, 2)
            radio.sendText.assert_not_called()
            run.assert_not_called()

    def test_official_tcp_signature(self):
        import inspect
        import importlib.util
        if importlib.util.find_spec('meshtastic') is None:
            self.skipTest('optional client absent')
        from meshtastic.tcp_interface import TCPInterface
        with patch('meshtastic.tcp_interface.TCPInterface') as connect:
            monitor.open_radio(monitor.configuration(
                ['--tcp', '10.1.2.3', '--check-radio']))
            inspect.signature(TCPInterface).bind(**connect.call_args.kwargs)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers['Content-Length']))
        self.server.posts += 1
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"choices":[{"finish_reason":"stop","message":{"content":"ambient"}}]}')

    def log_message(self, *args):
        pass


class PrivateTLS(unittest.TestCase):
    @unittest.skipUnless(shutil.which('openssl'), 'openssl required')
    def test_real_tls_identity_before_audio(self):
        try:
            server = HTTPServer(('127.0.0.1', 0), Handler)
        except PermissionError:
            self.skipTest('loopback forbidden')
        with server, tempfile.TemporaryDirectory() as directory:
            cert = str(Path(directory) / 'fixture.pem')
            key = str(Path(directory) / 'fixture.key')
            subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                            '-keyout', key, '-out', cert, '-days', '1', '-subj', '/CN=fixture',
                            '-addext', 'subjectAltName=IP:10.1.2.4'], check=True,
                           stderr=subprocess.PIPE)
            unrelated = str(Path(directory) / 'other.pem')
            subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                            '-keyout', str(Path(directory) / 'other.key'), '-out', unrelated,
                            '-days', '1', '-subj', '/CN=other'], check=True, stderr=subprocess.PIPE)
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(cert, key)
            server.socket = context.wrap_socket(server.socket, server_side=True)
            server.posts = 0
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            original = socket.create_connection

            def loopback(address, *args, **kwargs):
                self.assertIn(address[0], ('10.1.2.4', '10.1.2.5'))
                return original(server.server_address, *args, **kwargs)

            def classify(host, ca=cert):
                config = monitor.configuration(['--ai-host', host, '--ai-ca', ca])
                return monitor.classify(bytes(monitor.SIZE), 'test', server.server_port,
                                        endpoint=config.endpoint)

            try:
                with patch('socket.create_connection', side_effect=loopback):
                    with self.assertRaises(ssl.SSLCertVerificationError):
                        classify('10.1.2.5')
                    with self.assertRaises(ssl.SSLCertVerificationError):
                        classify('10.1.2.4', unrelated)
                    self.assertEqual(server.posts, 0)
                    self.assertEqual(classify('10.1.2.4'), 'ambient')
                    self.assertEqual(server.posts, 1)
            finally:
                server.shutdown()
                worker.join()
