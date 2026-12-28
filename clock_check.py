"""Separate status-only clock checks. No clock adjustments or audio inputs."""
import ctypes
import json
import os
import resource
import socket
import subprocess

from private_inventory import SafeParser, load, station


def ntp_status(reply, cookie):
    # Only accept a server reply to this request. Do not calculate or expose time.
    if (len(reply) < 48 or reply[0] & 7 != 4 or (reply[0] >> 3) & 7 not in (3, 4)
            or reply[24:32] != cookie):
        raise ValueError
    if reply[1] == 0:
        return 'unknown'
    if reply[0] >> 6 == 3 or reply[1] >= 16:
        return 'unsynchronized'
    if not any(reply[40:48]):
        return 'unknown'
    return 'reports-synchronized'


def station_check(host):
    cookie = os.urandom(8)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(3)
        client.connect((host, 123))
        client.send(bytes([0x23]) + bytes(39) + cookie)
        return ntp_status(client.recv(1024), cookie)


def host_check():
    # Use only the local Unix control socket. Discard all tracking fields
    # except the synchronization state. Never change daemon or clock settings.
    try:
        result = subprocess.run(['/usr/bin/chronyc', '-n', '-h', '/run/chrony/chronyd.sock',
                                 'tracking'], capture_output=True, timeout=3, check=True,
                                env={'LC_ALL': 'C'})
        for line in result.stdout.splitlines():
            key, _, value = line.partition(b':')
            if key.strip() == b'Leap status':
                if value.strip() in (b'Normal', b'Insert second', b'Delete second'):
                    return 'chrony', 'reports-synchronized'
                if value.strip() == b'Not synchronised':
                    return 'chrony', 'unsynchronized'
                return 'chrony', 'unknown'
    except (OSError, subprocess.SubprocessError):
        pass

    # Read the Linux kernel synchronization flag through glibc. Only the
    # return code matters. No adjustments, offsets or timestamps are exported.
    read_clock = ctypes.CDLL(None).ntp_gettime
    read_clock.argtypes = [ctypes.c_void_p]
    read_clock.restype = ctypes.c_int
    status = read_clock(ctypes.create_string_buffer(256))
    if status == 0:
        return 'kernel', 'reports-synchronized'
    if status == 5:
        return 'kernel', 'unsynchronized'
    return 'kernel', 'unknown'


def main():
    parser = SafeParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--host-clock', action='store_true')
    mode.add_argument('--validate', action='store_true')
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        if args.host_clock:
            source, state = host_check()
        else:
            host = station(load())
            if args.validate:
                print(json.dumps(dict(configuration='valid')))
                return 0
            state = station_check(host)
    except Exception:
        print(json.dumps(dict(availability='unavailable', clock='unknown')))
        return 1
    result = dict(availability='available', clock=state)
    if args.host_clock:
        result['source'] = source
    print(json.dumps(result))
    return 0 if state == 'reports-synchronized' else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
