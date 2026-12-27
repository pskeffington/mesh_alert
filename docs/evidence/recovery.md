# Linux recovery and rollback checks

Owner Codex. Baseline 91bfb1f634b0ad2dea00c1ddeac1b3bf64dde203. Independent review covered restart assertions and interpreter selection. Scope includes the workflow, synthetic recovery test, WAV probe, monitor transport and operator guidance.

## Hosted service test

[Ubuntu 24.04 job](https://github.com/pskeffington/mesh_alert/actions/runs/52178194124/job/161349145026) on 83504bbd3da7c9c2bdcd7ab55680bdb7d00829ad passed. Both `systemd-analyze --user verify deploy/systemd/mesh-alert.service` and `python tests/service_recovery.py` exited 0. See [test isolation](../testing.md). No device or model access.

| Observation | Measured result |
|---|---|
| First two clips | One dry-run advisory, radio disabled |
| Loopback outage | Clip 3 unavailable, health degraded |
| HTTP fixture restored | Fresh decision after 3.0 s, no capture restart |
| FFmpeg terminated | Second clip after 10.8 s, one automatic restart |
| Unit processes stopped | Watchdog result observed, second clip 10.6 s after observing watchdog, two cumulative restarts |
| Persistent suppression | State unchanged, no second advisory |

Timings are polling observations. The watchdog interval precedes the reported 10.6 s. These results cover synthetic faults on a disposable runner. Boot, logout, real driver behavior, AI latency and 24-hour endurance remain untested.

## Local install sequence

Temporary HOME, offline pip, Python 3.14, fresh venv at each step and a logging systemctl stub. Used `git archive` in order 91bfb1f, a670a852f0b680207c3c3dd8b3b118bcbbc14793, 91bfb1f. Each archive was unpacked into the temporary ~/mesh_alert, then moved aside after removal. All four commands exited 0 on each revision.

```bash
bash scripts/install.sh
.venv/bin/python scripts/audit.py
.venv/bin/python monitor.py --check-config
bash scripts/remove.sh
```

Each removal requested disable and daemon-reload. This verifies reinstalling the earlier core revision. Production state migration, optional wheels and server rollback remain open. The local test suite at the probe candidate ran 32 tests, with 30 passed and two unavailable locally (loopback, optional serial library). No audio model was qualified.

[Probe CI](https://github.com/pskeffington/mesh_alert/actions/runs/52178361889) exposed a separate fractional timestamp issue in the health boundary test. A synthetic completion time of 2.001 seconds reproduced the failure. Comparing against the absolute deadline fixed it. Local rerun passed 31 tests with two environmental skips.
