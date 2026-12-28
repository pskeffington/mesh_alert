# Working on mesh_alert

Read README.md, ROADMAP.md and SECURITY.md. Record the clean source SHA, owner, affected files and acceptance evidence. Use focused Git commits. Give independent reviewers separate ownership. Run `python -m unittest discover -v`, shell syntax checks and `git diff --check`. Report skips, errors, tests with doubles and target hardware checks separately.

Default inference to loopback. Allow remote inference only on the operator LAN with an RFC 1918 IPv4 literal and verified HTTPS. Require a trusted CA and an IP SAN matching the target. Preserve USB serial and restrict Meshtastic TCP to an isolated private LAN. Keep station addresses and deployment certificates outside Git. Keep dry-run as default and never broadcast in automated tests. Preserve fixed advisories, bounded capture and fail-closed classification. Do not commit recordings, model files, credentials, private manifests or live settings. Use generated fixtures. Keep independent test labels isolated. Document procedures in docs and sanitized observations under docs/evidence. Require human approval for deployment and releases.

## M6 and M6a

For either milestone follow the [parallel implementation assignment](docs/codex-m6-m6a.md). Freeze the shared contract first. Keep proprietary SDK and backend implementation outside this MIT repository.

## Privacy-first production engineering

Read [ADR-P01](docs/privacy-first.md) before changes affecting data, consent, notices, enrollment or research. Keep local use independent, separate opt-ins and recheck authorization for retries and withdrawal. Use generated fixtures; do not store or disclose personal audio, precise locations or identifying metadata. Record applicable PRV gate status and independent evidence alongside milestone results. No country rollout or production release without approved jurisdiction review and human authorization.
