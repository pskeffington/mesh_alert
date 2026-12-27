"""Streaming acoustic candidate monitor. All audio stays local."""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
import numpy as np

RATE = 16000
WINDOW = np.hanning(RATE // 4)


def score(pcm):
    x = np.frombuffer(pcm, dtype='<i2').astype(float) / 32768
    x -= x.mean()
    if np.mean(x*x) < 1e-7 or np.mean(abs(x) >= .999) > .01:
        return 0
    # Four independent spectra per second. Require a persistent harmonic comb.
    power = abs(np.fft.rfft(x.reshape(4, -1) * WINDOW)) ** 2
    best = 0
    for base in range(20, 126):  # 80 to 500 Hz at 4 Hz/bin
        centers = base * np.arange(1, 9)
        peaks = power[:, centers[:, None] + np.arange(-1, 2)].max(axis=2)
        floor = np.median(power[:, centers[:, None] + np.arange(-8, 9)], axis=2)
        hits = (peaks > 16 * (floor + 1e-10)) & (peaks > .005 * power.max(axis=1, keepdims=True))
        if hits[:, 0].sum() >= 3:
            best = max(best, int((hits.sum(axis=0) >= 3).sum()))
    return best


def frames(stream):
    buf = bytearray()
    while chunk := stream.read(2 * RATE - len(buf)):
        buf.extend(chunk)
        if len(buf) == 2 * RATE:
            yield bytes(buf)
            buf.clear()


def monitor(stream, station, radio=None, channel=None, verbose=False, cooldown=120, model=None):
    streak = quiet = 0
    active = False
    eligible = 0
    for second, frame in enumerate(frames(stream), 1):
        count = score(frame)
        hit = count >= 5
        if model is not None:
            audio = np.frombuffer(frame, dtype='<i2').astype(np.float32) / 32768
            hit = bool(model.detect(audio, RATE)['drone_detected'])
        streak = streak + 1 if hit else 0
        quiet = 0 if hit else quiet + 1
        if quiet >= 10:
            active = False
        event = streak >= 3 and not active and second >= eligible
        if not (event or verbose):
            continue
        now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        row = dict(utc=now, station=station, audio_second=second, harmonics=count,
                   candidate=event, hit=hit, detector="yamnet" if model is not None else "comb")
        if event:
            active = True
            eligible = second + cooldown
            msg = f'{station} POSSIBLE DRONE sound {now} harmonics={count}/8 VERIFY'
            row.update(text=msg, status='dry-run')
            if radio is not None:
                try:
                    radio.sendText(msg, channelIndex=channel, wantAck=False)
                    row['status'] = 'submitted'
                except Exception as exc:
                    row.update(status='failed', error=type(exc).__name__)
                    print(json.dumps(row), flush=True)
                    raise
        print(json.dumps(row), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--station', default='A01')
    p.add_argument('--port')
    p.add_argument('--channel', type=int, choices=range(8))
    p.add_argument('--verbose', action='store_true')
    p.add_argument("--model", help="optional binary Keras classifier path")
    args = p.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]{1,16}', args.station):
        p.error('invalid station ID')
    if bool(args.port) != (args.channel is not None):
        p.error('specify both port and channel for live alerts')
    model = None
    if args.model:
        from drone_detector import DroneDetector
        model = DroneDetector(model_path=args.model, threshold=0.7)
        model.detect(np.zeros(RATE, dtype=np.float32), RATE)
    radio = None
    if args.port:
        from meshtastic.serial_interface import SerialInterface
        radio = SerialInterface(devPath=args.port)
    try:
        monitor(sys.stdin.buffer, args.station, radio, args.channel, args.verbose, model=model)
    finally:
        if radio is not None:
            radio.close()


if __name__ == '__main__':
    main()
