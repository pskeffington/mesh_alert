# Open-source security readiness

Mesh Alert follows an incremental, evidence-based approach informed by the Open Source Security Foundation (OpenSSF). This is a project-maintained readiness checklist, not a formal score, audit, certification or Best Practices badge.

Reference frameworks: [OpenSSF Best Practices criteria](https://www.bestpractices.dev/en/criteria) and [OpenSSF Scorecard](https://scorecard.dev/). A passing CI workflow is distinct from the Best Practices badge. A badge should be claimed only after completing the official assessment and obtaining a verifiable project-specific badge.

## Evidence and gaps

| Area | Observed practice | Remaining work |
| --- | --- | --- |
| Open licensing | [MIT LICENSE](../LICENSE) | Track external model, dependency and data licenses separately |
| Public documentation | [README](../README.md), [roadmap](../ROADMAP.md), [installation](installation.md), [changelog](../CHANGELOG.md) | Maintain accuracy against accepted revisions |
| Contribution process | [Contribution guidance](../CONTRIBUTING.md) and [engineering instructions](../AGENTS.md) | Establish evidence of independent reviews and contributor participation |
| Security reporting | [Security policy](../SECURITY.md) | Verify private reporting channel availability and establish maintainer response procedures |
| CI and regression | [Validation workflow](../.github/workflows/validate.yml), [main implementation run](https://github.com/pskeffington/mesh_alert/actions/runs/52180889840) | Document coverage, investigate environment-dependent failures, add static analysis as appropriate |
| CI least privilege | Workflow uses read-only contents permission and disables checkout credential persistence | Review all future workflows and branch protection; enforcement has not been verified |
| Dependency hygiene | Workflow actions and optional environment versions pinned; dependency audit in CI | Add update cadence, dependency provenance, reviewed lock manifest and release SBOM |
| Release integrity | Documented [rollback procedure](installation.md#upgrade-rollback-and-removal) | Establish immutable release artifacts, digest verification, signing/provenance and release approval |
| Privacy and human review | [Architecture](architecture.md) and [security defaults](../SECURITY.md) | Verify target deployment controls separately; keep operational configuration private |
| Formal OpenSSF badge | Not claimed | Complete criterion-by-criterion official assessment with maintainer authorization |

Repository governance controls, dependency audits and a green workflow cannot prove absence of vulnerabilities.

## Release review gates

- Record exact source revision, relevant dependencies and environmental assumptions.
- Verify test results and investigate failures; preserve separate host and CI receipts.
- Review license compatibility, vulnerability findings and documented privacy boundaries.
- Produce independently inspectable artifacts and checksums, document rollback, and obtain maintainer approval.
- Distinguish actual verified capabilities from plans and unresolved field or hardware qualification.

No public release or deployment is implied by this checklist.
