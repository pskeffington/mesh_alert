# Configuration

The capture host's user service reads optional `~/.config/mesh-alert.env` at startup. Restrict it to the operator. Use literal values with no shell interpolation. Replace angle-bracket placeholders before use. A private LAN dry run with a PipeWire Pulse source uses the following settings.

```ini
CAPTURE_BACKEND=pulse
MIC=default
OPTIONS=--station A01 --provider input_audio --ai-host <AI_IPV4> --ai-ca /etc/mesh-alert/ca.pem --ai-port 8000 --model Qwen/Qwen2-Audio-7B-Instruct
```

ALSA and default input are the defaults. Check available devices with `arecord -L` or `pactl list short sources`. Confirm the selected input is a microphone. Station IDs accept 1–16 ASCII letters, digits, underscores or hyphens. The AI port ranges from 1 to 65535. See [model compatibility](model-compatibility.md) for providers.

## Inference

Omit `--ai-host` and `--ai-ca` to use HTTP on 127.0.0.1. For a [separate LAN server](installation.md#private-lan-inference), specify its literal private IPv4 address and the trusted PEM CA file. The server certificate must include that address as an IP subject alternative name (SAN). Both LAN address flags (`--ai-host` for inference and `--tcp` for the station) accept dotted-decimal IPv4 in 10/8, 172.16/12 or 192.168/16. Exclude URL prefixes, hostnames and port suffixes. The monitor never downgrades LAN requests to HTTP. The FFT baseline runs only on the capture host in dry-run mode.

Check explicit arguments before restarting. Copy all intended `OPTIONS` arguments into the command.

```bash
.venv/bin/python monitor.py --check-config --station A01 --provider input_audio \
  --ai-host '<AI_IPV4>' --ai-ca /etc/mesh-alert/ca.pem --ai-port 8000 \
  --model Qwen/Qwen2-Audio-7B-Instruct
```

This validates arguments and loads the configured CA. It does not read the env file, verify a remote certificate, open devices or call a model. Complete the [audio transport probe](model-compatibility.md#audio-transport-preflight) separately. Apply changes with `systemctl --user restart mesh-alert.service`.

## Meshtastic

Omit all radio flags for dry-run. Install the [optional radio profile](installation.md#optional-environments) first. Check an authorized station using **one** of these commands while other clients, including the live monitor, are disconnected.

```bash
.venv/bin/python monitor.py --check-radio --tcp '<RADIO_IPV4>'
.venv/bin/python monitor.py --check-radio --port /dev/ttyACM0
```

Run the check directly, outside `watch.sh` and the restarting user service. It opens a client connection and checks the [connection event](https://python.meshtastic.org/mesh_interface.html) without capturing audio or submitting a notification. A connected result does not prove channel access or receipt. The check forbids `--channel` and cannot be combined with `--check-config`.

* [TCP](https://python.meshtastic.org/tcp_interface.html) connects on fixed port 4403. Isolate the plaintext station connection as described in [security](../SECURITY.md).
* [USB serial](https://python.meshtastic.org/serial_interface.html) accepts ttyUSB or ttyACM paths and stable names under `/dev/serial/by-id/` or `/dev/serial/by-path/`.

For authorized **live broadcasts** verify the region, paired receiver, private channel and permission. Append exactly one transport and a channel index from 0 to 7 to the existing `OPTIONS` line. Use `--tcp <RADIO_IPV4> --channel <PRIVATE_INDEX>` or `--port /dev/ttyACM0 --channel <PRIVATE_INDEX>`. Keep the existing AI settings. All listeners on the channel may receive the message. Remove the transport and channel together to return to dry-run. Restart after each change.

Only two consecutive fresh drone labels can trigger. Four consecutive known negatives rearm. Attempts are at least 120 seconds apart. A failed send consumes that event. A disconnected client exits for supervisor restart, which can interrupt monitoring until the device returns. No backlog is sent. Keep radio flags absent for replay, automation and benchmarks.
