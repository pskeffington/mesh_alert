# Execution roadmap

| Stage | Status | Exit criteria |
|---|---|---|
| M0 Audio pipeline | Implemented | FFmpeg mono 16 kHz PCM, verified byte-preserving WAV request and explicit label parsing |
| M1 Local AI | Providers tested offline | Run Qwen2-Audio on target GPU, log model revision, GPU memory, p50 and p95 latency. Require p95 under three seconds and no dropped clips in a one-hour run |
| M2 Persistence | [Hosted recovery passed](docs/evidence/recovery.md) | Verify boot, logout, microphone reconnect and AI outage recovery. Verify watchdog and persistent cooldown on host. Complete 24-hour soak |
| M3 Radio | Hardware pending | Confirm exactly one advisory for sustained input on paired nodes, validate rearm and unplug recovery |
| M4 Validation | Harness tested | Compare Qwen and baseline on held-out sessions with known flights, wind, fans, vehicles, aircraft and speech. Publish event recall, false alerts per hour, time to first alert and missing coverage |
| M5 Release | Isolated core install tested | Pin validated server and client environments, automate Linux tests and document rollback |

Do not infer accuracy from synthetic tests. Keep recordings and local configuration outside Git. Evaluate model changes against the same held-out sessions.

## M3-A — Local observation contract (proposed)

See [classifier, advisory and direction contract](docs/classification-alert-contract.md) and [typed local observation schema](contracts/observation.v1.schema.json). Exit: adapter contract regression review; unchanged existing radio text and gate; invalid input fails closed; unattended mono direction remains unknown. Optional qualitative human notes are local only. Field direction measurement, quantitative bearing, deployment and radio changes remain outside this pass.
