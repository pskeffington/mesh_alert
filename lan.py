"""Opt-in HTTPS transport to a private LAN inference server."""
import http.client
import ipaddress
import ssl


LOOPBACK = '127.0.0.1'
_PRIVATE = tuple(ipaddress.IPv4Network(block) for block in
                 ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16'))


def private_ipv4(value):
    """Accept only canonical RFC 1918 dotted-decimal IPv4 literals."""
    if isinstance(value, str):
        try:
            address = ipaddress.IPv4Address(value)
        except ValueError:
            pass
        else:
            if str(address) == value and any(address in block for block in _PRIVATE):
                return value
    raise ValueError('expected a literal RFC 1918 IPv4 address')


def add_ai_options(parser):
    parser.add_argument('--ai-host', default=LOOPBACK,
                        help='127.0.0.1 (default) or a private RFC 1918 IPv4 address')
    parser.add_argument('--ai-ca', metavar='PEM',
                        help='trusted CA file required for LAN HTTPS with IP SAN verification')


def endpoint(args):
    """Validate trust before capture. Return None for the original loopback path."""
    if args.ai_host == LOOPBACK:
        if args.ai_ca is not None:
            raise ValueError('--ai-ca requires a private LAN --ai-host')
        return None
    host = private_ipv4(args.ai_host)
    if not args.ai_ca:
        raise ValueError('LAN inference requires --ai-ca')
    # Start without system CA roots or environment-driven TLS key logging.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    try:
        context.load_verify_locations(cafile=args.ai_ca)
    except (OSError, ValueError) as exc:
        raise ValueError('cannot load LAN CA file') from exc

    def connect(port):
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError('invalid LAN inference port')
        # http.client does not follow redirects or consult proxy settings.
        return http.client.HTTPSConnection(host, port, timeout=6, context=context)

    return connect
