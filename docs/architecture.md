# Runtime and recovery

`watch.sh` feeds mono, signed 16-bit little-endian PCM at 16 kHz from
FFmpeg to the Python monitor. The default is ALSA. For PipeWire's PulseAudio
compatibility server choose `CAPTURE_BACKEND=pulse` and set `MIC` to a
source name from `pactl list short sources`. Verify the input is the
authorized microphone. Avoid monitor sources that capture system playback.

The capture host owns FFmpeg, the monitor user service, the advisory gate,
local state and the radio client. It initiates all inference and radio
connections. The monitor exposes no listening socket. Use SSH for administration.

* The default audio request goes to loopback over HTTP. For [LAN inference](installation.md#private-lan-inference)
  the capture host posts an inline WAV over verified HTTPS to a private
  IPv4 endpoint. The inference host terminates TLS and runs the model locally.
  A failed request never falls back to another host.
* An optional Meshtastic station accepts fixed advisories over USB or TCP
  4403. Keep the plaintext TCP path isolated. Only the capture host needs
  access to the station. Neither audio nor generated prose goes to it.

Each complete three-second window is 96,000 bytes. One pending window can
wait behind the in-flight request. Newer clips replace older pending ones,
and a sequence gap breaks confirmation. A failed inference is retried using
fresh input on the next iteration. Both invalid and stale decisions suppress
advisories. The local inference server runs separately, with separate memory,
logging and network controls.

The user unit restarts the entire pipeline five seconds after exit, including
capture EOF or device-open failure. The Python child sends systemd a watchdog
datagram only after processing a window. A 30-second startup or processing
stall kills the group and triggers restart. A responsive error path continues
to signal progress with degraded status. Drivers that emit silence after
disconnect may require independent device checks. Manual shell runs have
no systemd supervision by default.

The service limits its cgroup to 512 MiB and 64 tasks where delegated by
the host. FFmpeg uses one filter thread and BLAS defaults to one worker.
Check effective limits on the target. No raw audio is written by the monitor.
Only the last health summary lives in `$XDG_RUNTIME_DIR/mesh-alert`. Run
`python3 reliability.py` as the service user. Exit zero indicates a recent
healthy clip. Degraded means dropped input, stale or failed inference, or
a radio problem. Stalled means the summary is at least 30 seconds old.
Unavailable includes startup and stopped services. Unknown labels alone
are valid decisions. Health does not establish accuracy or radio receipt.

The active latch and cooldown deadline persist per station and mode in
`${XDG_STATE_HOME:-$HOME/.local/state}/mesh-alert/<station>.<dry|live>.json`.
Systemd supplies the private state directory. Run only one instance for
each state file. State is atomically replaced and synced before submission.
A crash or failed submission can lose an alert. No advisory is replayed.
Partial evidence never survives restart. A synchronized wall clock is
needed across restarts to recover the remaining monotonic cooldown.
Malformed state prevents startup. Stop the unit and restore a known good
copy before restarting. Replacing or losing state can permit duplicates.

The journal receives one JSON summary per completed window plus diagnostics.
The unit requests a 120-message burst per minute. Journal size and age
retention follow host policy. Review `journalctl --disk-usage` and effective
journald settings before unattended operation. Set an approved retention
window and size cap with the host administrator. Avoid retaining inference
request bodies, FFmpeg traces, core dumps or speech. Check the host's core
collector independently, as piped collectors can bypass resource limits.

## Network boundary

The inference host classifies audio. The Meshtastic station relays text.
Neither combines independent detections. The proposed [unified mesh backend](unified-mesh.md)
would receive event metadata through a separate optional exporter. Local
capture, decisions and radio operation must continue when it is unavailable.

## OEM audio ingest SDK

Proposed boundary for doorbell firmware, a camera application or an authorized local gateway. The manufacturer supplies decoded frames through its existing media API and owns capture permissions. A gateway serving many microphones must preserve each physical source separately. The SDK needs no device credentials or public audio endpoint.

| Operation | Host input | SDK behavior |
|---|---|---|
| Open | API version, source handle, sample format, rate, channels, clock domain | Negotiate a supported profile or reject before capture. Allocate bounded per-source state. |
| Push | Borrowed PCM, frame count, first sample index, capture clock reading and uncertainty | Consume or copy before return. Never block on inference or network I/O. Report accepted, invalid or dropped frames. |
| Discontinuity | Gap, clock reset, format change or reconnect | Flush partial windows, reset confirmation, count losses and invalidate timing until requalified. Reopen on format change. |
| Close | Source handle | Stop callbacks, discard partial audio and release buffers. Reopening starts a fresh session. |

Normalize to mono signed 16-bit little-endian PCM at 16 kHz. Emit exactly 48,000 samples per three-second window. Preserve source sample indices and account for resampling delay. Keep the newest pending window per source. A dropped window breaks continuity. Feed the existing local classifier and advisory logic through an adapter. Only a separate opt-in exporter may forward eligible metadata.

For M6a, replay generated silence, impulses and ramps at varying frame boundaries. Compare native windows byte-for-byte against the Linux input contract. Freeze reference downmix, resampling error and delay tolerances per additional profile before testing. Exercise invalid lengths, unsupported versions, interleaved sources, slow consumers and repeated open/close. Require no cross-source data, partial-window decisions or callbacks after close. Measure peak memory, CPU and callback p99 against declared host budgets.

For M6b, measure capture offset against a shared reference under idle, load, reconnect and restart conditions. Report median, p95, maximum absolute error, drift, sample count and excluded fraction per profile. Freeze the error budget and calibration lifetime before independent replay. Any eligible observation outside its reported bound fails that profile. Arrival-only feeds remain local until qualified.

## Proposed fleet boundaries

OEM host → local SDK and classifier → optional metadata exporter → regional collector → national coverage summaries. The [network design](unified-mesh.md) defines the reverse policy path and failure behavior. Existing loopback and private-LAN inference restrictions remain in force. The SDK, exporter and fleet services are unimplemented.


## Multi-detector home security architecture

Planned path for an authorized doorbell, camera or standalone microphone. See [detector defaults, alert audiences and urgency](detectors-and-alerts.md). The current drone monitor remains the compatibility baseline.

1. **Capture once.** Feed the same normalized PCM and timing descriptor to bounded local consumers. Keep the three-second ingest contract. A detector may inspect shorter sample ranges or retain bounded contiguous context across windows. Include capture buffering in latency measurements. Invalidate partial evidence on gaps, restart or source changes.
2. **Run enabled detectors.** Register a stable detector ID, revision, supported classes, input profile, context limit, decision thresholds, cooldown and resource budget. Share compatible features only when preprocessing matches. Isolate queues, timeouts and failures. Mark overload as missing coverage. Never interpret missing inference as silence.
3. **Decide per class.** Maintain state per physical source, session, detector and class. A transient impact and a repeating alarm need different confirmation rules. Allow simultaneous labels. Use an explicit abstention state. Do not compare uncalibrated scores across models. Merge duplicate evidence for the same source and class before notifying.
4. **Route locally.** Apply the private audience and urgency policy before delivery. The home path works without an account, SDK, radio or collector. Keep household alerts off the existing fixed drone radio path.
5. **Share selectively.** A separate exporter can submit eligible outdoor observations to the regional service. The collector independently enforces class, timing and enrollment rules. National coordination receives coarse aggregates only.

### Homeowner verification and reporting

The first planned emergency reporting path ends with a person. A participating homeowner receives a possible incident advisory, assesses what they can safely observe and independently decides whether to contact emergency services. This path requires no agency interface. The [interaction contract](detectors-and-alerts.md#homeowner-verification-and-reporting) separates three kinds of information.

| Owner | State | Boundary |
|---|---|---|
| Station or regional collector | Sensor observation or corroborated advisory | Only sensor evidence contributes to the existing quorum. No resident response can create a second source. |
| Resident client | Consent, notice acknowledgment and optional assessment per recipient and incident | Keep local and separate from inference. Neither a lack of response nor conflicting assessments changes anyone else's notice. |
| Homeowner and telephone service | Independently initiated emergency call | Outside Mesh-Alert. An optional user-initiated handoff to a dialer conveys no call outcome. Dispatch status is unknown. |

The public reference design uses synthetic notices and a fake dialer. The OEM audio SDK supplies samples only to the local processing path and needs no resident contacts or calling privileges. The nationwide backend receives no homeowner assessments, identities or call activity. Loss of service must never block independent use of a phone.

### Distribution boundaries

| Deliverable | Repository and dependency rule |
|---|---|
| MIT base | This tree owns the station, public contracts, reference adapters, local detector and routing interfaces, generated test vectors and documentation. Test a clean checkout without private packages or credentials. |
| Proprietary OEM SDK | Separate private package, version, build and license. Consume the public PCM contract and run the same conformance vectors. No backend enrollment required. |
| Proprietary nationwide backend | Separate private service and release process for enrollment, regional collection, correlation and national coordination. Consume only the approved observation contract. No dependency from the MIT station or offline SDK on this service. |

Keep private code, binaries, manifests, credentials and private build references outside this repository. Record independent compatibility results for each deliverable. Third-party models and datasets retain their own terms.
