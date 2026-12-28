# Execution roadmap

The product goal is one manufacturer integration that can serve an opt-in fleet across regions. The Linux station supplies a reference for audio, timing and local behavior. The national service coordinates policy and coverage. Only nearby independent sources can corroborate an advisory.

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

All stages from M6 onward are planned. Preserve standalone monitoring and the MIT base. Follow the [network protocol](docs/unified-mesh.md) and [SDK contract](docs/architecture.md#oem-audio-ingest-sdk). M6 and SDK work can begin from M0 in parallel with M1–M5. Run M6 → M7 → M8 in order. M9 also requires M4, M6b and approval for field work.

| Stage | Owner | Exit criteria |
|---|---|---|
| M6 Station events | Capture maintainer | Version event records. Test restart identity, dropped clips, clock steps and missing timing data. Verify export contains no audio. |
| M6a SDK reference | SDK maintainer | From M0, publish a versioned interface, adapter example and generated vectors. Require exact PCM parity for native input, declared tolerances for conversion, and all lifecycle, gap and overload cases passing. |
| M6b Device timing | OEM integration lead | After M6 and M6a, qualify five physical device families against a common reference. Publish model, firmware, capture path, resource use and timing bounds. Exclude unqualified paths. |
| M7 Collection | Backend maintainer | Authenticate stations. Reject spoofed identities and invalid records. Deduplicate retries across collector restarts. Bound the offline queue and count losses. |
| M8 Correlation | Verification lead | Pass all synthetic cases in the protocol. Show that backend failure leaves local decisions unchanged. |
| M9 Field evaluation | Site operators | Complete M4 and M8. Measure timing error and compare local and network results on the same held-out sessions. Publish sanitized results and limitations before requesting deployment approval. |

## Fleet acceptance

M10–M12 use generated traffic only. The counts are proposed concurrent simulated sources. They establish no installed base, field accuracy or national coverage.

| Gate | Entry | Accountable role | Required evidence |
|---|---|---|---|
| M10 Collector | M8 | Backend lead | 100 sources. Reconcile every event under retries, restart and overflow. Zero duplicate votes or changed local decisions. |
| M11 Regional | M10 | Reliability lead | 10,000 sources across at least two regions and two tenants. Pass partition, recovery, withdrawal and isolation tests. |
| M12 National | M11 | Platform lead | 1,000,000 sources. Pass the load protocol including regional failover, policy rollback and aggregate reconciliation. Publish resource and cost measurements. |
| M13 OEM integration | M6b, M8 | Independent integrator | Build a clean host application from the SDK package and guide without editing SDK internals. Pass conformance, upgrade and rollback on target hardware. Record integration time and dependencies. |
| M14 Fleet pilot | M5, M9, M12, M13 | Pilot lead | Obtain human approval before rollout. Run a limited opt-in multi-region pilot. Meet frozen field and reliability targets, demonstrate withdrawal and rollback, and obtain independent review before requesting expansion. |

M3 remains required for radio-enabled releases. No simulation authorizes deployment. Evaluate actual geographic coverage separately by participating region, eligible source-hours and outages. Mark unobserved areas unknown.

## Evidence and decisions

Start with the M6 event schema and M6a fixture suite. Review the same gap, restart and clock-step vectors against both interfaces before connecting a collector.

For each gate, record the source SHA, responsible engineer, independent reviewer, environment, commands, fixture versions, thresholds, observed results, skipped checks and pass, fail or blocked decision under `docs/evidence/`. Separate simulations, hardware and field results. Missing required evidence blocks closure. Keep private identifiers and recordings outside Git. Human approval is required for deployment and release.
