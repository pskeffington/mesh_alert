"""Exercise an isolated copy of the service on a disposable Linux CI runner."""
import base64
from http.server import BaseHTTPRequestHandler, HTTPServer
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import wave


class LocalFixture(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        data = body['messages'][0]['content'][0]['input_audio']['data']
        with wave.open(io.BytesIO(base64.b64decode(data, validate=True))) as audio:
            if (audio.getparams()[:4] != (1, 2, 16000, 48000)
                    or not any(audio.readframes(48000))):
                self.send_error(400)
                return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"choices":[{"finish_reason":"stop","message":{"content":"drone"}}]}')

    def log_message(self, *args):
        pass


def ctl(*args):
    return subprocess.check_output(['systemctl', '--user', *args], timeout=20, text=True).strip()


def exercise(root, runtime):
    name = 'mesh-alert-' + root.name
    unit = name + '.service'
    path = runtime / 'systemd/user' / unit
    path.parent.mkdir(parents=True, exist_ok=True)
    health = runtime / name / 'health.json'
    state = Path.home() / '.local/state' / name / 'CI.dry.json'
    # Replace the device boundary only. The real FFmpeg emits paced PCM.
    (root / 'python3').symlink_to(sys.executable)
    ffmpeg = root / 'ffmpeg'
    ffmpeg.write_text("""#!/bin/bash
set -eu
echo $$ > "$(dirname "$0")/producer"
exec /usr/bin/ffmpeg -nostdin -loglevel error -re -f lavfi \
    -i sine=frequency=440:sample_rate=16000 -ac 1 -ar 16000 -f s16le -
""")
    ffmpeg.chmod(0o700)
    server = HTTPServer(('127.0.0.1', 0), LocalFixture)
    spec = Path('deploy/systemd/mesh-alert.service').read_text()
    spec = spec.replace('%h/mesh_alert/.venv/bin', str(root))
    spec = spec.replace('%h/mesh_alert', str(Path.cwd()))
    spec = spec.replace('EnvironmentFile=-%h/.config/mesh-alert.env',
                        f'Environment="OPTIONS=--station CI --ai-port {server.server_port}"')
    spec = spec.replace('Directory=mesh-alert', 'Directory=' + name)
    if 'EnvironmentFile' in spec or '--port ' in spec or '%h' in spec:
        raise RuntimeError('unexpected service configuration')
    with path.open('x') as out:
        out.write(spec)

    def wait_for(label, minimum=1, timeout=20, status=None):
        start = time.monotonic()
        while time.monotonic() - start < timeout:
            try:
                row = json.loads(health.read_text())
            except FileNotFoundError:
                time.sleep(.2)
                continue
            if row['radio'] != 'disabled' or row.get('status') not in (None, 'dry-run'):
                raise RuntimeError('unexpected radio state')
            if row['completed'] >= start and row.get('status') and status is None:
                raise RuntimeError('duplicate advisory')
            if (row['label'] == label and row['clip'] >= minimum
                    and row['completed'] >= start and row.get('status') == status):
                print(f'{label} after {time.monotonic()-start:.1f}s', row, flush=True)
                return row
            time.sleep(.2)
        raise TimeoutError(label)

    def restarts():
        return int(ctl('show', unit, '-p', 'NRestarts', '--value'))

    def require(condition, reason):
        if not condition:
            raise RuntimeError(reason)

    try:
        ctl('daemon-reload')
        ctl('start', unit)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        first = wait_for('drone', 2, status='dry-run')
        require(first['clip'] == 2 and restarts() == 0, 'unexpected startup')
        saved = state.read_bytes()
        server.shutdown()
        server.server_close()
        failed = wait_for('unavailable')
        require(failed['state'] == 'degraded', 'missed server outage')
        server = HTTPServer(server.server_address, LocalFixture)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        wait_for('drone', failed['clip'] + 1)
        require(restarts() == 0, 'inference outage restarted capture')
        producer = int((root / 'producer').read_text())
        handle = os.pidfd_open(producer)
        try:
            group = ctl('show', unit, '-p', 'ControlGroup', '--value')
            require(group and f'0::{group}' in Path(f'/proc/{producer}/cgroup').read_text().splitlines(),
                    'producer outside test unit')
            require(Path(f'/proc/{producer}/exe').resolve() == Path('/usr/bin/ffmpeg').resolve(),
                    'unexpected producer')
            signal.pidfd_send_signal(handle, signal.SIGTERM)
        finally:
            os.close(handle)
        require(wait_for('drone', 2, timeout=25)['clip'] == 2, 'missed capture recovery')
        require(restarts() == 1, 'capture did not restart exactly once')
        require('clip=' in ctl('show', unit, '-p', 'StatusText', '--value'),
                'missing watchdog notification')
        ctl('kill', '--kill-whom=all', '--signal=STOP', unit)
        deadline = time.monotonic() + 40
        while ctl('show', unit, '-p', 'Result', '--value') != 'watchdog':
            if time.monotonic() > deadline:
                raise TimeoutError('no watchdog result')
            time.sleep(.5)
        require(wait_for('drone', 2, timeout=25)['clip'] == 2, 'missed watchdog recovery')
        require(restarts() == 2, 'watchdog did not restart exactly once')
        require(saved == state.read_bytes(), 'suppression state changed')
        print('PASS server recovery, capture restart, watchdog restart, persisted suppression')
    finally:
        server.server_close()
        ctl('stop', unit)
        path.unlink()
        ctl('daemon-reload')


if __name__ == '__main__':
    if os.getenv('RUNNER_ENVIRONMENT') != 'github-hosted' or not os.getuid():
        raise SystemExit('disposable hosted runner required')
    with tempfile.TemporaryDirectory() as directory:
        exercise(Path(directory), Path(os.environ['XDG_RUNTIME_DIR']))
