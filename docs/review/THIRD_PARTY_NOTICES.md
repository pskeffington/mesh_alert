# Third-party notices for the M00 source review

Scope is Git tree `b63c2b74adadd3ac6753eb61140e255e94e4c549`. This index identifies referenced software and materials. It does not supply the complete license texts, attribution files or corresponding source for a future bundle. See the [distribution review](licenses.md) before preparing one.

## Optional Python profiles

The repository contains requirements, imports and integration code. No third-party wheels are tracked. Each link identifies the reviewed PyPI release. License labels describe upstream declarations and require verification against the selected wheel, including embedded components. Preserve the original copyrights, licenses and applicable notices.

| Package and version | License signal | Use |
|---|---|---|
| [NumPy 2.3.5](https://pypi.org/project/numpy/2.3.5/) | BSD-3-Clause core, additional bundled terms | FFT, evaluation and tests |
| [Meshtastic 2.7.11](https://pypi.org/project/meshtastic/2.7.11/) | GPL-3.0-only | In-process serial and TCP radio client |
| [bleak 3.1.0](https://pypi.org/project/bleak/3.1.0/) | MIT | Radio profile |
| [certifi 2026.11.20](https://pypi.org/project/certifi/2026.11.20/) | MPL-2.0 | Radio profile |
| [charset-normalizer 3.5.3](https://pypi.org/project/charset-normalizer/3.5.3/) | MIT | Radio profile |
| [dbus-fast 5.2.0](https://pypi.org/project/dbus-fast/5.2.0/) | MIT | Radio profile |
| [idna 3.22](https://pypi.org/project/idna/3.22/) | BSD-3-Clause | Radio profile |
| [packaging 26.4](https://pypi.org/project/packaging/26.4/) | Apache-2.0 OR BSD-2-Clause | Radio profile |
| [protobuf 7.37.1](https://pypi.org/project/protobuf/7.37.1/) | BSD-3-Clause | Radio profile |
| [Pypubsub 4.0.7](https://pypi.org/project/Pypubsub/4.0.7/) | BSD-2-Clause | Radio profile |
| [pyserial 3.5](https://pypi.org/project/pyserial/3.5/) | BSD in metadata, [three-clause text](https://github.com/pyserial/pyserial/blob/v3.5/LICENSE.txt) | Radio profile |
| [PyYAML 6.0.5](https://pypi.org/project/PyYAML/6.0.5/) | MIT | Radio profile |
| [requests 2.34.2](https://pypi.org/project/requests/2.34.2/) | Apache-2.0 | Radio profile |
| [tabulate 0.9.0](https://pypi.org/project/tabulate/0.9.0/) | MIT | Radio profile |
| [urllib3 2.8.1](https://pypi.org/project/urllib3/2.8.1/) | MIT | Radio profile |
| [typing_extensions 4.16.0](https://pypi.org/project/typing-extensions/4.16.0/) | PSF-2.0 | Radio profile |

Review the [NumPy bundled inventory](https://github.com/numpy/numpy/blob/v2.3.5/LICENSES_bundled.txt) and actual wheel runtime libraries separately. For certifi, retain Mozilla notices and check [MPL section 3](https://www.mozilla.org/en-US/MPL/2.0/) source availability for covered files. A requirements entry alone does not establish which libraries or certificate data ship.

## Host, build and test tools

- The host supplies [Python and its standard library](https://docs.python.org/3/license.html), Bash, Linux, systemd, ALSA and optional PulseAudio or PipeWire compatibility. The launch scripts invoke [FFmpeg](https://ffmpeg.org/legal.html). Its LGPL baseline can change with GPL options, and nonfree combinations can prohibit redistribution. Record the executable hash, build configuration and linked libraries before bundling.
- The LAN example references NGINX and OpenSSL. GPU drivers, inference software, radio firmware and optional device utilities are operator supplied. Record exact upstream versions and licenses if included in any deliverable.
- [CI](../../.github/workflows/validate.yml) uses Ubuntu 24.04, actions/checkout v4 and actions/setup-python v5 at pinned commits, Python 3.11 and 3.14, pip 26.2.2, setuptools 84.1.0 and pip-audit 2.9.0. Audit tooling resolves additional dependencies. Development tools and runner images are outside the reviewed source package. Inventory them if shipping a development image.

## Models, recordings and other assets

- The [Qwen2-Audio-7B-Instruct card](https://huggingface.co/Qwen/Qwen2-Audio-7B-Instruct) declares Apache-2.0. The [Qwen2.5-Omni-7B license](https://huggingface.co/Qwen/Qwen2.5-Omni-7B/blob/main/LICENSE) carries the Apache 2.0 text and Alibaba Cloud copyright. Neither candidate is pinned for distribution. Record weight, tokenizer, projector, processor and code revisions separately. Review any conversion or quantization terms, applicable NOTICE files and changes under [Apache section 4](https://www.apache.org/licenses/LICENSE-2.0). The Qwen3.5 GGUF mention provides no artifact provenance.
- [vLLM](https://github.com/vllm-project/vllm) is an example server. [Legacy detector](../../BASELINE.md) instructions reference [yamnet-drone-detector](https://github.com/jwehlen-cell/yamnet-drone-detector), YAMNet and Keras assets. Permissions for the exact detector, model, training data and runtime stack remain unverified. Exclude them from packages pending review.
- Karol J. Piczak's [ESC-50 license and individual credits](https://github.com/karolpiczak/ESC-50/blob/master/LICENSE) specify CC BY-NC 3.0 for the collection and CC BY 3.0 for the ESC-10 subset. The importer spans the larger set. Preserve clip credits, license links, source IDs and crop descriptions. Obtain separate permission for uses beyond those grants. Record authorization, privacy clearance and retention for independent field recordings separately.
- No tracked audio, model weights, logos, icons, font files or standalone media were found in the baseline. Generated test inputs, Markdown examples and aggregate benchmark evidence do not grant rights to upstream data or brand marks. Obtain provenance and permissions for any future artwork.

## Qwen2.5-Omni-3B evaluation artifacts

Codex matched both local files by SHA-256 against the Git LFS metadata in [ggml-org revision 75f1b73](https://huggingface.co/ggml-org/Qwen2.5-Omni-3B-GGUF/tree/75f1b73b657a50f5092502799457ccb4a4a1f9df). These artifacts were used in the isolated GPU evaluation at station source `e1aa662c9d556a82f8ea59481a87873bcaa4c0f8`. Neither file is bundled with the MIT station.

| Artifact | SHA-256 |
|---|---|
| Qwen2.5-Omni-3B-Q4_K_M.gguf | 4b0bd358c1e9ec55dd3055ef6d71c958c821533d85916a10cfa89c4552a86e29 |
| mmproj-Qwen2.5-Omni-3B-Q8_0.gguf | 4e6c816cd33f7298d07cb780c136a396631e50e62f6501660271f8c6e302e565 |

The [conversion card](https://huggingface.co/ggml-org/Qwen2.5-Omni-3B-GGUF/blob/75f1b73b657a50f5092502799457ccb4a4a1f9df/README.md) identifies Qwen/Qwen2.5-Omni-3B and qwen-research. It points to the upstream license. The [Qwen Research License reviewed at f75b40e](https://huggingface.co/Qwen/Qwen2.5-Omni-3B/blob/f75b40e3da2003cdd6e1829b1f420ca70797c34e/LICENSE) has raw SHA-256 `ae8ef9d3fb476f735d9b9abeaab73b7f778b121c77427cd918ec3da01eefbc44`. This pins the terms inspected. The exact base checkpoint used during conversion remains unverified.

**Release hold.** Sections 1(i) and 2 limit the grant to noncommercial research or evaluation and direct commercial users to request a license. No separate commercial authorization was evidenced. Keep the pair out of operational and commercial builds pending written clearance and qualified review. Do not apply the 7B license or the station MIT declaration to this 3B conversion. Technical qualification also failed independently of licensing.

To reproduce the identity check, run `sha256sum` on each local file. Compare to each matching sibling's LFS SHA-256 in the [revision metadata](https://huggingface.co/api/models/ggml-org/Qwen2.5-Omni-3B-GGUF/revision/75f1b73b657a50f5092502799457ccb4a4a1f9df?blobs=true). Hash the upstream raw LICENSE bytes without line-ending conversion. This review used public metadata and license text only. No model or operator inputs were uploaded.

See the [wheel audit](wheel-audit.md) for the two NumPy builds, pyserial license gap and local offline test receipts.
