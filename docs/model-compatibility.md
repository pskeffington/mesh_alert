# Local audio model candidates

The [Qwen2-Audio-7B-Instruct model card](https://huggingface.co/Qwen/Qwen2-Audio-7B-Instruct) describes audio understanding. [Qwen2.5-Omni-7B](https://huggingface.co/Qwen/Qwen2.5-Omni-7B) also takes audio. Both list Apache-2.0. Neither exact weight revision nor a server build has been validated here. Require text output only. Check the [vLLM support table](https://docs.vllm.ai/en/latest/models/supported_models/) against the actual build and accelerator. An installed Qwen3.5 GGUF and projector alone provide insufficient evidence of WAV support.

Use a dedicated trusted offline server with pre-staged weights, no request logging, no remote fallback and no external forwarding. Example candidate command in the server environment, after checking flags

```bash
HF_HUB_OFFLINE=1 vllm serve /private/weights --served-model-name Qwen/Qwen2-Audio-7B-Instruct --host 127.0.0.1 --port 8000
```

The monitor posts to `/v1/chat/completions` over HTTP on 127.0.0.1 by default. For a separate GPU host, configure [verified LAN HTTPS](installation.md#private-lan-inference). The default input_audio provider sends base64 WAV. The audio_url variant sends an inline WAV data URI. Both require a single completed stop choice with an allowed label. HTTP errors, refusal, malformed output and stale clips cannot confirm events. A syntactically valid answer can still be wrong. The explicit fft CPU option requires NumPy, permits dry-run only and maps harmonic votes to drone or ambient. It is a heuristic, with no AI fallback on failure.

## Qualify a runtime

Record server package versions, weight commit and hashes, license, quantization, driver, backend and device assignments. On a clean checkout use multiple authorized, contrasting three-second mono 16 kHz PCM16 recordings. Inspect local server audio preprocessing counters and verify a malformed-audio negative control is rejected. A label or text-only health response cannot prove audio use.

```bash
python -m benchmarks.run /private/control.wav --provider input_audio --revision "$WEIGHT_SHA" --runtime "$SERVER_BUILD" --count 30
```

For LAN measurements append `--ai-host <AI_IPV4> --ai-ca /etc/mesh-alert/ca.pem` to the benchmark, probe or evaluation command, replacing the placeholder first. Use `--port` for the inference port on those tools and `--ai-port` on the monitor. Test from the capture host to include TLS and LAN overhead. Device counters sampled on the capture host cannot measure a remote GPU. Collect synchronized server-side evidence on the inference host separately.

Repeat per provider and recording. The first request is included. Percentiles use nearest rank. Throughput includes post-request sampling. RSS covers the client only. AMD sysfs samples are device-wide after each request, can miss short bursts and cannot prove GPU execution. Use --gpu to select the DRM device directory. Compare against idle and correlate the server PID's DRM fdinfo engine counter deltas and memory with backend logs. Check CPU offload and monitor server RSS separately. Require p95 below 3000 ms plus an hour of live dry-run capture with zero drops. Keep failed attempts and unavailable counts alongside timings.

### Audio transport preflight

Before selecting an endpoint, use two distinct authorized recordings with contrasting known content. Run outside the live service.

```bash
python -m benchmarks.probe /private/first.wav /private/second.wav \
  --provider input_audio --revision "$WEIGHT_SHA" --runtime "$SERVER_BUILD"
```

The probe requires a valid classification, HTTP 400, 415 or 422 for a malformed WAV of equal size, and another valid classification. It fails on text-only endpoints that accept the malformed payload, server errors and throttling. Repeat with `--provider audio_url` if required. Compare the emitted labels to known content. Even a successful transport probe only establishes selective rejection at the endpoint. An unrelated validation error can produce a similar status, and an audio decoder can be present even when the model ignores audio. Confirm preprocessing, model inputs and GPU activity independently.
