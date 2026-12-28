"""Read one operator-owned inventory. Never expose configuration in diagnostics."""
import argparse
import json
import os
from pathlib import Path
import stat

from lan import private_ipv4

ALIASES = ('Driveway', 'Deck', 'Front stairs', 'Workshop door')


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, 'Invalid arguments. Use --help.\n')


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def load():
    root = Path.home() / '.config' / 'mesh-alert'
    parent = root.lstat()
    if (not stat.S_ISDIR(parent.st_mode) or parent.st_uid != os.getuid()
            or parent.st_mode & 0o077):
        raise ValueError
    with os.fdopen(os.open(root / 'private.json', os.O_RDONLY | os.O_NOFOLLOW |
                           os.O_NONBLOCK | os.O_CLOEXEC), 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or info.st_nlink != 1):
            raise ValueError
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict) or data.get('meshtastic', {}).get('enabled', False) is not False:
        raise ValueError
    return data


def registry(data):
    records = data['sources']
    if not isinstance(records, list):
        raise ValueError
    lookup = {alias.lower().replace(' ', ''): alias for alias in ALIASES}
    found = {}
    for entry in records:
        name = entry['alias'].lower().replace('_', '').replace('-', '').replace(' ', '')
        alias = lookup[name]
        if alias in found:
            raise ValueError
        found[alias] = entry.get('url')
    return found


def station(data):
    return private_ipv4(data['gnss_health']['host'])
