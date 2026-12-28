# M5 isolated installation and rollback

Codex tested main `6b6eea3c091cf87347d7dca895ad3d5c16866a77` and earlier revision `bfc11c757f8e3bb29624a8c515e09e49612f1252` in clean local Git checkouts. This review adds only this receipt. The earlier revision exercises a code downgrade across the LAN changes. Neither selection implies release approval.

**PASS for the isolated replay.** The command below exited 0 on Linux x86_64 with /usr/bin/python3 3.14.10, FFmpeg and a new virtual environment per revision. The disposable network namespace had only loopback. The empty initial environment and temporary home provided no service credentials. Only the local fixture was listening in the test. No fleet connection was possible through an external interface. Attempted connections were not separately traced.

| Revision | Generated windows | Skipped | Dry-run advisory clips | Radio | Suppression |
|---|---:|---:|---|---|---|
| 6b6eea3 | 3 | 0 | 2 only, fixed text verified | disabled | Active state reserved |
| bfc11c7 | 3 | 0 | none | disabled | Previous state restored byte for byte |

The real installation and removal scripts ran with a stub service manager. The test checked unit removal. It did not start a service. The local HTTP double checks the WAV structure and returns a fixed positive response. No microphone, model, private package, radio, or other hardware was involved. This leaves service activation, real inference, long-duration reliability, signed release artifacts and independent release approval open.

## Reproduction

Run in a disposable Linux workspace containing both Git revisions, with user and network namespaces enabled. The command leaves temporary checkouts and virtual environments in the disposable workspace. The first environment check used sysfs, which listed host devices despite network isolation. The corrected check queries the namespace directly through iproute2.

```bash
env -i PATH=/usr/bin:/bin timeout 70 unshare -Urn bash <<'SHELL'
set -eu
ip link set lo up
test "$(ip -o link show | awk -F': ' '{print $2}')" = lo
HOME=$(mktemp -d)
export HOME PIP_NO_INDEX=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$HOME/bin" "$HOME/state"
export PATH="$HOME/bin:/usr/bin:/bin" STATE_DIRECTORY="$HOME/state"
printf '#!/bin/sh\nexit 0\n' > "$HOME/bin/systemctl"
chmod +x "$HOME/bin/systemctl"
test "$(command -v systemctl)" = "$HOME/bin/systemctl"
git clone -qn --no-hardlinks . "$HOME/mesh_alert"
cd "$HOME/mesh_alert"
for sha in 6b6eea3c091cf87347d7dca895ad3d5c16866a77 bfc11c757f8e3bb29624a8c515e09e49612f1252; do
 git switch -q --detach "$sha"
 test -z "$(git status --porcelain)"
 test ! -e .venv
 bash scripts/install.sh >/dev/null
 .venv/bin/python -B - "$sha" <<'PY'
from tests.service_recovery import LocalFixture, HTTPServer
import threading, json, subprocess, os, sys

from pathlib import Path
state=Path(os.environ['STATE_DIRECTORY'])/'DEMO.dry.json'
old=state.read_bytes() if state.exists() else None
with HTTPServer(('localhost',0),LocalFixture) as server:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 with subprocess.Popen([sys.executable,'-B','monitor.py','--station','DEMO','--ai-port',str(server.server_port)],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
  rows=[]
  for i in range(3):
   p.stdin.write(bytes([1,0])*48000)
   p.stdin.flush()
   rows.append(json.loads(p.stdout.readline()))
  p.stdin.close()
  assert p.wait(timeout=4)==0
 server.shutdown()
assert all(r['radio']=='disabled' and r['label']=='drone' and r['skipped']==0 for r in rows)
advisories=[r['clip'] for r in rows if r.get('status')=='dry-run']
for r in rows:
 if r.get('status')=='dry-run':
  assert r['alert']==f"DEMO POSSIBLE DRONE audio {r['utc']} VERIFY"
assert advisories==([] if old else [2])
assert json.loads(state.read_text())['active']
if old: assert old==state.read_bytes()
print(sys.argv[1],len(rows),advisories, 'state restored' if old else 'state reserved')
PY
 bash scripts/remove.sh >/dev/null
 test ! -e "$HOME/.config/systemd/user/mesh-alert.service"
 mv .venv "$HOME/venv-$sha"
done
SHELL
```
