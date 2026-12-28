# Mesh-Alert

Home security is a primary use case for Mesh-Alert. The [planned multi-detector design](docs/detectors-and-alerts.md) lets one doorbell listen for glass breaking, audible alarms and possible road collisions alongside drones. An urgent alert can stay inside one home. Only eligible outdoor events could reach opted-in neighbors through a [nationwide acoustic synchronization network](docs/unified-mesh.md). The planned [OEM audio ingest SDK](docs/architecture.md#oem-audio-ingest-sdk) gives manufacturers a common interface for existing audio pipelines. The Linux station is the working reference implementation for local monitoring. The base remains MIT. The OEM SDK and nationwide backend are separate planned proprietary products.

**Planned homeowner role** — [Opted-in homeowners](docs/detectors-and-alerts.md#homeowner-verification-and-reporting) could review nearby crash advisories from a safe location and decide whether to call emergency services themselves. No response in Mesh-Alert places a call or confirms that help is on the way. The current station has no homeowner notification or dispatch integration.

**Available today** — A station sends three-second clips to an audio-capable Qwen runtime. Two consecutive drone labels trigger one unconfirmed advisory. Optional Meshtastic broadcast distributes that advisory.

**Planned** — Regional collectors would corroborate nearby observations. A national service would coordinate timing policy and summarize coverage across regions. The current monitor does not upload events, synchronize microphones or locate aircraft.

See the [roadmap](ROADMAP.md), [security guidance](SECURITY.md) and [MIT license](LICENSE).

## Privacy-first by design

Mesh-Alert is designed for voluntary civilian safety. **Your device. Your choice.** Standalone local functionality must remain available without fleet enrollment. New detectors and external sharing are disabled by default in the proposed production design. Opt-in to receive community notices, contribute eligible metadata or support research must be separate and revocable.

Raw household audio stays local by default; no speech transcription, voice identification, person tracking or sale of personal recordings. A device owner's consent does not substitute for bystander rights. Shared civilian metadata must be minimized and purpose-bound, and human users retain the decision whether to seek assistance. No automated dispatch.

Read the [Privacy-first production engineering decision](docs/privacy-first.md) for consent requirements, retention/deletion, country-specific legal approval and mandatory release gates. These are development and qualification requirements, not a claim of implemented compliance.

## Primary build feature: authorized audio URLs

In addition to local microphones, the first release must accept operator-configured audio-capable UniFi Protect or comparable network stream URLs. The operator should be able to supply and replace an approved URL through protected local configuration, with a non-sensitive source alias, without changing classifier code. Credentials and addresses are never committed, logged or included in advisory messages.

**Status:** Network URL ingestion is a required, pending implementation. The current source accepts local ALSA microphone input only. Compatibility with particular devices and URL protocols must be established using authorized test feeds. See the [integration acceptance sequence](ROADMAP.md#primary-build-requirement--authorized-audio-url-input).

## Start locally

Use [installation and removal](docs/installation.md) and [qualify a local runtime](docs/model-compatibility.md) before service use. The default uses an audio server on loopback. A separate inference host can serve the same API over verified HTTPS on a private LAN. No model is bundled.

```bash
cd ~/mesh_alert
bash scripts/install.sh
source .venv/bin/activate
MIC=default bash watch.sh --station A01
```

See [configuration](docs/configuration.md), [hardware](docs/hardware.md), [architecture](docs/architecture.md), [testing](docs/testing.md), [evaluation](docs/evaluation.md) and [troubleshooting](docs/troubleshooting.md).

## Private LAN deployment

Run the monitor and microphone on the capture host. Keep the model on the GPU host and reach the Meshtastic station over an isolated LAN. No cloud endpoint or GUI is required. Administer the hosts over SSH. Follow the [TLS setup](docs/installation.md#private-lan-inference) and [radio checks](docs/configuration.md#meshtastic) before enabling notifications. Start with a foreground dry run after replacing the placeholders.

```bash
MIC=default bash watch.sh --station A01 --ai-host '<AI_IPV4>' --ai-ca /etc/mesh-alert/ca.pem --ai-port 8000
```

For persistent use put the same arguments in `OPTIONS` in `~/.config/mesh-alert.env`. The service does not inherit the foreground command.

## Persistent monitoring

```bash
bash scripts/install.sh
systemctl --user daemon-reload
systemctl --user enable --now mesh-alert.service
journalctl --user -u mesh-alert.service -f
```

The user service starts at login and restarts on exit. For unattended boot configure user lingering, device permissions and separate startup for the inference server. Verify microphone access after logout. Stop with `systemctl --user disable --now mesh-alert.service`.

Each JSON line includes clip number, skipped count, classification, pre-inference UTC and age since capture completed. The newest pending clip replaces an older one if inference falls behind. Gaps interrupt confirmation. Results older than six seconds are discarded. Unavailable or invalid inference suppresses alerts and retries on the next clip. Investigate missing logs, skipped clips or unavailable labels. Four consecutive known non-drone clips rearm the monitor. Cooldown is 120 seconds. The service persists the active latch and cooldown. Manual runs without STATE_DIRECTORY reset them.

## Optional Meshtastic broadcast

Dry run is the default. Install the [radio dependencies](docs/installation.md#optional-environments) and verify the private channel, region and receiver. Use [the connection check](docs/configuration.md#meshtastic) first. For authorized live operation append either `--tcp <RADIO_IPV4>` or `--port /dev/ttyACM0` plus `--channel <PRIVATE_INDEX>` to the existing `OPTIONS` and restart with `systemctl --user restart mesh-alert.service`.

Only fixed advisory text, station and UTC go to the radio. Submitted means the API accepted the call. Confirm receipt on a second node. Connection failures can restart the service. No message replay.

Prototype only. No field accuracy or range established. See [roadmap](ROADMAP.md) for acceptance tests.

## License

The Mesh-Alert base program and its documentation are available under the [MIT License](LICENSE). Preserve the copyright and permission notice when redistributing copies or substantial portions. Model weights, datasets and third-party software retain their own licenses.
