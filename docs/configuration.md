# Configuration

The user service reads optional `~/.config/mesh-alert.env` at startup. Restrict it to the operator. Use literal values, with no shell interpolation. Example for an authorized PipeWire Pulse source and local audio server

```ini
CAPTURE_BACKEND=pulse
MIC=default
OPTIONS=--station A01 --provider input_audio --ai-port 8000 --model Qwen/Qwen2-Audio-7B-Instruct
```

ALSA and default input are the defaults. Check available devices with `arecord -L` or `pactl list short sources`. Confirm the selected input is a microphone. Validate explicit arguments before restart with `.venv/bin/python monitor.py --check-config --station A01 --provider input_audio --ai-port 8000`. This checks syntax only. It does not read the env file, open devices, validate dependencies or call a model.

Station IDs accept 1–16 ASCII letters, digits, underscores or hyphens. Ports range from 1 to 65535. Providers are described in [model compatibility](model-compatibility.md). No automatic classifier substitution occurs.

## Optional serial output

Omit both radio flags for dry-run. Adding both `--port /dev/ttyACM0 --channel 1` enables real channel broadcasts. USB serial paths may use ttyUSB, ttyACM or stable /dev/serial/by-id or by-path names. Channel indices range from 0 to 7. Verify the private channel, region, consent and device mapping separately. Use the [official serial client](https://python.meshtastic.org/serial_interface.html). The [connection event](https://python.meshtastic.org/mesh_interface.html) indicates client state only.

Only two consecutive fresh drone labels can trigger. Four consecutive known negatives rearm. Attempts are at least 120 seconds apart. A failed send consumes that event. A disconnected client exits for supervisor restart, which can interrupt monitoring until the device returns. No backlog is sent. Keep radio flags absent for replay, automation and benchmarks.
