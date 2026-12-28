# Offline qualification receipt

Codex tested clean source `7117c5c82ac844a842131ce1ab6121f6677743d7` on review/backend-classifier-validation. The branch builds on `df29b27f3c7c641cb3d4e9bce5ceab8bc68193be`. Review scope is monitor.py response validation, tests/test_backend_validation.py and benchmarks/backend_controls.py. No threshold or radio changes. This receipt is a follow-up. No production service was started, stopped or reconfigured.

## M1 controls — FAIL

Host Linux x86_64, Python 3.14.10, amdgpu Navi 44, reported VRAM 17,095,983,104 bytes. At one inspection 15,953,666,048 bytes were in use device-wide. No inference attribution or GPU benchmark is inferred. The existing harness selects CPU, four threads and zero GPU layers.

| Local artifact | SHA-256 |
|---|---|
| llama-mtmd-cli build 12618, c66103334 | 3dfea162ad430023e745230d681f66bf0aaa1e2715634d4eee382f742c31a34e |
| Qwen2.5-Omni-3B-Q4_K_M.gguf | 4b0bd358c1e9ec55dd3055ef6d71c958c821533d85916a10cfa89c4552a86e29 |
| mmproj-Qwen2.5-Omni-3B-Q8_0.gguf | 4e6c816cd33f7298d07cb780c136a396631e50e62f6501660271f8c6e302e565 |

Reproduce with `python -B -m benchmarks.backend_controls "$CLI" "$WEIGHTS" "$PROJECTOR"` after assigning the matching local artifacts. The command exited 1. Timings include a new process and model load for every control. Generated data was passed by anonymous memory file.

| Generated control | CLI exit | Encoded | Audio decoded | Elapsed ms | Decision |
|---|---:|---|---|---:|---|
| Fan | 0 | yes | yes | 32415 | Decode PASS, incorrect positive label |
| Rain | 0 | yes | yes | 25425 | Decode PASS, incorrect positive label |
| Invalid buffer | 0 | yes | no | 7725 | FAIL, no explicit rejection |
| Broken WAV | 1 | no | no | 1114 | PASS, explicit rejection |

The harness success flag for valid WAVs requires decode evidence and a permitted label. It does not score correctness. Both valid controls returned the same incorrect label. No population accuracy or steady-state performance can be estimated from these samples. The invalid buffer produced no accepted classification in the harness. Reject this runtime combination for operational use pending investigation. No HTTP endpoint, upstream conversion provenance, weight license, target GPU execution, authorized field set or sustained throughput was qualified here.

## Software checks

| Command at tested SHA | Outcome |
|---|---|
| `python -B -m unittest tests.test_backend_validation -v` | exit 0, 8 passed in 0.248 s |
| `python -B -m unittest discover -v` | exit 0, 67 passed, 3 skipped, 0 failed in 10.712 s |
| `for f in *.sh scripts/*.sh; do bash -n "$f"; done` and `git diff --check df29b27 HEAD` | exit 0 |

Synthetic response parsing, explicit unknown, malformed metadata, refusals, timeout, unavailability, stale responses and interruption of confirmation passed using doubles. Those results do not qualify the model. Optional client absent for test_official_tcp_signature, test_api_without_connecting and test_official_client_encoded_advisory. No paired hardware, live inputs or transmissions were exercised.
