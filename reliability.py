"""Systemd watchdog, last-clip health and durable advisory suppression."""
import json
import math
import os
from pathlib import Path
import socket
import tempfile
import time


def _write(path, data, *, durable=False):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as out:
        try:
            json.dump(data, out, allow_nan=False)
            out.flush()
            if durable:
                os.fsync(out.fileno())
            os.replace(out.name, path)
        finally:
            Path(out.name).unlink(missing_ok=True)
    if durable:
        fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def _notify(status):
    address = os.getenv('NOTIFY_SOCKET')
    if address:
        if address.startswith('@'):
            address = '\0' + address[1:]
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as sock:
            sock.settimeout(1)
            sock.sendto(f'WATCHDOG=1\nSTATUS={status}'.encode(), address)


class Reliability:
    def __init__(self, station, gate, live=False):
        self.gate = gate
        self.path = None
        directory = os.getenv('STATE_DIRECTORY')
        if directory:
            mode = 'live' if live else 'dry'
            self.path = Path(directory) / f'{station}.{mode}.json'
            try:
                saved = json.loads(self.path.read_text())
            except FileNotFoundError:
                return
            active, deadline = saved['active'], saved['until']
            if (type(active) is not bool or type(deadline) not in (int, float)
                    or not math.isfinite(deadline) or deadline < 0):
                raise ValueError('invalid suppression state')
            gate.active = active
            gate.next_alert = time.monotonic() + max(0, deadline - time.time())

    def update(self, seq, label, now):
        active = self.gate.active
        alert = self.gate.update(seq, label, now)
        # Reserve before attempting transmission. A crash can lose an advisory,
        # but cannot cause replay. Never carry partial confirmation across boots.
        if self.path and active != self.gate.active:
            until = time.time() + max(0, self.gate.next_alert - now)
            _write(self.path, dict(active=self.gate.active, until=until), durable=True)
        return alert

    def record(self, row):
        degraded = (row['label'] in ('unavailable', 'stale')
                    or row.get('radio') == 'disconnected'
                    or row['skipped'] or row.get('status') == 'failed')
        state = 'degraded' if degraded else 'ok'
        runtime = os.getenv('RUNTIME_DIRECTORY')
        if runtime:
            summary = {k: row[k] for k in ('station', 'clip', 'utc', 'label',
                                            'skipped', 'age_ms', 'radio', 'status') if k in row}
            summary.update(state=state, completed=time.monotonic())
            _write(Path(runtime) / 'health.json', summary)
        _notify(f"{state} clip={row['clip']} label={row['label']}")


def check(path):
    try:
        report = json.loads(path.read_text())
        completed = report.pop('completed')
        if not completed <= time.monotonic() < completed + 30:
            report['state'] = 'stalled'
        if report['state'] in ('ok', 'degraded', 'stalled'):
            return report
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        pass
    return {'state': 'unavailable'}


if __name__ == '__main__':
    runtime = os.getenv('XDG_RUNTIME_DIR', f'/run/user/{os.getuid()}')
    result = check(Path(runtime) / 'mesh-alert/health.json')
    print(json.dumps(result))
    raise SystemExit(0 if result['state'] == 'ok' else 1)
