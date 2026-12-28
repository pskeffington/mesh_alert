# M00 rights and distribution review

Review owner is the release engineering reviewer. Source is `review/administration-boundaries` at `b63c2b74adadd3ac6753eb61140e255e94e4c549`. This is an engineering inventory for qualified legal review. It changes no license and authorizes no distribution.

## First-party record

The [MIT notice](../../LICENSE) identifies Paul Skeffington, copyright 2026. The initial commit `c9c631ca2d8381277fc15c819268a9a6006a57de` contains the same license. The [README](../../README.md#license) describes the base program and documentation as MIT. Retain the complete notice, including the disclaimer, with copies or substantial portions. Account for already distributed MIT copies separately from any prospective terms. Do not represent a later choice as withdrawing prior grants.

| Material | Evidence and remaining ownership question |
|---|---|
| Capture, inference, gating, persistence and radio adapters | Root Python modules and shell launchers carry the repository-level declaration. Confirm authorship, employer rights, copied snippets and any assignment records. |
| Configuration, packaging and validation | Service files, scripts, CI, tests, benchmark and evaluation code are in the source tree. Check borrowed templates, fixture origins and contributor grants. |
| Documentation and evidence | Markdown, examples and generated measurements are tracked. Confirm permission for extracts and data publication independently of rights to code. |
| Identity and future assets | The name appears in text. No grant of third-party brand rights is inferred. Record creators and permissions before adding marks, fonts or visual assets. |

At the baseline, `git ls-tree -r --name-only HEAD` identified 52 files. `git shortlog -sn HEAD` showed 24 commits under one author name. `git log --oneline -- LICENSE` showed only the initial commit. `git diff c9c631c HEAD -- LICENSE` was empty. Git attribution alone cannot establish chain of title or authority to relicense. Check external contribution records and contracts with the owner.

## Distribution matrix

| Proposed form | Scope to verify | Evidence required before approval |
|---|---|---|
| Git source or source archive | Base files, examples, dependency references and optional client imports. Separately classify any vendored files or accompanying wheelhouse. | Preserve MIT text. Compare archive contents to the reviewed tree. Resolve radio combination analysis even when installation is deferred. Include applicable third-party texts and source notices. |
| Container or appliance image | Every distributed layer, base OS, runtimes, native libraries, FFmpeg configuration, Python packages and any embedded data or firmware | Inventory by immutable digest. Collect exact licenses, attributions, build recipes, patches and required source delivery. Exclude unapproved weights, datasets, private settings and nonredistributable builds. Review each variant independently. |
| Frozen executable, binary installer or offline bundle | Embedded interpreter, freezer and bootloader terms, native linkage, bundled wheels, certificates and optional client | Inspect extracted payload and linkage. Verify applicable relinking, source, installation information and notice requirements. Test access to corresponding source for that exact build. |

The [component inventory](THIRD_PARTY_NOTICES.md) describes external dependencies. No container, binary installer or wheelhouse was present in the reviewed tree. A source inventory cannot certify an unbuilt artifact.

## Radio boundary and counsel referral

The optional GPL-3.0-only Meshtastic client is imported in the Python process by `monitor.py` and the legacy `rotor.py` path. Dry-run defaults and operator installation do not settle the legal relationship. Give qualified counsel the actual imports, shared objects and data structures, API dependencies, control flow, installer behavior, recipient workflow, modifications and packaging manifest. For any proposed separate process or service, include the protocol, semantics, coupling, independent utility and distribution arrangement. No process, socket, LAN, plugin or container boundary establishes independent works by itself.

Assess [GPLv3 sections 0–6](https://www.gnu.org/licenses/gpl-3.0.en.html) and the FSF's [aggregation guidance](https://www.gnu.org/licenses/gpl-faq.en.html#MereAggregation) for each variant and jurisdiction. Distinguish private operation, conveyance of separate works and conveyance of a covered combination. If the combined work is covered, review GPL terms for the whole, preservation of existing notices, changes and dates, corresponding source including build scripts, permissible delivery method and any required User Product installation information. Do not promise MIT-only distribution of that combination. Obtain a written disposition or exclude the affected integration from the proposed artifact and reassess.

## Decision register

| ID | Status | Accountable reviewer and closure evidence |
|---|---|---|
| L01 | Recorded | Maintainer preserves historical MIT notice and initial commit. No amendment proposed here. |
| L02 | Open | Owner and counsel verify contributor rights and any proposed future licensing scope in writing. |
| L03 | Open | Qualified counsel records GPL analysis per radio variant and packaging method, including any proposed boundary change. |
| L04 | Open | Release engineer reconciles final artifact hashes, SBOM, licenses, notices, source delivery and native build flags against actual shipped files. |
| L05 | Open | Model and data stewards supply exact revisions, provenance, redistribution rights, consent and use restrictions. Exclude unapproved inputs. |
| L06 | Open | Owner obtains brand and artwork clearance and records separate human authorization for each proposed distribution after applicable decisions close. |

Record decision date, named approver, artifact digest, jurisdiction, conditions and evidence reference when closing an entry. Reopen affected decisions on changes to components, packaging, recipients or use.
