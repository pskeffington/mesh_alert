# Qwen2-Audio evaluation on AMD Vulkan

**M1 qualification FAIL.** Codex tested clean `71741f26751e5c5ae3a1750e80a1b913ccc2b27e` based on `3b568aa4184b164e45bc8bda5cb8565e11d73a0e`. Valid WAVs were decoded on the GPU. The endpoint passed the malformed input checks. Both synthetic negative controls produced incorrect positive labels. Do not connect this configuration to live intake or notifications.

## Installation and identity

The installation is under the operator account, outside Git working trees for the review branches. A separate evaluation checkout at the tested commit uses a dedicated CPython 3.14.10 virtual environment. The hash-pinned offline installation used the [review manifest](https://github.com/pskeffington/mesh_alert/blob/50c6007/docs/review/requirements-cp314-linux-x86_64.txt) with pip install --no-index --require-hashes --only-binary=:all: and a staged wheelhouse. No unit or production setting was changed.

The [conversion](https://huggingface.co/mradermacher/Qwen2-Audio-7B-Instruct-GGUF/tree/5bb6ddb5fa02170f2bc9fa3a9ef56aa52e4ee359) and [base model](https://huggingface.co/Qwen/Qwen2-Audio-7B-Instruct/tree/0a095220c30b7b31434169c3086508ef3ea5bf0a) metadata declare Apache-2.0. Neither file listing included a standalone LICENSE. The base revision is the inspected card revision. The conversion's exact training checkpoint is unverified. These declarations do not clear redistribution.

| Local file | Bytes | SHA-256 checked against revision LFS metadata |
|---|---:|---|
| Qwen2-Audio-7B-Instruct.Q4_K_M.gguf | 4790394016 | 1ef119f39f39258c39e1c95c6e0144da2733f4862c673add9afcf3a9d42f48bc |
| Qwen2-Audio-7B-Instruct.mmproj-Q8_0.gguf | 694562336 | 87c06047a53d32473df8a7101ef1310bfe559a74afd4caaf556e55dafb35ddab |

The existing llama.cpp CLI and server were build 12618 (c66103334). See [prior measurements and harnesses](gpu-controls.md) for executable identity and counter definitions. The test host used AMD Radeon RX 9060 XT, amdgpu and RADV Vulkan with the same nonconformance warning. Only the isolated runtime was started and it exited after testing.

## Observations

Generated fan and rain inputs each contained 48,000 mono PCM16 samples at 16 kHz, with 47,991 and 47,988 nonzero samples respectively. The harness ran in a network namespace with no external interfaces.

| CLI control | Exit | Elapsed ms including load | GPU evidence and result |
|---|---:|---:|---|
| Fan | 0 | 12675 | 33/33 layers, audio decode, compute delta 595891056 ns, incorrect positive |
| Rain | 0 | 7417 | 33/33 layers, audio decode, compute delta 598154853 ns, incorrect positive |
| Invalid bytes | 1 | 4487 | No encode or decode. Expected diagnostic missing, CLI rejection check inconclusive |
| Broken WAV | 1 | 3380 | Explicit decode error, no label |

Peak sampled CLI VRAM for each valid control was 6,514,672 KiB. The native CLI success flag checks decoding and label syntax only.

| Warm HTTP measurements | input_audio | audio_url |
|---|---|---|
| Direct negative probes outside the local guard | Both HTTP 400 | Both HTTP 400 |
| Local malformed container checks | Both rejected before transport | Both rejected before transport |
| 15 alternating pairs | 30 incorrect drone labels | 30 HTTP 400 responses |
| p50 / p95 ms | 1246.23 / 1463.60 | 13.57 / 17.66 for errors only |
| Requests per second | 0.790 | 72.55 rejections only |

Warm server RSS high-water mark was 4,810,380 KiB. Peak sampled single-client VRAM was 6,250,932 KiB. During input_audio requests graphics and compute advanced by 2,244,660,461 and 17,674,677,328 ns. No positive engine delta was sampled during audio_url errors. Request timings exclude startup and counter sampling. Two repeated controls cannot establish field accuracy or a one-hour no-drop result.

In a separate exploratory pass each control was submitted once per prompt and ordering. The original prompt yielded drone with both label orders. A neutral prompt yielded drone in original order and unknown in reverse order. This does not establish a cause or validate a replacement. Production prompt, thresholds and advisory logic remain unchanged.

## Reproduction

Use the [existing GPU harness](gpu-controls.md) in an isolated checkout of this revision with the two files above. Set both free-memory prechecks to greater than 7 GiB. For the HTTP harness import _send_audio_request from monitor and use the following test function in place of the original. Run the extra direct probes after the initial local checks and before counter sampling for each provider. This intentionally bypasses the local container guard for the two negative fixtures only.

```python
def test(b, provider, send=request_label):
    try:
        return send(b, 'fixture', port, provider)
    except ServerRejected as e:
        return 'rejected-' + str(e.status)
    except Exception as e:
        return type(e).__name__

# Inside the provider loop
print([(n, test(b, provider, _send_audio_request)) for n, b in samples[2:]])
```

For the exploratory pass only, keep the same HTTP settings and compare the original PROMPT in benchmarks/backend_controls.py to the following string followed by the comma-space joined LABELS. Repeat both with only the label list reversed.

```text
Identify the most prominent environmental sound. If uncertain use unknown. Return exactly one lowercase word from
```

## Correctness, privacy and limits

- monitor.py now checks the canonical 44-byte PCM header and exact payload length at the request boundary. This validates format only. An invalid payload containing arbitrary PCM values cannot be identified from a well-formed header alone.
- benchmarks/probe.py still tests server rejection over the wire. Independent review found that the callable probe could combine FFT decisions with a remote rejection. The fix rejects unsupported providers before processing. The reviewer reran the 13 focused synthetic tests and passed the change. tests/test_backend_validation.py and tests/test_probe.py cover both fixes.
- Pre-fix input tests reproduced 20 failures and one error. The separate FFT case reproduced one failure. After correction, the focused suite passed 13/13 and the full suite passed 73/73 with zero skips. The isolated installed copy passed `python -B -m unittest discover -v` in 11.139 s. Relative invocation via a parent directory produced prefix warnings. The absolute environment path passed `python -Werror -B monitor.py --check-config` and the prefix assertion. Both profile audits, shell syntax and whitespace checks exited zero.
- [CI run 52411514629](https://github.com/pskeffington/mesh_alert/actions/runs/52411514629) passed 73 tests on each of Python 3.11 and 3.14. The latter also passed hosted recovery. These checks use doubles and cannot establish GPU accuracy.
- Under [ADR-P01](https://github.com/pskeffington/mesh_alert/blob/57af652/docs/privacy-first.md), evidence is limited to generated inputs in memory, no real recipients and no production activity. PRV-01 is open. PRV-02 through PRV-05 were not run. No real recordings, hardware capture, operational inference, continuous soak or radio delivery were authorized by this test. Independent model qualification remains open.
