"""Run from repository root with python -m benchmarks.run."""
import argparse
import hashlib
import json
import math
import platform
import resource
import subprocess
import time
import wave
from collections import Counter
from pathlib import Path

import lan
from monitor import PROVIDERS, SIZE, classify


def sample(path):
    try:
        return int(path.read_text())
    except (OSError, ValueError):
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('wav')
    parser.add_argument('--provider', choices=PROVIDERS, default='input_audio')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--model', default='Qwen/Qwen2-Audio-7B-Instruct')
    parser.add_argument('--revision', required=True)
    parser.add_argument('--runtime', required=True)
    parser.add_argument('--count', type=int, default=30)
    parser.add_argument('--gpu', type=Path, default=Path('/sys/class/drm/card1/device'))
    lan.add_ai_options(parser)
    args = parser.parse_args()
    try:
        endpoint = lan.endpoint(args)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if not 1 <= args.port <= 65535 or (args.provider == 'fft' and endpoint):
        parser.error('invalid port or LAN endpoint for FFT')
    if not 1 <= args.count <= 10000:
        parser.error('count must be 1..10000')
    with wave.open(args.wav) as stream:
        if stream.getparams()[:4] != (1, 2, 16000, 48000):
            parser.error('expected exactly three seconds, mono 16 kHz PCM16')
        pcm = stream.readframes(48000)
    if len(pcm) != SIZE:
        parser.error('truncated clip')
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    timings, busy, memory = [], [], []
    labels = Counter()
    start = time.perf_counter()
    for _ in range(args.count):
        before = time.perf_counter()
        label = classify(pcm, args.model, args.port, args.provider, endpoint)
        timings.append((time.perf_counter() - before) * 1000)
        labels[label] += 1
        if args.provider != 'fft' and endpoint is None:
            busy.append(sample(args.gpu / 'gpu_busy_percent'))
            memory.append(sample(args.gpu / 'mem_info_vram_used'))
    elapsed = time.perf_counter() - start
    timings.sort()
    print(json.dumps(dict(commit=commit, transport='lan-tls' if endpoint else 'local', provider=args.provider, revision=args.revision,
                          model=args.model if args.provider != 'fft' else 'rotor.score',
                          runtime=args.runtime, python=platform.python_version(),
                          pcm_sha256=hashlib.sha256(pcm).hexdigest(), labels=labels,
                          p50_ms=timings[math.ceil(.5*args.count)-1],
                          p95_ms=timings[math.ceil(.95*args.count)-1],
                          clips_per_second=args.count / elapsed,
                          client_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          device_max_busy_pct=max(filter_valid(busy), default=None),
                          device_max_vram_bytes=max(filter_valid(memory), default=None))))


def filter_valid(values):
    return (v for v in values if v is not None)


if __name__ == '__main__':
    main()
