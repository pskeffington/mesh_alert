# Home security detectors and notification policy

Proposed design for [M6–M14](../ROADMAP.md). The current station only issues drone advisories. The following examples describe acceptance targets.

## Who needs to know?

Choose the smallest authorized audience that can use the information. Scope limits recipients. Urgency controls interruption. Confidence describes evidence. None implies either of the others.

| Scope | Eligible recipients | Boundary |
|---|---|---|
| Personal | Designated device owner | Default for enabled detectors. No forwarding. |
| Household or site | Explicitly enrolled occupants or site operators | Private to one property. Each recipient selects relevant classes and channels. |
| Local neighborhood | Opted-in subscribers in the affected area | Only approved outdoor classes after independent corroboration. Show coarse area and time, never a home address or source ID. |
| Regional | Authorized regional operators | Aggregate operational trends and service health only. No household notifications or individual incident feed to operators. |
| Nationwide | Authorized service operators | Cohort-suppressed regional coverage and reliability summaries only. No incident notifications. |

## How quickly?

| Priority | Delivery behavior | Example |
|---|---|---|
| P0 · Record only | Local counter, no push or audio retention | Unknown sound or below-threshold result |
| P1 · Routine | Optional digest respecting quiet hours | Expected vehicle activity |
| P2 · Prompt | One timely notice on the selected channel, respect quiet hours | Possible glass break or road impact |
| P3 · Urgent | Immediate local visual and accessible text alert with optional vibration or sound. Quiet-hour interruption requires explicit consent. | Recognized smoke or CO alarm pattern |

Do not wait for network confirmation to show a qualifying private alert. Audible alarm recognition is supplementary. It cannot establish smoke or gas presence or replace certified alarms. Never automate dispatch, door unlocking or emergency escalation.

## Detector defaults and limits

All new detectors start disabled. Enabling one initially selects personal delivery. Additional recipients require consent. Export is a separate opt-in per source and class.

| Candidate class | Initial priority | Widest permitted audience | Decision evidence |
|---|---|---|---|
| Glass break | P2 | Household | Short transient with supporting acoustic features. Test dishes, keys and television. |
| Smoke alarm tone or CO alarm tone | P3 | Household | Separate cadence checks over contiguous samples. Ambiguous patterns cannot identify a hazard. |
| Vehicle activity | P1 | Household | Sustained engine activity. Exclude it from collision votes. |
| Possible road collision | P2 | Local neighborhood | Impact with supporting road context. A solitary bang is insufficient. |
| Drone | P2 | Local neighborhood | Preserve the current two-window gate and existing opt-in radio behavior on the legacy path. |
| Unknown | P0 | Personal | Abstain. No notice, export or vote. |

## Example · A vehicle strikes a utility pole

A doorbell detects a short impact following a skid. If the qualified detector passes its local threshold, show “Possible collision nearby. Please verify.” A single source cannot establish a vehicle, pole strike, injury or downed wire. A resident may review existing camera footage independently. Mesh-Alert does not need the footage.

With outdoor sharing enabled, a second independent microphone reporting a compatible event within the qualified timing and distance limits can support one P2 neighborhood notice. Two models on the same doorbell count once. No second source means no neighborhood notice. Neither corroboration nor a user acknowledgment identifies the object struck. No utility or emergency service receives an automatic report.

Test against slamming doors, bins, thunder, construction, fireworks, playback and ordinary passing traffic. Score collision recognition separately from generic impact detection. Use independently verified incident labels. Keep inconclusive cases visible in the evaluation report.

## Routing and replay

1. Validate the class, detector revision, evidence state and active policy. Unknown versions or invalid inputs cannot notify or export. Select eligible recipients by intersecting class limits, source consent, role, area and current subscriptions. Never fall back to a broader audience.
2. Resolve urgency independently within the class limit. Apply quiet hours, channel preferences and expiry. Keep P3 capacity independent of routine traffic. Never promote priority because of model confidence, retries, silence or elapsed time.
3. Deduplicate per incident, class, recipient and channel across retries and restarts. Bound repeat reminders by policy. Acknowledgment stops reminders for that recipient only. Preserve distinct simultaneous hazards.
4. Recheck authorization and expiry before delivery and replay. On withdrawal discard affected pending messages. On collector failure continue local processing. Never replay expired alerts or send household events over mesh radio.
5. Use fixed templates. Keep contact details, subscription lists, acknowledgment state, household classifications and routing decisions outside exported observations. Count suppression reasons locally without audio, transcripts or identifying content.

