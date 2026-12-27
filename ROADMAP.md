# Execution roadmap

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
| M1 Local AI | Integration pending | Run Qwen2-Audio on target GPU, log model revision, GPU memory, p50 and p95 latency. Require p95 under three seconds and no dropped clips in a one-hour run |
| M2 Persistence | Unit supplied | Verify boot, logout, microphone reconnect and AI outage recovery. Add stalled-capture watchdog and persistent cooldown. Complete 24-hour soak |
| M3 Radio | Hardware pending | Confirm exactly one advisory for sustained input on paired nodes, validate rearm and unplug recovery |
| M4 Validation | Pending | Compare Qwen and baseline on held-out sessions with known flights, wind, fans, vehicles, aircraft and speech. Publish event recall, false alerts per hour, time to first alert and missing coverage |
| M5 Release | Pending | Pin validated server and client environments, automate Linux tests and document rollback |

Do not infer accuracy from synthetic tests. Keep recordings and local configuration outside Git. Evaluate model changes against the same held-out sessions.
