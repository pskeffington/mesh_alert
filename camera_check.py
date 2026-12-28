"""One-shot RTSP description only. No playback, demux, storage or inference."""
import json
import re
import resource
import signal
import socket
import ssl
from urllib.parse import urlsplit

from lan import private_ipv4
from private_inventory import SafeParser, ALIASES, load, registry


def endpoint(value):
    if not isinstance(value, str) or not value.isascii() or not 1 <= len(value) <= 4096:
        raise ValueError
    if any(not 33 <= ord(c) <= 126 for c in value) or '\\' in value:
        raise ValueError
    parsed = urlsplit(value)
    if (parsed.scheme not in ('rtsp', 'rtsps') or parsed.username is not None
            or (parsed.scheme == 'rtsp' and parsed.query)
            or parsed.fragment or not parsed.path or parsed.port == 0):
        raise ValueError
    return (private_ipv4(parsed.hostname), parsed.port or (322 if parsed.scheme == 'rtsps' else 554),
            parsed.scheme == 'rtsps')


def description(stream):
    headers = {}
    total = 0
    status = stream.readline(1025)
    if not re.fullmatch(rb'RTSP/1\.0 200 [^\r\n]*\r\n', status):
        raise ValueError
    while True:
        line = stream.readline(4097)
        total += len(line)
        if total > 16384 or not line.endswith(b'\r\n'):
            raise ValueError
        if line == b'\r\n':
            break
        name, value = line[:-2].split(b':', 1)
        name = name.lower()
        if name in headers:
            raise ValueError
        headers[name] = value.strip()
    if (headers.get(b'cseq') != b'1' or
            headers[b'content-type'].split(b';')[0].lower() != b'application/sdp'):
        raise ValueError
    size = int(headers[b'content-length'])
    if not 1 <= size <= 65536:
        raise ValueError
    body = stream.read(size)
    if len(body) != size or not body.startswith(b'v=0'):
        raise ValueError
    return body.decode('ascii', errors='replace')


def direction(lines, inherited):
    flags = [line.strip() for line in lines if line.strip() in
             ('a=sendonly', 'a=recvonly', 'a=sendrecv', 'a=inactive')]
    if len(flags) > 1:
        raise ValueError
    return flags[0] if flags else inherited


def compatibility(sdp):
    """Report only advertised encodings recognized by the conversion profile."""
    sections = re.split(r'(?m)^m=', sdp)
    if len(sections) == 1:
        raise ValueError
    session = direction(sections[0].splitlines(), 'a=sendrecv')
    audio = False
    for section in sections[1:]:
        lines = section.splitlines()
        fields = lines[0].split()
        if fields[0] != 'audio':
            continue
        audio = True
        if direction(lines, session) in ('a=recvonly', 'a=inactive'):
            continue
        if len(fields) < 4 or fields[2] not in ('RTP/AVP', 'RTP/AVP/TCP'):
            continue
        formats = set(fields[3:])
        if formats.intersection(('0', '8')):
            return 'compatible-advertised'
        for line in lines[1:]:
            match = re.fullmatch(r'a=rtpmap:(\d+) ([\w-]+)/(\d+)(?:/([12]))?', line, re.I)
            if (match and match[1] in formats and 8000 <= int(match[3]) <= 96000
                    and match[2].upper() in ('MPEG4-GENERIC', 'OPUS', 'PCMU', 'PCMA', 'L16')):
                return 'compatible-advertised'
    return 'unsupported' if audio else 'no-audio'


def describe(value, target):
    host, port, secure = target
    with socket.create_connection((host, port), timeout=4) as sock:
        if secure:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.load_default_certs()
            client = context.wrap_socket(sock, server_hostname=host)
        else:
            client = sock
        with client:
            client.sendall(('DESCRIBE ' + value + ' RTSP/1.0\r\nCSeq: 1\r\n'
                            'Accept: application/sdp\r\n\r\n').encode('ascii'))
            with client.makefile('rb') as stream:
                return compatibility(description(stream))


def timeout(*_):
    raise TimeoutError


def check(value, validate):
    try:
        target = endpoint(value)
    except Exception:
        return 'invalid-config'
    if validate:
        return 'configured'
    try:
        signal.alarm(8)
        return describe(value, target)
    except ssl.SSLError:
        return 'tls-unavailable'
    except Exception:
        return 'unavailable'
    finally:
        signal.alarm(0)


def main():
    parser = SafeParser(allow_abbrev=False)
    parser.add_argument('--validate', action='store_true')
    parser.add_argument('--source', choices=ALIASES)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    signal.signal(signal.SIGALRM, timeout)
    try:
        sources = registry(load())
    except Exception:
        sources = {}
    ok = True
    for alias in ((args.source,) if args.source else ALIASES):
        status = check(sources.get(alias), args.validate)
        print(json.dumps(dict(source=alias, status=status)), flush=True)
        ok &= status in ('configured', 'compatible-advertised')
    return 0 if ok else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
