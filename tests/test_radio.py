import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import monitor


class RadioTests(unittest.TestCase):
    def setUp(self):
        self.args = monitor.configuration(['--port', '/dev/ttyACM0', '--channel', '1'])
        self.radio = Mock()
        self.radio.isConnected.is_set.return_value = True
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env = patch.dict(os.environ, {'STATE_DIRECTORY': directory.name,
                                     'RUNTIME_DIRECTORY': directory.name, 'NOTIFY_SOCKET': ''})
        env.start()
        self.addCleanup(env.stop)

    def replay(self, labels, radio):
        # Feed complete clips deterministically, without the live queue dropping any.
        feeder = Mock()
        feeder.get.side_effect = [(i, monitor.time.monotonic(), bytes(monitor.SIZE))
                                  for i in range(1, len(labels)+1)] + [None]
        output = io.StringIO()
        with patch('monitor.queue.Queue', return_value=feeder), patch('monitor.threading.Thread'), \
                patch('monitor.classify', side_effect=labels), contextlib.redirect_stdout(output):
            monitor.run(None, self.args, radio)
        return [json.loads(line) for line in output.getvalue().splitlines()]

    def test_suppression(self):
        rows = self.replay(['drone']*4, self.radio)
        self.radio.sendText.assert_called_once_with(
            'A01 POSSIBLE DRONE audio ' + rows[1]['utc'] + ' VERIFY', channelIndex=1, wantAck=False)
        self.assertEqual(rows[1]['status'], 'submitted')
        self.replay(['drone']*2, self.radio)
        self.radio.sendText.assert_called_once()

    def test_official_client_encoded_advisory(self):
        import importlib.util
        if importlib.util.find_spec('meshtastic') is None:
            self.skipTest('optional client absent')
        from meshtastic.protobuf import mesh_pb2, portnums_pb2
        from meshtastic.serial_interface import SerialInterface

        class InMemoryRadio:
            # Bind the installed client's encoders only. No serial constructor,
            # reader, transmitter or real transport exists on this object.
            sendText = SerialInterface.sendText
            sendData = SerialInterface.sendData
            _sendPacket = SerialInterface._sendPacket
            myInfo = None
            noProto = False
            localNode = Mock()
            localNode.localConfig.lora.hop_limit = 3
            isConnected = Mock()
            isConnected.is_set.return_value = True
            _generatePacketId = Mock(return_value=1)

            def __init__(self):
                self.frames = []

            def _sendToRadio(self, frame):
                self.frames.append(frame.SerializeToString())

        client = InMemoryRadio()
        self.args.channel = 7
        rows = self.replay(['drone', 'drone', 'drone'], client)
        self.replay(['drone', 'drone'], client)
        self.assertEqual(len(client.frames), 1)
        packet = mesh_pb2.ToRadio.FromString(client.frames[0]).packet
        self.assertEqual(packet.channel, 7)
        self.assertEqual(packet.to, 0xffffffff)
        self.assertFalse(packet.want_ack)
        self.assertEqual(packet.decoded.portnum, portnums_pb2.PortNum.TEXT_MESSAGE_APP)
        self.assertEqual(packet.decoded.payload,
                         f'A01 POSSIBLE DRONE audio {rows[1]["utc"]} VERIFY'.encode('ascii'))

    def test_failed_send_never_replayed(self):
        self.radio.sendText.side_effect = TimeoutError
        with self.assertRaises(ConnectionError):
            self.replay(['drone']*2, self.radio)
        self.replay(['drone']*2, self.radio)
        self.radio.sendText.assert_called_once()

    def test_disconnected(self):
        self.radio.isConnected.is_set.return_value = False
        with self.assertRaises(ConnectionError):
            self.replay(['drone']*2, self.radio)
        self.radio.sendText.assert_not_called()

    def test_outage_and_recovery(self):
        rows = self.replay(['drone', TimeoutError(), 'drone', 'drone'], None)
        self.assertEqual(rows[1]['label'], 'unavailable')
        self.assertNotIn('alert', rows[2])
        self.assertEqual(rows[3]['status'], 'dry-run')

    def test_config(self):
        self.assertIsNone(monitor.configuration([]).port)
        for flags in (['--port', '/dev/ttyUSB0'], ['--station', 'bad station'],
                      ['--port', 'auto', '--channel', '0'], ['--ai-port', '0']):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                monitor.configuration(flags)


class OfficialClient(unittest.TestCase):
    def test_api_without_connecting(self):
        import inspect
        import importlib.util
        if importlib.util.find_spec('meshtastic') is None:
            self.skipTest('optional client absent')
        from meshtastic.serial_interface import SerialInterface
        inspect.signature(SerialInterface).bind(devPath='/dev/ttyACM0')
        inspect.signature(SerialInterface.sendText).bind(
            None, 'test', channelIndex=1, wantAck=False)
