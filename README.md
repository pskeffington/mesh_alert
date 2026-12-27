# mesh_alert

Automated mesh-drone alert system for Linux. An audio-capable local Qwen model listens to three-second clips and classifies each as drone, aircraft, vehicle, machinery, ambient or unknown. Two consecutive drone labels trigger one unconfirmed advisory. The microphone runs continuously. No text transcription or FFT prefilter is required.

## Start locally

Use [installation and removal](docs/installation.md) and [qualify a local runtime](docs/model-compatibility.md) before service use. A compatible server must already be listening on loopback. No model is bundled.

```bash
cd ~/mesh_alert
bash scripts/install.sh
source .venv/bin/activate
MIC=default bash watch.sh --station A01
```

See [configuration](docs/configuration.md), [hardware](docs/hardware.md), [architecture](docs/architecture.md), [testing](docs/testing.md), [evaluation](docs/evaluation.md) and [troubleshooting](docs/troubleshooting.md).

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

Dry run is the default. Configure a shared private channel and region on both radios first. Install `python -m pip install -r requirements-radio.txt` inside .venv. After confirming the actual channel and serial device, set ~/.config/mesh-alert.env using these example values

```ini
MIC=default
OPTIONS=--station A01 --port /dev/ttyACM0 --channel 1
```

Restart with `systemctl --user restart mesh-alert.service`. Only fixed advisory text, station and UTC go to the radio. Submitted means the API accepted the call. Confirm receipt on a second node. Serial errors cause a service restart. No message replay.

Prototype only. No field accuracy or range established. See [roadmap](ROADMAP.md) for acceptance tests.
