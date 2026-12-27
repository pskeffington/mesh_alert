# Software validation record

Owner Codex. Initial GitHub main be041bec07fcb09f51351ca56868f8942b08ab76.
Tested clean worktree 82937ebbf44237c8685ffaa978b37ccfb778cb7a, tree e9a5562a6e74aa478099fdf2ea0321e2e883002b. The GitHub Git data API transported commits because shell DNS was unavailable. Matching tree IDs were checked before branch updates. Repository AGENTS.md was absent at intake.

## Local checks

All commands below exited 0. Python 3.14.10, NumPy 2.5.5, FFmpeg n9.1. The local NumPy differs from the CI pin.

```bash
python -m unittest discover -q
git diff --check be041be
for f in *.sh scripts/*.sh; do bash -n "$f" || exit; done
d=$(mktemp -d)
ffmpeg -loglevel error -f lavfi -i 'sine=frequency=440:sample_rate=16000:duration=3' "$d/control.wav"
python -m benchmarks.run "$d/control.wav" --provider fft --runtime numpy-2.5.5 --revision "$(git rev-parse HEAD)"
```

28 passed, two skipped (loopback creation denied and optional radio client absent). Includes a clean temporary HOME with actual venv, dependency audit, guarded removal and stubbed systemctl. A stalled-consumer test exercised 28,800 synthetic windows without real-time pacing. Independent review reproduced nested model error handling defects, then confirmed rejection after repair. No real radio calls.

[fft.json](fft.json) SHA-256 1a592778e5da6d2c0c7b5379303c35b6074c436e1f49d613c67efbb3d7b323f3. One repeated generated tone, 30 CPU baseline decisions including cold import. No AI inference, field accuracy or live throughput can be inferred.

## Hardware inventory and open checks

On this x86_64 host, `lspci` showed Navi 44 at 03:00.0. The amdgpu driver was bound on kernel 7.3.9-zen1-1-zen. `cat /sys/bus/pci/devices/0000:03:00.0/mem_info_vram_total` returned 17095983104 bytes. llama-server reported build 12618 c66103334. Ollama was installed but `ollama list` could not open a socket. No vLLM command or confirmed Qwen audio checkpoint found. No /dev/dri, /dev/snd, ttyUSB or ttyACM nodes exposed. `systemd-analyze --user verify deploy/systemd/mesh-alert.service` exited 1 with socket permission errors.

M1–M4 acceptance remains blocked on authorized recordings, runtime and GPU measurements, live service recovery and soak, paired receipt and a licensed held-out corpus. M5 requires a qualified server environment and tested rollback on target. No deployment or release.
