# Project roadmap

Mesh Alert is a research prototype. The goal is transparent, privacy-preserving environmental audio research, with reproducible evidence, accessible presentation and appropriately bounded human-review advisories. Milestones describe development progress, not certification or field readiness.

## Engineering progress

| Milestone | Current status | Remaining evidence |
| --- | --- | --- |
| M0 — Local audio pipeline | Implemented | Preserve verified data handling, input validation and regression coverage |
| M1 — Local model interface | Providers tested offline | Establish compatibility and document the reproducible test environment |
| M2 — Persistence and reliability | [Hosted synthetic recovery passed](docs/evidence/recovery.md) | Independent host lifecycle and endurance evidence; report gaps and limitations |
| M3 — Message interface | Offline encoding tested | Separate authorized hardware/receipt review; no inferred delivery or automated actions |
| M3-A — Observation contract | [Proposed on review branch](https://github.com/pskeffington/mesh_alert/blob/3c178289a6ab37a3c3c629233b74c84627ad91af/docs/classification-alert-contract.md) | Review typed local representation, uncertainty and unchanged interface compatibility |
| M3-B — Accessibility | [English, Hebrew and Ukrainian offline report preview](https://github.com/pskeffington/mesh_alert/blob/3c178289a6ab37a3c3c629233b74c84627ad91af/docs/localization.md) | Native-speaker editorial review, accessibility and target-client rendering checks |
| M4 — Research validation | Offline harness tested | Independent methodological review, reproducible provenance and honest reporting of uncertainty; no field claims |
| M5 — Release engineering | Isolated core install tested | Reviewed dependency inventory, reproducible artifacts, documented rollback and maintainer-approved release |

Review-branch work above is not part of main until reviewed and accepted. Main CI results and review-branch results are recorded separately. Prior milestone criteria remain available in the [historical roadmap](https://github.com/pskeffington/mesh_alert/blob/d66449bc8e05a21032dbc725974ae86335efb5ea/ROADMAP.md).

## Forward-looking priorities

1. **Reproducible research:** retain immutable revision references; clearly distinguish test doubles, generated fixtures and independently observed outcomes.
2. **Accessible documentation:** plain-language classifications, clear uncertainty and native-speaker review for localized reports, including right-to-left rendering.
3. **Supply-chain integrity:** maintain pinned dependencies and workflow actions; review dependency licenses and published vulnerabilities; develop an SBOM and artifact verification for releases.
4. **Maintainability:** focused change sets, reviewed contributions, explicit compatibility contracts and clear installation/removal documentation.
5. **Privacy and safety:** data minimization, private disclosure, no raw recordings in Git, no automated responses, no inferred direction from single-channel audio.

See [OpenSSF alignment](docs/open-source-readiness.md) for the governance and release-readiness checklist. No dates are promised for unresolved milestones. Passing tests do not imply real-world detection performance, radio receipt, or field readiness. Scope does not include target localization, tracking, trajectories or automated designation.
