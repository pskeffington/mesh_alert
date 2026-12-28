# M1 and M5 artifact verification

## Qwen2.5-Omni-3B evaluation artifacts

Codex matched both local files by SHA-256 against the Git LFS metadata in [ggml-org revision 75f1b73](https://huggingface.co/ggml-org/Qwen2.5-Omni-3B-GGUF/tree/75f1b73b657a50f5092502799457ccb4a4a1f9df). These artifacts were used in the isolated GPU evaluation at station source `e1aa662c9d556a82f8ea59481a87873bcaa4c0f8`. Neither file is bundled with the MIT station.

| Artifact | SHA-256 |
|---|---|
| Qwen2.5-Omni-3B-Q4_K_M.gguf | 4b0bd358c1e9ec55dd3055ef6d71c958c821533d85916a10cfa89c4552a86e29 |
| mmproj-Qwen2.5-Omni-3B-Q8_0.gguf | 4e6c816cd33f7298d07cb780c136a396631e50e62f6501660271f8c6e302e565 |

The [conversion card](https://huggingface.co/ggml-org/Qwen2.5-Omni-3B-GGUF/blob/75f1b73b657a50f5092502799457ccb4a4a1f9df/README.md) identifies Qwen/Qwen2.5-Omni-3B and qwen-research. It points to the upstream license. The [Qwen Research License reviewed at f75b40e](https://huggingface.co/Qwen/Qwen2.5-Omni-3B/blob/f75b40e3da2003cdd6e1829b1f420ca70797c34e/LICENSE) has raw SHA-256 `ae8ef9d3fb476f735d9b9abeaab73b7f778b121c77427cd918ec3da01eefbc44`. This pins the terms inspected. The exact base checkpoint used during conversion remains unverified.

**Release hold.** Sections 1(i) and 2 limit the grant to noncommercial research or evaluation and direct commercial users to request a license. No separate commercial authorization was evidenced. Keep the pair out of operational and commercial builds pending written clearance and qualified review. Do not apply the 7B license or the station MIT declaration to this 3B conversion. Technical qualification also failed independently of licensing.

To reproduce the identity check, run `sha256sum` on each local file. Compare to each matching sibling's LFS SHA-256 in the [revision metadata](https://huggingface.co/api/models/ggml-org/Qwen2.5-Omni-3B-GGUF/revision/75f1b73b657a50f5092502799457ccb4a4a1f9df?blobs=true). Hash the upstream raw LICENSE bytes without line-ending conversion. This review used public metadata and license text only. No model or operator inputs were uploaded.
