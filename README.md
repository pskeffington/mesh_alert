# mesh_alert

Automated mesh-drone alert system for Linux. An audio-capable local Qwen model listens to three-second clips and classifies each as drone, aircraft, vehicle, machinery, ambient or unknown. Two consecutive drone labels trigger one unconfirmed advisory. The microphone runs continuously. No text transcription or FFT prefilter is required.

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

Each JSON line includes clip number, skipped count, classification, UTC and age since capture completed. The newest pending clip replaces an older one if inference falls behind. Gaps interrupt confirmation. Results older than six seconds are discarded. Unavailable or invalid inference suppresses alerts and retries on the next clip. Investigate missing logs, skipped clips or unavailable labels. Four consecutive known non-drone clips rearm the monitor. Cooldown is 120 seconds. The service persists the active latch and cooldown. Manual runs without STATE_DIRECTORY reset them.

## Optional Meshtastic broadcast

Dry run is the default. Install the [radio dependencies](docs/installation.md#optional-environments) and verify the private channel, region and receiver. Use [the connection check](docs/configuration.md#meshtastic) first. For authorized live operation append either `--tcp <RADIO_IPV4>` or `--port /dev/ttyACM0` plus `--channel <PRIVATE_INDEX>` to the existing `OPTIONS` and restart with `systemctl --user restart mesh-alert.service`.

Only fixed advisory text, station and UTC go to the radio. Submitted means the API accepted the call. Confirm receipt on a second node. Connection failures can restart the service. No message replay.

Prototype only. No field accuracy or range established. See [roadmap](ROADMAP.md) for acceptance tests.

## Local observation contract (proposed)

See the [classifier, advisory and direction contract](docs/classification-alert-contract.md) for typed local observations and implementation acceptance criteria. Current mono audio does not establish bearing. Local qualitative human notes are separate from classification and are not broadcast.

## Localized offline review

Generate a static local observation report in English, Hebrew or Ukrainian from an authorized saved JSONL log. See [localized offline review](docs/localization.md). This presentation-only feature preserves existing model labels, log schema and radio messages.

For a persistent, offline review queue with local acknowledgement, dismissal and decision history, see [Advisory review](docs/advisory-review.md). The review tool imports saved observations only. Acknowledgement never confirms an observation.
