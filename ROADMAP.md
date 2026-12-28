# Execution roadmap

## Standalone station

| Stage | Status | Exit criteria |
|---|---|---|
| M0 Audio pipeline | Implemented | FFmpeg mono 16 kHz PCM, verified byte-preserving WAV request and explicit label parsing |
| M1 Local AI | Providers tested offline | Run Qwen2-Audio on target GPU, log model revision, GPU memory, p50 and p95 latency. Require p95 under three seconds and no dropped clips in a one-hour run |
| M2 Persistence | [Hosted recovery passed](docs/evidence/recovery.md) | Verify boot, logout, microphone reconnect and AI outage recovery. Verify watchdog and persistent cooldown on host. Complete 24-hour soak |
| M3 Radio | Hardware pending | Confirm exactly one advisory for sustained input on paired nodes, validate rearm and unplug recovery |
| M4 Validation | Harness tested | Compare Qwen and baseline on held-out sessions with known flights, wind, fans, vehicles, aircraft and speech. Publish event recall, false alerts per hour, time to first alert and missing coverage |
| M5 Release | Isolated core install tested | Pin validated server and client environments, automate Linux tests and document rollback |

Do not infer accuracy from synthetic tests. Keep recordings and local configuration outside Git. Evaluate model changes against the same held-out sessions.

## Unified mesh network

All network stages are planned. The [design and test protocol](docs/unified-mesh.md) covers the optional backend. Standalone monitoring remains usable throughout.

| Stage | Owner | Exit criteria |
|---|---|---|
| M6 Station events | Capture maintainer | Version event records. Test restart identity, dropped clips, clock steps and missing timing data. Verify export contains no audio. |
| M7 Collection | Backend maintainer | Authenticate stations. Reject spoofed identities and invalid records. Deduplicate retries across collector restarts. Bound the offline queue and count losses. |
| M8 Correlation | Verification lead | Pass all synthetic cases in the protocol. Show that backend failure leaves local decisions unchanged. |
| M9 Field evaluation | Site operators | Complete M4 and M8. Measure timing error and compare local and network results on the same held-out sessions. Publish sanitized results and limitations before requesting deployment approval. |