## Homeowner verification and reporting

The homeowner is the voluntary human verifier and potential reporting party. Participation is off by default. Obtain explicit consent for nearby incident prompts separately from enabling a detector, exporting sensor data or receiving routine updates. Explain the area, classes, channels and how to withdraw. A resident can receive an authorized notice without contributing microphone data.

For a qualifying P2 neighborhood advisory, use plain text accessible without sound. For example:

> **Possible collision nearby · 2 independent sensors · 12 seconds ago**
>
> If safe, review from where you are. Do not approach the scene. You can call emergency services directly at any time. Mesh-Alert has not contacted them.

Show only supported facts, coarse area and freshness. The example values are illustrative. Keep an independent call option available without requiring acknowledgment, a second witness, proof or an assessment. The neighborhood quorum governs notice delivery only. It never governs a person's ability to call.

| Resident action | Effect |
|---|---|
| Acknowledge | Stop this recipient's reminders for this incident only. |
| I observed an incident | Record an optional personal observation. Do not certify the cause, severity or dispatch status. |
| Unable to verify | Leave the incident unresolved. Never ask the resident to investigate outdoors. |
| Possible false alert | Record a disagreement locally. Do not cancel another person's alert or assign a training label. |
| Open phone dialer | Only an explicit user gesture may open a supported dialer. The resident initiates the call separately and describes personal observations and uncertainty. Never attach sensor data or pre-recorded speech. |

Keep acknowledgment and assessment independent. No action, including opening or closing the dialer, means a call connected. Never show “reported,” “help is coming” or a count of other residents responding. No response, conflicting responses or timeout must never trigger escalation, automatic calling or reassignment.

Key local state by incident and authorized recipient. Make repeated actions idempotent. Expire prompts and delete temporary assessment state at the declared retention limit. On withdrawal cancel queued prompts and clear that resident's temporary state. Reject stale actions on replay. Keep calling available independently if the app, dialer handoff or network fails. Use only simulated call controls in evaluation, prominently labeled **Exercise — no emergency call will be placed**.

## Qualification protocol

Before M6e, freeze the detector revisions, profile-specific minimum precision and recall, maximum false notices per device-day, p95 end-to-end delay, minimum receipt fraction by outage scenario, resource limits, minimum independent sample counts and uncertainty criteria. Separate tuning and evaluation by site and recording session. Store only generated fixtures and sanitized results here.

- Replay clipped transients, echoes, occlusion, wind, overlapping alarms, playback, clock drift and missing windows. Test alarm cadence across window boundaries. Compare each detector alone and together. Report confusion counts, abstentions, missed coverage, calibration and uncertainty by class and device. A shared playback can trigger multiple microphones. Timing agreement alone does not prove a collision.
- Inject power loss during capture, inference, queueing and delivery. Interrupt the doorbell, router and inference host separately and together. Compare mains-only operation with any available backup power or alternate transport. Record impact, local decision, send, receiver acknowledgment and cutoff times with uncertainty. Count missing receipts as undelivered. Report late arrivals separately. A queued message is not a receipt.
- At M7–M8 test authenticated source binding, invalid signatures on signed telemetry, stale clocks, duplicate IDs, forged classes, expired events and bursts above frozen rate limits. Require zero unauthorized votes or notifications. Keep bounded, access-controlled decision logs with a declared deletion schedule. Verify buffer expiry and consent withdrawal.

## Emergency review is a separate decision

The homeowner may report an incident independently of this future agency path. No sensor quorum or agency integration is a prerequisite for a personal call. Agency review is neither a higher geographic scope nor an automatic P3 destination. At M9 use only an isolated test receiver with no dispatch connection. Obtain participant consent and document access, retention, deletion, incident review and stop criteria before enrollment. Keep alarm tones private. For outdoor crash candidates require independent sources, compatible timing, signed metadata, replay protection, rate caps and an audit trail. Compare shadow receipts against independently verified incidents and available first-report times. Report false referrals per monitored day, misses and delays including outages. Do not infer patient outcomes.

No milestone authorizes a live 911 call or EMS dispatch. A future public safety answering point (PSAP) integration requires separate agency approval, an agreed intake channel, human review, operating limits and a tested shutdown procedure. Fail closed if any prerequisite is absent.
