import contextlib
import io
import json
from pathlib import Path
import ssl
import tempfile
import unittest
from unittest.mock import patch
import wave

import camera_check as camera
import clock_check as clock
import private_inventory as inventory


def response(media):
    body = b'v=0\r\n' + media
    return io.BytesIO(b'RTSP/1.0 200 OK\r\nCSeq: 1\r\nContent-Type: application/sdp\r\n'
                      b'Content-Length: ' + str(len(body)).encode() + b'\r\n\r\n' + body)


class InventoryTests(unittest.TestCase):
    def test_protection_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp, patch('pathlib.Path.home', return_value=Path(tmp)):
            root = Path(tmp) / '.config/mesh-alert'
            root.mkdir(parents=True, mode=0o700)
            file = root / 'private.json'
            for data in ('{"sources":[],"sources":[]}', '{"meshtastic":{"enabled":true}}', '['):
                file.write_text(data)
                file.chmod(0o600)
                with self.assertRaises(ValueError):
                    inventory.load()
            file.write_text('{}')
            self.assertEqual(inventory.load(), {})
            file.chmod(0o644)
            with self.assertRaises(ValueError):
                inventory.load()
            file.rename(root / 'other')
            file.symlink_to(root / 'other')
            with self.assertRaises(OSError):
                inventory.load()

    def test_fixed_aliases_only(self):
        records = [dict(alias=name.lower().replace(' ', '_'), url=None) for name in inventory.ALIASES]
        self.assertEqual(tuple(inventory.registry(dict(sources=records))), inventory.ALIASES)
        with self.assertRaises(ValueError):
            inventory.registry(dict(sources=records + records))
        with self.assertRaises(KeyError):
            inventory.registry(dict(sources=[dict(alias='Other')]))


class CameraTests(unittest.TestCase):
    def test_generated_format(self):
        # Generate a silent in-memory PCM control, advertise only its format.
        control = io.BytesIO()
        with wave.open(control, 'wb') as audio:
            audio.setparams((1, 2, 16000, 0, 'NONE', ''))
            audio.writeframes(bytes(32000))
        with wave.open(io.BytesIO(control.getvalue())) as audio:
            fmt = f'L16/{audio.getframerate()}/{audio.getnchannels()}'.encode()
        for codec in (fmt, b'MPEG4-GENERIC/48000/2', b'opus/48000/2'):
            stream = response(b'm=audio 0 RTP/AVP 97\r\na=rtpmap:97 ' + codec + b'\r\n')
            self.assertEqual(camera.compatibility(camera.description(stream)), 'compatible-advertised')

    def test_direction(self):
        for flag in ('a=inactive', 'a=recvonly'):
            self.assertEqual(camera.compatibility(f'v=0\n{flag}\nm=audio 0 RTP/AVP 8'), 'unsupported')
            self.assertEqual(camera.compatibility(f'v=0\nm=audio 0 RTP/AVP 8\n{flag}'), 'unsupported')
            self.assertEqual(camera.compatibility(f'v=0\n{flag}\nm=audio 0 RTP/AVP 8\na=sendonly'),
                             'compatible-advertised')

    def test_unusable_and_malformed(self):
        for media, expected in [(b'm=video 0 RTP/AVP 96', 'no-audio'),
                                (b'm=audio 0 RTP/AVP 96\r\na=rtpmap:99 L16/16000', 'unsupported'),
                                (b'm=audio 0 RTP/AVP 8\r\na=inactive', 'unsupported')]:
            self.assertEqual(camera.compatibility(camera.description(response(media))), expected)
        valid = response(b'm=audio 0 RTP/AVP 0').getvalue()
        for data in (valid[:-1], valid.replace(b'200 OK', b'302 Redirect'),
                     valid.replace(b'CSeq: 1', b'CSeq: 9'), valid.replace(b'Content-Length:', b'Content-Length: 999999')):
            with self.assertRaises(ValueError):
                camera.description(io.BytesIO(data))

    @patch('camera_check.socket.create_connection')
    def test_description_only(self, connect):
        sock = connect.return_value.__enter__.return_value
        sock.makefile.return_value = response(b'm=audio 0 RTP/AVP 8')
        self.assertEqual(camera.describe('placeholder', ('placeholder', 554, False)),
                         'compatible-advertised')
        sock.sendall.assert_called_once()
        self.assertTrue(sock.sendall.call_args.args[0].startswith(b'DESCRIBE '))
        self.assertNotIn(b'PLAY', sock.sendall.call_args.args[0])

    @patch('camera_check.ssl.SSLContext')
    @patch('camera_check.socket.create_connection')
    def test_tls_rejection_has_no_plaintext_retry(self, connect, context):
        context.return_value.wrap_socket.side_effect = ssl.SSLError()
        with self.assertRaises(ssl.SSLError):
            camera.describe('placeholder', ('placeholder', 322, True))
        context.assert_called_once_with(ssl.PROTOCOL_TLS_CLIENT)
        connect.assert_called_once()
        connect.return_value.__enter__.return_value.sendall.assert_not_called()

    def test_output_has_no_exception_text(self):
        with patch('camera_check.load', side_effect=ValueError('sensitive')), \
                patch('sys.argv', ['camera_check.py']), patch('camera_check.signal.signal'), \
                patch('camera_check.resource.setrlimit'), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(camera.main(), 1)
        self.assertEqual([json.loads(line) for line in out.getvalue().splitlines()],
                         [dict(source=name, status='invalid-config') for name in inventory.ALIASES])


class ClockTests(unittest.TestCase):
    def test_station_flags(self):
        cookie = bytes(range(8))
        packet = bytearray(48)
        packet[0], packet[1], packet[47] = 0x24, 1, 1
        packet[24:32] = cookie
        self.assertEqual(clock.ntp_status(packet, cookie), 'reports-synchronized')
        packet[0] |= 0xc0
        self.assertEqual(clock.ntp_status(packet, cookie), 'unsynchronized')
        packet[1] = 0
        self.assertEqual(clock.ntp_status(packet, cookie), 'unknown')
        for bad in (packet[:24], bytes(48), packet[:24] + bytes(24)):
            with self.assertRaises(ValueError):
                clock.ntp_status(bad, cookie)

    @patch('clock_check.subprocess.run')
    def test_chrony_flags_without_measurements(self, run):
        for flag, state in [(b'Normal', 'reports-synchronized'),
                            (b'Not synchronised', 'unsynchronized'), (b'Other', 'unknown')]:
            run.return_value.stdout = b'Leap status : ' + flag + b'\n'
            self.assertEqual(clock.host_check(), ('chrony', state))
            self.assertEqual(run.call_args.args[0][-1], 'tracking')

    @patch('clock_check.load')
    @patch('clock_check.host_check', return_value=('kernel', 'unknown'))
    def test_host_mode_ignores_inventory(self, host, load):
        with patch('sys.argv', ['clock_check.py', '--host-clock']), \
                patch('clock_check.resource.setrlimit'), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(clock.main(), 1)
        load.assert_not_called()
        self.assertEqual(json.loads(out.getvalue()), dict(availability='available', clock='unknown', source='kernel'))
