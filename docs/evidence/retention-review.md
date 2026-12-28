# M2 retention review

Codex reviewed clean main `652ffb18a576eec853f0dde86785a7c7228ef901` on Arch Linux x86_64 with Python 3.14.10 and systemd 262.2. This receipt is the only change. No service, host policy or production configuration was changed.

## Results

**PASS for the isolated monitor process.** The loopback harness below exited 0. It serialized 1,200 generated windows as fast as the test fixture could respond. All window sequences were accounted for. The fixed positive fixture produced one dry-run advisory. A deliberately invalid response on the last request produced unavailable status and degraded health. The synthetic invalid text did not appear in summaries, stderr or the two final JSON files.

- The 1,200 stdout records totaled 251,204 bytes including line endings. Stderr was empty. This excludes journal metadata, other processes and diagnostics under different failures.
- Comparing files before and after found exactly two new regular files under the temporary home. The latest health summary was 199 bytes and the suppression state was 45 bytes. Both modes were 0600. The suppression file had only active and until fields. All original file hashes were unchanged.
- No retained recording was found in that directory. This check did not trace temporary writes, examine swap, inspect any real server or test a process crash. No microphone, real model or radio was involved.

**BLOCKED for unattended host retention.** Read-only checks found the following.

| Check | Result |
|---|---|
| `systemd-analyze --user verify deploy/systemd/mesh-alert.service` | Exit 0 with one unrelated environment variable warning. The inspected unit is byte-identical at the reviewed main revision. |
| `systemd-analyze cat-config systemd/journald.conf` | Explicit SystemMaxUse of 50M. No explicit MaxRetentionSec found. |
| `journalctl --disk-usage` | 48.8M across host journals at inspection. No per-unit retention period can be inferred. |
| Kernel core pattern | Starts with a pipe. No explicit Storage, ProcessSizeMax, ExternalSizeMax or JournalSizeMax override found in the inspected coredump configuration. |

The service requests a burst limit of 120 messages per minute. This does not define retention. Review [journal size and age controls](https://man7.org/linux/man-pages/man5/journald.conf.5.html) with the host administrator. The unit specifies LimitCORE=0. Linux [piped core handling](https://man7.org/linux/man-pages/man5/core.5.html) requires separate verification of collector policy. No actual dump was induced.

## Operator acceptance checklist

1. Keep raw inputs and request bodies out of persistent storage, including diagnostic captures, proxy buffering, provider logs and crash exports. Use non-sensitive aliases for station and model names because summaries contain both.
2. Keep one current health snapshot per runtime and one durable suppression record per station and mode. Preserve suppression across restart and upgrade. At decommission, stop the unit before retiring its state under the approved deletion policy. Removal alone preserves state.
3. Obtain an approved maximum age and size for metadata. Confirm applicable persistent and runtime journal settings, rotation, access, forwarding and backup expiry with the administrator. Validate expiry using synthetic metadata in a disposable environment. Avoid host-wide journal deletion to remove a single service's history.
4. Verify actual storage and crash handling independently on each participating host before unattended use. Record only redacted counts, effective policy and expiry results. Complete the [target soak](../testing.md) separately. No live acceptance follows from this receipt.

## Reproduction

Use a disposable checkout with the source revision available, Linux network namespaces and Python 3.14. The temporary home contains an archive and synthetic summaries. The test uses a private loopback fixture.

```bash
env -i PATH=/usr/bin:/bin timeout 90 unshare -Urn bash <<'SH'
set -eu
umask 077
ip link set lo up
HOME=$(mktemp -d)
export HOME STATE_DIRECTORY="$HOME/state" RUNTIME_DIRECTORY="$HOME/runtime" TMPDIR="$HOME/tmp"
mkdir "$STATE_DIRECTORY" "$RUNTIME_DIRECTORY" "$TMPDIR" "$HOME/src"
git archive 652ffb18a576eec853f0dde86785a7c7228ef901 | tar -x -C "$HOME/src"
cd "$HOME/src"
ulimit -c 0
python3 -B - <<'PY'
import json,os,sys,subprocess,threading,stat,hashlib
from pathlib import Path
from tests.service_recovery import HTTPServer,LocalFixture
home=Path.home()
def files():
    return {p:hashlib.sha256(p.read_bytes()).digest() for p in home.rglob('*') if p.is_file()}
before=files()
class Fixture(LocalFixture):
    def do_POST(self):
        if self.server.fail:
            self.rfile.read(int(self.headers['Content-Length']))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"choices":[{"finish_reason":"stop","message":{"content":"SYNTHETIC_INVALID"}}]}')
        else:
            super().do_POST()
with HTTPServer(('localhost',0),Fixture) as srv:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    with subprocess.Popen([sys.executable,'-B','monitor.py','--ai-port',str(srv.server_port)],
           stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
        total=0
        for i in range(1,1201):
            srv.fail=i==1200
            p.stdin.write(bytes([1,0])*48000)
            p.stdin.flush()
            line=p.stdout.readline()
            row=json.loads(line)
            total+=len(line)
            assert row['clip']==i and row['skipped']==0 and row['radio']=='disabled'
            assert row['label']==('unavailable' if srv.fail else 'drone')
            assert ('alert' in row)==(i==2)
            assert b'SYNTHETIC_INVALID' not in line and len(line)<1024
        p.stdin.close()
        assert p.wait(timeout=5)==0 and not p.stderr.read()
after=files()
assert before.items()<=after.items()
health=home/'runtime/health.json'
state=home/'state/A01.dry.json'
assert after.keys()-before.keys()=={health,state}
assert set(json.loads(state.read_text()))=={'active','until'}
assert json.loads(health.read_text())['state']=='degraded'
for f in (health,state):
    assert stat.S_IMODE(f.stat().st_mode)==0o600
    assert b'SYNTHETIC_INVALID' not in f.read_bytes()
print('summary bytes',total,'health bytes',health.stat().st_size,'state bytes',state.stat().st_size)
PY
SH
```
