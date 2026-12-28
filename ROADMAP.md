# Mesh-Alert roadmap

Home security is the first multi-detector use case. Qualify audible alarm patterns for private alerts and possible road collisions for optional outdoor corroboration first. Keep drone monitoring as the regression baseline. See [detectors and alert routing](docs/detectors-and-alerts.md).

Start with one microphone. If your Linux host can already read an authorized audio input, you can [run the station](docs/installation.md) with a compatible local Qwen runtime and inspect advisories in dry-run mode. No fleet account, subscription, radio or dedicated sensor is required. A camera or doorbell must expose a compatible audio path. Field accuracy and range remain unverified.

## What you can build with Mesh-Alert

| Component | What it provides | Availability and license |
|---|---|---|
| Standalone station | Local capture, classification requests, advisory logic and optional Meshtastic output | Available prototype under [MIT](LICENSE). Model weights and dependencies retain their own terms. |
| OEM audio ingest SDK | Connect an existing firmware, application or gateway audio stream to the local classifier without replacing the manufacturer's capture pipeline | Planned proprietary package, separately licensed and distributed. Local integration must work without fleet enrollment. |
| Nationwide synchronization backend | Corroborate nearby observations within regions and coordinate timing policy and coverage summaries across regions | Planned proprietary service with separate access terms. Participation is opt-in and limited to eligible metadata. |

The public interface descriptions, generated examples published here and station code remain MIT. Maintain SDK implementation and backend services in separate private repositories with independent builds, versioning and release controls. Neither may become a build or runtime dependency of the base station. The public contracts remain available for independent implementations.

## Phase 1 · Evaluate one site

## Standalone station

## Current disposition — 2026-12-27

