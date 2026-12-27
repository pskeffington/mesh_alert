import argparse
import ssl
import tempfile
import unittest
from unittest.mock import patch

import lan


def parse(*args):
    parser = argparse.ArgumentParser()
    lan.add_ai_options(parser)
    return parser.parse_args(args)


class LANTests(unittest.TestCase):
    def test_literal_ranges(self):
        for host in ('10.0.0.1', '10.255.255.254', '172.16.0.1',
                     '172.31.255.254', '192.168.0.1', '192.168.255.254'):
            self.assertEqual(lan.private_ipv4(host), host)
        for host in (None, 167772161, 'localhost', '127.0.0.1', '0.0.0.0', '10.1',
                     '10.00.0.1', '10.0.0.1:443', '10.0.0.1\n', 'https://10.0.0.1',
                     '10.0.0.1@8.8.8.8', '::1', '::ffff:10.0.0.1', '172.15.255.255',
                     '172.32.0.0', '100.64.0.1', '192.0.2.1', '169.254.169.254',
                     '192.169.0.1', '8.8.8.8', '239.0.0.1', '255.255.255.255'):
            with self.subTest(host=host), self.assertRaises(ValueError):
                lan.private_ipv4(host)

    def test_loopback_is_default_and_never_silently_downgrades(self):
        self.assertIsNone(lan.endpoint(parse()))
        self.assertIsNone(lan.endpoint(parse('--ai-host', '127.0.0.1')))
        with self.assertRaises(ValueError):
            lan.endpoint(parse('--ai-ca', 'ca.pem'))

    def test_untrusted_or_invalid_endpoint_rejected_before_capture(self):
        with tempfile.NamedTemporaryFile() as invalid:
            invalid.write(b'not a certificate')
            invalid.flush()
            for args in (['--ai-host', '10.1.2.3'],
                         ['--ai-host', '10.1.2.3', '--ai-ca', invalid.name],
                         ['--ai-host', '10.1.2.3', '--ai-ca', invalid.name + '.missing'],
                         ['--ai-host', '8.8.8.8', '--ai-ca', invalid.name]):
                with self.subTest(args=args), self.assertRaises(ValueError):
                    lan.endpoint(parse(*args))

    def test_https_verified_context_and_fixed_destination(self):
        args = parse('--ai-host', '192.168.1.7', '--ai-ca', 'ca.pem')
        with patch.object(ssl.SSLContext, 'load_verify_locations') as load:
            factory = lan.endpoint(args)
            load.assert_called_once_with(cafile='ca.pem')
        args.ai_host = '8.8.8.8'
        with patch('lan.http.client.HTTPSConnection') as https:
            factory(8443)
            ctx = https.call_args.kwargs['context']
            https.assert_called_once_with("192.168.1.7", 8443, timeout=6, context=ctx)
            self.assertTrue(ctx.check_hostname)
            self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)
            self.assertEqual(ctx.get_ca_certs(), [])
            for port in (0, 65536, True, '443'):
                with self.assertRaises(ValueError):
                    factory(port)
            https.assert_called_once()
