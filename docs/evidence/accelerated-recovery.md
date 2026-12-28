# M2 accelerated recovery and M3 offline checks

Codex ran the following on a Git archive of main `6b6eea3c091cf87347d7dca895ad3d5c16866a77` with Linux x86_64 and CPython 3.14.10. This follow-up adds only this receipt. Exit 0. No model, microphone, system service or radio was activated.

## Local results

The first request succeeded. Stopping the loopback HTTP fixture produced an unavailable classification and degraded health. After restoration the next two requests succeeded, with one dry-run advisory on the second. A fresh monitor process reloaded the durable state. Two initial windows and the entire measured run preserved its contents without another advisory. Each iteration checked sequence, label, skip count, radio status, health and a watchdog datagram. The watchdog receiver was a test double.

| Measured quantity | Result |
|---|---|
| Sequential generated windows | 28,800 in 135.912 seconds |
| Maximum reported age after read | 38 ms |
| Skips, stale, unavailable and unknown during measured loop | 0 each |
| Monitor samples, one per 100 windows | 288 |
| Resident memory first / maximum / last | 23,976 / 24,152 / 24,152 KiB |
| Maximum observed resident high-water mark | 24,364 KiB |
| Maximum sampled threads / open descriptors | 2 / 3 |

RSS rose by 176 KiB from the first to the last sample. The 7,200-window sample was 24,108 KiB. This short run cannot establish a long-term memory bound. The 512 MiB limit below applies to each process's virtual address space. It does not exercise the service cgroup. Requests were serialized with no real-time pacing. The elapsed time covers the measured loop only. This is **not a 24-hour soak**. Boot, logout, physical reconnection, real inference, journal retention and the target-host soak remain open.

## Hosted checks on the same source

[Run 52375663368](https://github.com/pskeffington/mesh_alert/actions/runs/52375663368) passed. Job 162002874054 on Python 3.14 ran 42 tests in 5.318 seconds and reported successful provider recovery, capture restart, watchdog restart and persisted suppression. Job 162002874425 on Python 3.11 ran 42 tests in 4.552 seconds. Both reported zero skips and failures and no known vulnerabilities in their audit.

Both job logs explicitly passed test_official_tcp_signature, test_api_without_connecting and test_official_client_encoded_advisory. These checks cover the pinned client interface and in-memory packet encoding. They establish no physical radio connection, delivery or recovery. Paired testing remains deferred.

## Reproduce locally

Run from a disposable checkout with the source commit available and unprivileged user and network namespaces enabled. The temporary directory holds an archive and synthetic state. The harness uses only loopback and generated constant samples. It keeps no recordings.

```bash
env -i PATH=/usr/bin:/bin timeout 450 unshare -Urn bash <<'SHELL'
set -eu
ip link set lo up
test "$(ip -o link show | awk -F': ' '{print $2}')" = lo
HOME=$(mktemp -d)
export HOME STATE_DIRECTORY="$HOME/state" RUNTIME_DIRECTORY="$HOME/runtime"
mkdir "$STATE_DIRECTORY" "$RUNTIME_DIRECTORY"
git archive 6b6eea3c091cf87347d7dca895ad3d5c16866a77 | tar -x -C "$HOME"
cd "$HOME"
ulimit -c 0
ulimit -v 524288
python3 -B - <<'PY'
import json, os, sys, time, threading, subprocess, socket
from pathlib import Path
from tests.service_recovery import LocalFixture, HTTPServer
from reliability import check
runtime=Path(os.environ['RUNTIME_DIRECTORY'])
health=runtime/'health.json'
saved=Path(os.environ['STATE_DIRECTORY'])/'LAB.dry.json'
notify=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM)
notify.bind(str(runtime/'watchdog'))
notify.settimeout(3)
os.environ['NOTIFY_SOCKET']=str(runtime/'watchdog')
def serve(port):
    server=HTTPServer(('localhost',port),LocalFixture)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server
server=serve(0)
port=server.server_port
def launch():
    return subprocess.Popen([sys.executable,'-B','monitor.py','--station','LAB',
        '--ai-port',str(port)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def finish():
    p.stdin.close()
    assert p.wait(timeout=5)==0
def feed(seq,expected='drone',alert=False):
    p.stdin.write(bytes([1,0])*48000)
    p.stdin.flush()
    msg=notify.recv(256)
    assert b'WATCHDOG=1' in msg
    row=json.loads(p.stdout.readline())
    assert row['clip']==seq and row['skipped']==0 and row['label']==expected
    assert row['radio']=='disabled' and ('alert' in row)==alert
    assert row.get('status')==('dry-run' if alert else None)
    current=check(health)
    assert current['clip']==seq and current['state']==('ok' if expected=='drone' else 'degraded')
    return row['age_ms']
p=launch()
feed(1)
server.shutdown()
server.server_close()
feed(2,'unavailable')
server=serve(port)
feed(3)
feed(4,alert=True)
before=saved.read_bytes()
finish()
p=launch()
feed(1)
feed(2)
assert saved.read_bytes()==before
print('outage, recovery and restart suppression PASS',flush=True)
start=time.monotonic()
samples=[]
worst=0
for i in range(1,28801):
    worst=max(worst,feed(i+2))
    if i%100==0:
        proc=Path('/proc')/str(p.pid)
        info=dict(line.split(':',1) for line in (proc/'status').read_text().splitlines())
        samples.append([int(info[key].split()[0]) for key in ('VmRSS','VmHWM','Threads')]+[len(list((proc/'fd').iterdir()))])
    if i%7200==0:
        print(i,round(time.monotonic()-start,3),samples[-1],flush=True)
assert saved.read_bytes()==before
finish()
server.shutdown()
server.server_close()
print('max age ms',worst,'samples',len(samples),'first',samples[0],'max',list(map(max,zip(*samples))),'last',samples[-1])
PY
SHELL
```