Source baseline: [be041be](https://github.com/pskeffington/mesh_alert/commit/be041bec07fcb09f51351ca56868f8942b08ab76).

Mesh Alert is a prototype for passive, local environmental sound awareness and unconfirmed advisory messages on an operator-controlled Meshtastic channel. The committed implementation includes a Linux ALSA microphone path, an optional local audio-model path, a baseline classifier, mock-based tests, a systemd user unit and optional radio submission. **No native audio-model session, network-camera integration, second-radio delivery, persistent operation or field performance is established by this source review.** GitHub returned no exact-head push workflow runs.

### Scope and interface boundaries

- **Primary build feature: operator-supplied authorized network audio URLs.** UniFi Protect and equivalent camera/audio feeds are first-class inputs, alongside the existing local microphone. Network input is a release requirement, not an optional future extension. Do not assume every camera exposes audio; keep vendor-specific authentication outside the shared audio interface.
- Privacy: process only operator-authorized environmental audio; do not retain, transmit or publish raw audio, speech, camera URLs, credentials, private addresses or identifiable information. A feed with missing audio is unavailable rather than evidence that the environment is quiet.
- Notification: preserve dry-run default and fixed, non-actionable unconfirmed advisory messages. A station alias identifies the reporting sensor, not the location or direction of a sound source. Do not turn a detection label into identity, threat, track or targeting information. No automated response or physical intervention.
- Directional reporting is **not implemented**. A single monaural stream cannot establish bearing. Do not present a model classification, confidence, sensor name or timestamp as directional evidence. Keep bearing/location and tracking outside initial passive notification release; no live positional reporting is authorized by this roadmap.

## Primary build requirement — authorized audio URL input

The operator must be able to add, enable, disable and replace an explicitly authorized streaming audio URL without editing the classifier. Accept a configured UniFi Protect audio-capable stream or an equivalent supported feed, with a non-sensitive source alias. Preserve local microphone input through the same logical source interface. Actual supported URL protocols must be documented after compatibility testing; no arbitrary public URL discovery.

Acceptance for the initial feed interface:
- An operator supplies an approved URL through local protected configuration; the address and authentication details remain out of Git, logs and radio messages.
- A benign authorized test stream delivers decodable audio, and a feed without audio is reported as unavailable.
- Authentication failure, disconnection and malformed input produce clear unavailable states without exposing secrets or silently switching sources.
- Local microphone input continues to work; no notification is sent merely because a source is connected or disconnected.
- Run the integration demonstration in dry-run mode and record the exact revision, source type, and observed result. Do not use real private recording contents in repository fixtures.

This is a required implementation pass; no URL input implementation or live validation is claimed by this documentation.

## Integration and acceptance sequence

| Pass | State | Exit gate |
|---|---|---|
| A0 — Source baseline | REVIEW | Record exact revision, independent offline tests, and a reproducible dependency manifest; distinguish mocks from device acceptance. |
| A1 — Authorized URL audio input (primary feature) | READY | Implement operator-configured authorized network audio source selection; verify a benign approved test feed supplies decodable audio, preserve microphone input, and verify missing audio/authentication failures are explicit. No credential exposure or access to unapproved cameras. |
| A2 — Stream lifecycle | NOT STARTED | With synthetic audio, demonstrate clear states for healthy, unavailable, silent, interrupted and recovered sources; clean shutdown and no stale replay. Record behavior without raw recordings. |
| A3 — Local model interface | PENDING | Verify the selected server actually accepts audio (a text-only endpoint is not acceptance); reject malformed or absent responses, and retain an honest unavailable state. |
| A4 — Advisory transport | PENDING | Use synthetic, non-sensitive advisory events to verify dry-run behavior, correct operator-approved channel, delivery observation on a second device and clean failure. An SDK submission is not confirmed receipt. |
| A5 — Operational readiness | PENDING | Document bounded resources, service restart and recovery; verify absence of raw audio/credentials in logs and radio messages, and independent review. No live deployment on the basis of mock tests. |

One active integration pass at a time. Begin with A0/A1; preserve the existing microphone path. Make each pass a focused reviewed PR. Record source revision, fixture provenance, actual output, failed gates and limitations. Do not treat related acoustic research or a working camera elsewhere as evidence for this product.

## Original prototype milestone ledger

The following is the original development ledger retained for provenance. No milestone is promoted by the documentation review.

| Stage | Status | Exit criteria |
|---|---|---|
| M0 Audio pipeline | Implemented | FFmpeg mono 16 kHz PCM, verified byte-preserving WAV request and explicit label parsing |
| M1 Local AI | Providers tested offline | Run Qwen2-Audio on target GPU, log model revision, GPU memory, p50 and p95 latency. Require p95 under three seconds and no dropped clips in a one-hour run |
| M2 Persistence | [Hosted recovery passed](docs/evidence/recovery.md) | Verify boot, logout, microphone reconnect and AI outage recovery. Verify watchdog and persistent cooldown on host. Complete 24-hour soak |
| M3 Radio | Hardware pending | Confirm exactly one advisory for sustained input on paired nodes, validate rearm and unplug recovery |
| M4 Validation | Harness tested | Compare Qwen and baseline on held-out sessions with known flights, wind, fans, vehicles, aircraft and speech. Publish event recall, false alerts per hour, time to first alert and missing coverage |
| M5 Release | Isolated core install tested | Pin validated server and client environments, automate Linux tests and document rollback |

Do not infer accuracy from synthetic tests. Keep recordings and local configuration outside Git. Evaluate model changes against the same held-out sessions.

**M5 independence check.** The station maintainer must install from a clean checkout with no proprietary packages, service credentials or public network access after dependency setup. Replay generated clips against a local test provider. Verify expected advisories, zero fleet connections and successful rollback. Record the steps and results separately from live model tests.

## Unified mesh network

### Phase 2 · Connect existing devices and evaluate nearby observations

All stages from M6 onward are planned. Preserve standalone monitoring and the MIT base. Follow the [network protocol](docs/unified-mesh.md) and [SDK contract](docs/architecture.md#oem-audio-ingest-sdk). M6 and SDK work can begin from M0 in parallel with M1–M5. After M6 run M7 and M6c in parallel. M8 requires M7 and M6d. M9 requires M4, M6b, M6e, M6f, M8 and approval for field work. Local detector evaluation can proceed without a backend.

| Stage | Owner | Exit criteria |
|---|---|---|
| M6 Station events | Capture maintainer | Version class, detector and policy fields. Give simultaneous classes distinct event identities. Test restart identity, dropped clips, clock steps and missing timing data. Verify export contains no audio. |
| M6a SDK reference | SDK maintainer | From M0, publish a versioned interface, adapter example and generated vectors. Require exact PCM parity for native input, declared tolerances for conversion, and all lifecycle, gap and overload cases passing. |
| M6b Device timing | OEM integration lead | After M6 and M6a, qualify five physical device families against a common reference. Publish model, firmware, capture path, resource use and timing bounds. Exclude unqualified paths. |
| M6c Detector registry | Station lead | After M6 and M6a reference, replay alarm cadence and impact fixtures through one capture stream. Require exact expected per-class decisions across overlaps, gaps, unknown input and detector timeouts. Preserve drone-only output and enforce frozen resource limits. |
| M6d Notification policy | Privacy reviewer | After M6c, exercise every scope and priority against the [routing matrix](docs/detectors-and-alerts.md). Require exact recipient sets and delivery counts, zero private exports, no unauthorized interruption and no scope increase on retry, outage or acknowledgment. |
| M6e Detector qualification | Independent evaluator | After M6d, pass the [replay and outage protocol](docs/detectors-and-alerts.md#qualification-protocol) per class and device profile. Block unmeasured combinations. |
| M6f Homeowner verification | Client lead and independent privacy reviewer | After M6d, run the [resident acceptance cases](#homeowner-acceptance). Use generated notices and a fake dialer. Require exact local state and zero external contacts. Can run alongside M6e. |
| M7 Collection | Backend maintainer | Authenticate stations. Reject spoofed identities and invalid records. Deduplicate retries across collector restarts. Bound the offline queue and count losses. |
| M8 Correlation | Verification lead | Pass all synthetic cases including cross-class isolation, replay and rate limits. Show that backend failure leaves local decisions unchanged. |
| M9 Field evaluation | Site operators | Apply all M9 prerequisites above. Run a consented, non-dispatch shadow evaluation. Measure timing error and compare local and network results on the same held-out sessions. Publish sanitized results and limitations before requesting deployment approval. |

**M6a packaging check.** Publish the interface and generated conformance vectors here. The SDK maintainer must build the separately versioned package outside the public tree. Verify the public checkout contains no private binaries, build references or credentials. Test the same vectors against both the reference adapter and the packaged SDK.

### Homeowner acceptance

These gates cover [voluntary homeowner reporting](docs/detectors-and-alerts.md#homeowner-verification-and-reporting). Keep evidence separate from detector accuracy. No test may place a real emergency call.

| Gate | Required evidence |
|---|---|
| M6f · Consent | Replay disabled, enrolled, out-of-area, withdrawn, expired and restarted clients. Require exactly the authorized recipients, no stale prompts and no retained assessments after deletion. Verify receipt without microphone enrollment. |
| M6f · Decision | Exercise each action, no response, repeated taps, conflicting residents, quiet hours and simultaneous incidents. Verify readable text without sound, recipient-only acknowledgment and no changed sensor votes or automatic escalation. |
| M6f · Call boundary | With a fake dialer test an explicit request before any assessment, cancellation, unavailable dialer and offline operation. Require one mock handoff per deliberate request, none on other actions, no transmitted incident data and zero claims of completed calls or dispatch. |
| M8 · Isolation | Replay the [response boundary](docs/unified-mesh.md#resident-response-boundary) cases. Require zero accepted resident fields, extra votes or suppressed notices to others. |
| M9 · Human review | Use informed volunteers, labeled exercises and simulated calls only. Freeze sample sizes, comprehension and response-time targets before enrollment. Measure delivery, time to assessment, nonresponse, disagreement and mistaken belief that help was sent. Report denominators, misses and uncertainty. Stop and revise if anyone mistakes a simulated action for dispatch. |
| M13–M14 · Integration and pilot | Recheck opt-in, withdrawal, accessible notices and simulated handoff on each supported client. Require independent sign-off and rollback rehearsal. Keep agency routing disabled. Report homeowner results separately from any future agency trial. |

## Fleet acceptance

### Phase 3 · Verify regional and nationwide capacity

M10–M12 use generated traffic only. At each scale mix simultaneous classes with prohibited household submissions. Require zero unauthorized deliveries and no household events in summaries. The counts are proposed concurrent simulated sources. They establish no installed base, field accuracy or national coverage.

| Gate | Entry | Accountable role | Required evidence |
|---|---|---|---|
| M10 Collector | M8 | Backend lead | 100 sources. Reconcile every event under retries, restart and overflow. Zero duplicate votes or changed local decisions. |
| M11 Regional | M10 | Reliability lead | 10,000 sources across at least two regions and two tenants. Pass partition, recovery, withdrawal and isolation tests. |
| M12 National | M11 | Platform lead | 1,000,000 sources. Pass the load protocol including regional failover, policy rollback and aggregate reconciliation. Publish resource and cost measurements. |

### Phase 4 · Integrate and pilot on participating devices

M13 can proceed alongside capacity testing. M14 brings the two tracks together.

| Gate | Entry | Accountable role | Required evidence |
|---|---|---|---|
| M13 OEM integration | M6b, M6e, M6f, M8 | Independent integrator | Build a clean host application from the SDK package and guide without editing SDK internals. Pass conformance, upgrade and rollback on target hardware. Record integration time and dependencies. |
| M14 Fleet pilot | M5, M9, M12, M13 | Pilot lead | Obtain human approval before rollout. Run a limited opt-in multi-region pilot. Meet frozen field and reliability targets, demonstrate withdrawal and rollback, and obtain independent review before requesting expansion. |

**M13 integration check.** An independent device team must complete setup from the versioned package, compatibility matrix and guide. Record time to first valid advisory against a budget agreed before testing. Confirm local operation with no service credentials, reject unsupported firmware profiles and reproduce rollback without changing the host capture API.

**M14 participation check.** Exercise enrollment, regional outage, recovery and withdrawal in each pilot region. Verify zero exports before consent or after withdrawal, discard pending exports on withdrawal and confirm deletion against the declared retention policy. Compare local decisions with export disabled using identical replay inputs. Publish a sanitized report of supported profiles, monitored hours, observed gaps and regional results.

M3 remains required for radio-enabled releases. No simulation authorizes deployment. Evaluate actual geographic coverage separately by participating region, eligible source-hours and outages. Mark unobserved areas unknown.

## Privacy-first production gates

The [Privacy-first production engineering decision](docs/privacy-first.md) defines PRV-01 through PRV-05 as mandatory, separately reviewed consent, data lifecycle, security and jurisdiction gates. Freeze the consent/data contract before implementation. M13 and M14 cannot close without applicable privacy gates and independent evidence. No unapproved geographic expansion or deployment.

## Evidence and decisions

Follow the [Codex implementation gates](docs/codex-m6-m6a.md) for the M6 event schema and M6a fixture suite. Review the same gap, restart and clock-step vectors against both interfaces before connecting a collector.

For each gate, record the source SHA, responsible engineer, independent reviewer, environment, commands, fixture versions, thresholds, observed results, skipped checks and pass, fail or blocked decision in a sanitized summary under `docs/evidence/`. Separate simulations, hardware and field results. Missing required evidence blocks closure. Keep private identifiers and recordings outside Git. Human approval is required for deployment and release.
