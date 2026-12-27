# Mesh Alert

[![Validation](https://github.com/pskeffington/mesh_alert/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/pskeffington/mesh_alert/actions/workflows/validate.yml)
[MIT License](LICENSE) · [Roadmap](ROADMAP.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)

**Open-source, local-first acoustic monitoring research for Linux.**

Mesh Alert explores how locally hosted audio models can classify environmental sound, retain privacy and communicate unconfirmed observations for human review. The project combines a bounded audio pipeline, a local model interface, persistent service health and an optional Meshtastic advisory interface.

> **Research prototype, not a certified safety system.** Classifications can be wrong or unavailable. No field accuracy, detection range, source location, direction of travel or confirmed delivery is established. A single-channel microphone does not establish bearing. Human verification is required. Do not connect the project to automated response, tracking, targeting or navigation.

## Project principles

- **Local first:** no cloud inference dependency or bundled model. Keep recordings and sensitive configuration out of Git.
- **Human review:** conservative advisory semantics, explicit unknown and unavailable states, dry-run by default.
- **Reproducible:** versioned code and configuration, synthetic regression fixtures, documented limitations and evidence linked to commits.
- **Accessible:** language-neutral machine contracts and planned multilingual presentation.
- **Secure by design:** least privilege, verified TLS for LAN inference, private vulnerability reporting and review before release.

## What's implemented

| Component | Status |
| --- | --- |
| Linux local audio pipeline and strict classification interface | Implemented; synthetic tests |
| Local inference provider interface | Implemented; actual model qualification pending |
| Persistent health and recovery | Hosted synthetic recovery passed |
| Optional mesh message encoding | Offline encoding tests; hardware delivery not established |
| Observation contract and English, Hebrew (RTL), Ukrainian offline review | [Review-branch preview](https://github.com/pskeffington/mesh_alert/blob/3c178289a6ab37a3c3c629233b74c84627ad91af/docs/localization.md); not merged into main |

## Validation and limitations

Main's prior implementation commit [`d66449b`](https://github.com/pskeffington/mesh_alert/commit/d66449bc8e05a21032dbc725974ae86335efb5ea) passed the [hosted validation workflow](https://github.com/pskeffington/mesh_alert/actions/runs/52180889840). The [review branch also passed hosted validation](https://github.com/pskeffington/mesh_alert/actions/runs/52183364686); its [local validation receipt](https://github.com/pskeffington/mesh_alert/blob/3c178289a6ab37a3c3c629233b74c84627ad91af/docs/evidence/localization.md) documents a separate host-dependent TLS regression assertion. Both hosted runs passed the Python 3.11 and 3.14 jobs; service recovery ran on 3.14. The live CI badge above tracks the main branch, not field readiness.

Read the [test methodology](docs/testing.md), [recovery evidence](docs/evidence/recovery.md), and [evaluation limitations](docs/evaluation.md). Synthetic and mocked tests do not establish real-world performance or delivery. A successful CI job is not an OpenSSF certification.

## Documentation

| Looking for | Start here |
| --- | --- |
| Understand the design | [Architecture](docs/architecture.md) and [model compatibility](docs/model-compatibility.md) |
| Evaluate locally, without live broadcasts | [Installation](docs/installation.md), [configuration](docs/configuration.md), [testing](docs/testing.md) |
| Understand hardware limitations | [Hardware](docs/hardware.md) and [troubleshooting](docs/troubleshooting.md) |
| Follow progress | [Roadmap](ROADMAP.md), [changelog](CHANGELOG.md) |
| Inspect open-source security readiness | [OpenSSF alignment](docs/open-source-readiness.md), [security policy](SECURITY.md) |
| Contribute | [Contribution guide](CONTRIBUTING.md) |

Start with the documented offline or dry-run workflows. No live deployment is required to review the repository.

## License

Mesh Alert source and documentation are licensed under the [MIT License](LICENSE). External models, libraries and datasets have their own terms and are not granted the project's license. Review those separately before use.

OpenSSF alignment is a development objective; no formal Best Practices badge or compliance claim is made.
