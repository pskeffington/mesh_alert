# mesh_alert

Automated mesh-drone alert system for Linux. An audio-capable local Qwen model listens to three-second clips and classifies each as drone, aircraft, vehicle, machinery, ambient or unknown. Two consecutive drone labels trigger one unconfirmed advisory. The microphone runs continuously. No text transcription or FFT prefilter is required.

## Primary build feature: authorized audio URLs

In addition to local microphones, the first release must accept operator-configured audio-capable UniFi Protect or comparable network stream URLs. The operator should be able to supply and replace an approved URL through protected local configuration, with a non-sensitive source alias, without changing classifier code. Credentials and addresses are never committed, logged or included in advisory messages.

**Status:** Network URL ingestion is a required, pending implementation. The current source accepts local ALSA microphone input only. Compatibility with particular devices and URL protocols must be established using authorized test feeds. See the [integration acceptance sequence](ROADMAP.md#primary-build-requirement--authorized-audio-url-input).

## Start locally

Install FFmpeg with ALSA support and Python 3.11+. Clone into ~/mesh_alert. On the same host, start a compatible audio server in its own GPU environment. Example for [vLLM](https://docs.vllm.ai/en/latest/models/supported_models/) with locally available weights or initial model download

```bash
vllm serve Qwen/Qwen2-Audio-7B-Instruct --host 127.0.0.1 --port 8000
```

In another terminal

```bash
cd ~/mesh_alert
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.3.5
python -m unittest -v
MIC=default bash watch.sh --station A01
```

NumPy supports the [optional baseline](BASELINE.md) and its tests. The main monitor uses Python's standard library. Select an ALSA device with MIC. Use --model and --ai-port for another local audio model exposing /v1/chat/completions with input_audio WAV support. A working text generation endpoint alone is insufficient. Disable server request logging where needed. Audio stays in memory in the monitor and goes to the loopback server. Use a trusted local server with appropriate retention settings.

## Persistent monitoring

```bash
mkdir -p ~/.config/systemd/user
cp mesh-alert.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now mesh-alert.service
journalctl --user -u mesh-alert.service -f
```

The user service starts at login and restarts on exit. For unattended boot configure user lingering, device permissions and separate startup for the inference server. Verify microphone access after logout. Stop with `systemctl --user disable --now mesh-alert.service`.

Each JSON line includes clip number, skipped count, classification, UTC and age since capture completed. The newest pending clip replaces an older one if inference falls behind. Gaps interrupt confirmation. Results older than six seconds are discarded. Unavailable or invalid inference suppresses alerts and retries on the next clip. Investigate missing logs, skipped clips or unavailable labels. Four consecutive known non-drone clips rearm the monitor. Cooldown is 120 seconds. Restart clears this state.

## Optional Meshtastic broadcast

Dry run is the default. Configure a shared private channel and region on both radios first. Install `python -m pip install 'meshtastic>=2,<3'` inside .venv. After confirming the actual channel and serial device, set ~/.config/mesh-alert.env using these example values

```ini
MIC=default
OPTIONS=--station A01 --port /dev/ttyACM0 --channel 1
```

Restart with `systemctl --user restart mesh-alert.service`. Only fixed advisory text, station and UTC go to the radio. Submitted means the API accepted the call. Confirm receipt on a second node. Serial errors cause a service restart. No message replay.

Prototype only. No field accuracy or range established. See [roadmap](ROADMAP.md) for acceptance tests.
