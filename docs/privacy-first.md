# Privacy-first production engineering decision (ADR-P01)

**Status:** Accepted design requirement; implementation and release qualification pending.

## Decision

Mesh-Alert is a voluntary civilian safety product. Local functionality is independent of network enrollment. Privacy protections are required engineering controls, not optional marketing features. A property owner's permission is necessary for device enrollment but does not authorize capture or use of other people's personal information. Only approved environmental sound processing on authorized devices is in scope. No covert listening, speech transcription, voice identification, person tracking, public incident maps, military intelligence sharing or automated emergency dispatch.

The MIT standalone station and public contracts remain independently available. The planned OEM SDK, client application and managed services must conform to the same privacy requirements without introducing a mandatory network dependency.

## Consent and data lifecycle

| Control | Required behavior |
|---|---|
| P01 Local use | Before enabling a microphone, provide an understandable notice and obtain the required permissions. Default new detectors and external sharing off. Process environmental sounds locally or on an explicitly authorized private inference host; do not retain or upload raw audio by default. Minimize transient buffers and clear them when processing ends. |
| P02 Community notices | Separate voluntary enrollment for receiving civilian notices. Receiving notices must not require microphone contribution. Allow consent per class and channel; declining or withdrawing from community participation must not disable standalone functionality. |
| P03 Data contribution | Separate affirmative choice for eligible, minimized non-identifying civilian event metadata; clearly explain purpose, recipients and retention. Reject data outside the approved schema or consent scope. No identity, private household classifications, speech, precise location or raw audio in the shared dataset. |
| P04 Research use | Separate affirmative informed permission and lawful provenance for approved research and model-evaluation data; no implied permission from service enrollment. Do not treat acknowledgment, device ownership, silence or continued use as consent. Do not use household recordings for training or resale by default. A model label is not ground truth. |
| P05 Lifecycle and rights | Maintain a versioned consent receipt and accessible control surface. Withdrawal ends future collection and sharing for that purpose, cancels pending uploads and triggers applicable deletion obligations. Define and verify deletion across databases, caches, queues and protected backups; document legal retention exceptions. |
| P06 Security | Minimize fields and identifiers, enforce role and tenant boundaries, protect transport and stored data, limit logs, and document retention and incident response. Treat pseudonymous or indirectly identifiable metadata as personal data until a documented re-identification assessment establishes otherwise. |
| P07 Human authority | Resident actions are voluntary and private. An advisory never establishes a hazard, places a call, confirms that help is coming, or authorizes an automated response. Human users may independently call for help; test only with simulated endpoints. |

## Jurisdiction qualification

Before enabling production functionality in a country or region, the release owner and qualified local counsel must review current law and the actual data flow. Confirm applicable recording/interception and bystander rules, lawful bases, notice and consent, children's data, data subject rights, retention, data residency and international transfer requirements, regulator obligations, emergency restrictions and product liability. If a feature or jurisdiction is not approved, disable it by default; no automatic fallback to a less restrictive policy. Conflict-affected jurisdictions require a separate risk review before any launch. Do not interpret customer opt-in as blanket legal authorization.

Initial review references (not legal advice; verify applicability and current versions before release):

- United States: [Massachusetts General Laws c. 272 §99](https://malegislature.gov/Laws/GeneralLaws/Partiv/Titlei/Chapter272/Section99) illustrates the importance of state-specific restrictions on secret interception. [FTC guidance on Ring and Alexa](https://www.ftc.gov/business-guidance/blog/2023/06/hey-alexa-what-are-you-doing-my-data) illustrates recording, access, purpose and deletion risk.
- Israel: [Privacy Protection Authority Amendment 13 guidance](https://www.gov.il/he/pages/tikun13_qa) and [consent guidance](https://www.gov.il/he/pages/consent-2026). Separate recording/interception review is required.
- Ukraine: [Law No. 2297-VI on Personal Data Protection](https://data.rada.gov.ua/ogd/zak/perv/text/d325478.htm). Confirm current recording, transfer and emergency restrictions with local counsel.
- European Union: [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/), in particular purpose limitation, minimization, lawful processing and conditions for consent (Articles 5-7).

## Phased acceptance and production release

Use generated fixtures, simulated identities and fake recipients. No real household data, alerts or emergency calls in CI. The following are additional gates; they do not establish detector accuracy or authorize deployment.

| Gate | Acceptance evidence | Accountable owner |
|---|---|---|
| PRV-01 (contract freeze) | Data inventory, field purpose, classification, consent matrix, retention schedule and documented prohibited fields; default-off behavior specified. | Integrator and privacy reviewer |
| PRV-02 (M6c/M6d) | Disabled, consented, withdrawn, expired and restarted fixture cases; zero unauthorized records or recipients and no broader scope on retry. Local functionality remains independent. | Policy owner; independent reviewer |
| PRV-03 (M6e/M6f) | Separate research consent and receipt enrollment tested independently; deletion, access, accessibility, simulated handoff and nonresponse exercised; no actual external contact. | Evaluation and client leads |
| PRV-04 (M13) | Independent OEM integration verifies storage, transport, logging, consent controls and rejection of unsupported configurations with a documented rollback. | Independent integrator |
| PRV-05 (M14) | Approved jurisdiction review, documented data flows and subprocessor/transfer review, privacy impact assessment, security audit, measured minimum-data behavior and verified withdrawal/deletion/recovery. Human release approval required. | Release owner and local counsel |

Record the source SHA, policy and schema version, environment, fixture IDs, commands, observed results, unresolved risks and independent reviewer decision. Report PASS, FAIL, BLOCKED or NOT RUN. Keep all evidence sanitized. Gate closure must not be inferred from docs, CI or simulations where separate live qualification is required. No production release with an incomplete mandatory privacy gate.
