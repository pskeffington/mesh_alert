# Rotor Mesh | Linux acoustic monitor

> This document covers the legacy one-second FFT pipeline. For the current three-second monitor and user service, start with the [Mesh-Alert guide](README.md).

A single microphone feeds FFmpeg and a Python process. Each complete second of mono 16 kHz signed little-endian PCM produces a decision. JSON lines go to stdout. Only candidate text goes to a USB Meshtastic radio. No raw audio is saved. No location, tracking or identity estimate.

## Run on Garuda / Arch Linux

Install system prerequisites if absent with `sudo pacman -S --needed python ffmpeg alsa-utils`. From this directory run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.3.5
python -m unittest -v
arecord -L
MIC=default ./listen.sh --station A01 --verbose
```

Use Python 3.11–3.14 for this NumPy pin. Select an ALSA capture device with MIC, for example plughw:1,0. Stop with Ctrl-C. To replay a labeled recording offline use

```bash
ffmpeg -loglevel error -i sample.wav -ac 1 -ar 16000 -f s16le - | python rotor.py --verbose
```

## Enable radio output

Install the official [Meshtastic Python client](https://python.meshtastic.org/) in the active environment. Configure both radios beforehand with the local region and a shared private channel key. Verify the actual sending channel index in the app. Index 1 below is an example. All listeners on that channel can receive the broadcast. Close other serial clients.

```bash
python -m pip install 'meshtastic>=2,<3'
ls /dev/serial/by-id/
./listen.sh --station A01 --port /dev/ttyACM0 --channel 1
```

Use only live input with radio flags. Replay runs at file speed. UTC represents processing time. A submitted event means the API returned. Verify receipt on a second node. An exception exits with an error. Restart after restoring connectivity. No durable queue or retry. Restart resets suppression.

## Detection options

Default NumPy FFT baseline requires five persistent harmonics out of eight across at least three quarter-second windows per harmonic, including the fundamental. It searches 80–500 Hz in 4 Hz steps. It can miss varying rotor speeds and trigger on machinery or voices. The harmonic count is diagnostic, never a probability.

For an optional learned decision use [yamnet-drone-detector](https://github.com/jwehlen-cell/yamnet-drone-detector). Review code, weights and license before use. In a separate compatible Python environment install upstream requirements and follow upstream setup for YAMNet assets. With the checkout alongside this folder run

```bash
export PYTHONPATH="$PWD/../yamnet-drone-detector"
./listen.sh --verbose --model "$PYTHONPATH/models/drone_classifier_binary.keras"
```

The model replaces the harmonic decision at threshold 0.7. Both modes require three consecutive positives, ten negative seconds to rearm and at least 120 audio seconds between alerts. Only one alert per continuous event. Model assets are external and may require network access on first use.

## Commissioning

Start in dry run. Log separate sessions with known flight times and background-only periods including wind, traffic, mowers and fans. Compare modes on identical recordings. Count matched flights, missed flights, false events per background hour and elapsed audio seconds to first alert. Hold out whole days for evaluation. Check that inference keeps up with capture. Verify radio receipt separately on a controlled channel. Treat every alert as unconfirmed.

Development checks used synthetic signals, mocked radio and mocked classifier only. No field accuracy, detection range, inference throughput or RF delivery established.
