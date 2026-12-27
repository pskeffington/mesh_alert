# Classification, advisory and direction observation contract (proposal 1)

**Status:** proposed local interface, source-reviewed against `d66449bc8e05a21032dbc725974ae86335efb5ea`. No runtime, field, live model, or radio acceptance is implied. See [observation schema](../contracts/observation.v1.schema.json).

## Responsibilities and trust boundaries

The capture host owns audio, clip identity, monotonic age, state and the existing advisory gate. The local audio-capable model is a classifier, not an authority: its only accepted output is a label. The operator is the decision-maker. Radio transport carries advisory text only. Do not route an advisory to automated response, targeting, tracking, or navigation. No model prose, audio, personal data, station coordinates, or inferred target location is transmitted.

## 1. Classifier contract

Current capture is three seconds, mono PCM16 at 16 kHz, exactly 96,000 bytes. Keep clip identity, gap, processing age and model/provider revision in local telemetry. A local audio-capable Qwen endpoint must pass the existing transport preflight before use. Text-only models cannot classify a recording simply because they accept a chat request. Model output remains one lowercase label from the existing vocabulary, not JSON, a numeric probability, a bearing or a command.

| Label | Interpretation |
|---|---|
| drone | Model reports a possible drone-like sound; not identification or confirmed presence. |
| aircraft | Other aircraft-like sound. |
| vehicle | Ground-vehicle-like sound. |
| machinery | Machinery-like sound. |
| ambient | Other environmental sound. |
| unknown | Valid abstention when uncertain, overlapping sounds or unclear audio. |

Separate availability from semantics: `classified` has one of the six labels; `unavailable` and `stale` have null label in the proposed local schema. Existing monitor log uses unavailable/stale in its label field; an adapter must map without changing gate behavior. Unknown is not proof of absence. Malformed/ambiguous/truncated/refused/tool-call responses are unavailable and never treated as evidence. Do not manufacture a calibrated probability from the model's confidence language.

Keep the current gate as implemented, including consecutive fresh decisions, gap interruption, latch/cooldown persistence and rearm semantics. Do not change the gate or optimize detection thresholds as part of this contract. Evaluation remains separate: preserve independently held-out, authorized sessions; report class confusion, abstention/unavailable coverage, false advisories and limitations. A synthetic fixture cannot validate real-world accuracy.

## 2. Alert message: existing compatibility contract

Preserve the existing fixed, ASCII advisory text exactly:

```text
A01 POSSIBLE DRONE audio 2026-01-01T12:00:00+00:00 VERIFY
```

The station shown is fictional. Source: `monitor.py`, `run()`. The timestamp is the monitor's UTC processing timestamp, not an independently measured event-onset time; `VERIFY` requests human review. Existing radio submissions are not confirmations of reception. Distinguish none, dry-run, submitted, failed and independently observed receiver receipt; no backlog or replay. Keep dry-run default and private radio approval conditions from SECURITY.md. The proposed local schema is not the radio wire format. Do not add directions, coordinates, raw audio, model text or target identifiers to the radio message.

## 3. Bearing/direction evidence

**Current mono input cannot establish direction or bearing.** A scalar recording and a class label do not contain a verified source direction. Neither Qwen's language output nor a station's orientation can establish an observed sound direction. Do not supply an angle, heading, distance, position or direction of travel from those inputs.

For local environmental review only, the typed `direction_observation` record supports two states:

- `unknown` with a reason (`mono_capture`, `no_observation`, `ambiguous`, `stale`, `unavailable`). Default and required state for unattended mono monitoring.
- `operator_reported` qualitative station-relative sector (front/right/rear/left), source human, explicit observation timestamp, entered only by an authorized person as a local note about ambient sound. It does not establish a source's bearing, location or motion. Keep it separate from model decisions and radio transmission. Do not infer direction from the classifier or infer one event's direction from another.

Any future quantitative environmental direction sensor requires its own independent measurement, calibration and permission review. Direction of arrival and direction of travel are distinct; neither is established here. No localization, triangulation, trajectory, automatic target designation, or location fusion is included. An absent, contradictory or stale observation remains unknown. The alert remains an unconfirmed human-review advisory regardless of any local directional note.

## 4. Integration and acceptance

1. Add a versioned adapter at the local logging boundary rather than modifying the validated classifier, gate, or radio interface. Preserve existing logs for compatibility. Normalize the existing UTC offset timestamp to `Z`; store age from the monotonic clock. Never rename processing time to capture onset.
2. Validate every local record: exact keys, enum membership, strictly typed values, UTC format, and status/label consistency. Enforce runtime semantics that JSON Schema cannot express (freshness from monotonic age, session/gap provenance, authorized operator entry and latch consistency).
3. Offline contract tests: valid classified/unknown, unavailable/stale with null labels, invalid label/prose, invalid station, unexpected fields, incorrect status/label pair, nonhuman direction, numeric bearing/coordinates, and radio status on unavailable/stale classification. All rejected inputs fail closed. Verify the adapter cannot change the gate or fixed message and never causes live radio activity. Compare existing regression outputs unchanged.
4. Preserve unit tests, shell syntax and `git diff --check` as acceptance gates. Tests with synthetic input establish contract behavior, not field performance. On-device/model/radio qualification requires separate operator approval and remains pending.

**Non-goals:** runtime or hardware changes, field accuracy claims, automated directional estimation of aircraft, automated actions, and new broadcast formats. No private settings or recordings belong in Git.

### Offline schema check

In an isolated development environment with Python and the optional `jsonschema` validator installed, run `python3 contracts/check_observation.py`. This checks the schema itself and 22 synthetic positive/negative cases, with explicit UTC calendar validation; it does not import the monitor or open a connection. See [the validation receipt](evidence/observation-contract.md). The checker is not an operational dependency.
