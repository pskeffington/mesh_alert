# Unified mesh network

Design proposal · [Roadmap M6–M14](../ROADMAP.md#unified-mesh-network)

A site could contribute observations from an existing microphone exposed through ALSA or PulseAudio. A camera or doorbell needs a compatible, authorized audio input first. Two feeds derived from the same microphone count as one source.

## Station and collector responsibilities

1. The station runs the existing advisory gate. An optional exporter copies eligible advisory metadata into a bounded queue without blocking capture. Expire stale events and expose drop counts. Keep export disabled by default.
2. An operator-managed collector authenticates each station over mutually authenticated TLS on the private network. Bind credentials to registered station and source IDs. Reject mismatches. Keep the private site registry separate from event records.
3. The collector groups eligible observations and presents the contributing stations, event intervals and timing quality for human review. Never feed a grouped advisory back into the input stream. A radio relay supplies no additional evidence.

The collector accepts no audio, transcripts, credentials in event bodies or precise coordinates. Existing private-LAN inference still transfers WAV clips to the chosen model host. Restrict access to the event history and set a retention limit before enabling export. Follow the [security guidance](../SECURITY.md).

## Proposed observation fields

| Fields | Meaning |
|---|---|
| `version`, `station_id`, `source_id` | Schema revision, registered station and physical input |
| `session_id`, `sequence` | Fresh ID per monitor start and increasing event number. Deduplicate by station, session and sequence. |
| `capture_start_utc`, `capture_end_utc` | UTC interval spanning the qualifying clips |
| `clock_state`, `timing_error_ms` | Synchronization status and conservative capture error bound, unknown if unmeasured |
| `label`, `model_revision`, `skipped` | One allowlisted event class, classifier provenance and missing clip count |
| `detector_id`, `detector_revision`, `policy_revision` | Registered detector, implementation version and eligibility policy. No recipient lists or urgency instructions. |

The collector stamps receipt separately. The current monitor sets `utc` after taking a clip from the queue and before calling the classifier. Its monotonic age measures elapsed time since the clip was read. Neither establishes when sound reached the microphone.

## Class and audience isolation

Apply the [notification policy](detectors-and-alerts.md) before export and independently on receipt. Only explicitly enabled outdoor classes with a valid policy may leave the site. Reject household, unknown, expired or revoked records. Never use sender-selected recipients or priorities. Assign separate sequence numbers to simultaneous classes. Retries retain the original key.

Partition correlation by tenant, authorized area and exact class under compatible detector policies. Require class-specific timing and distance budgets before applying the pair test below. Count each physical microphone once per incident. A drone and an impact cannot corroborate each other. Corroboration permits review and scoped delivery only. It cannot establish causality or increase urgency.

### Resident response boundary

A [homeowner assessment](detectors-and-alerts.md#homeowner-verification-and-reporting) is never a sensor observation. Reject injected acknowledgment, resident identity, assessment or call-status fields. Replay two residents responding to one source and require zero corroborated pairs. Replay opposite assessments after a valid pair and require unchanged membership, priority and delivery to other eligible residents. A transport receipt indicates delivery only.

## Timing and corroboration

Chrony can discipline the host clock. Measure device buffering and pipeline delay separately with a shared reference signal. Repeat under load and after restarts. Include clock error, device delay uncertainty and drift in the bound. Invalidate timing after a clock step until it is qualified again.

Before testing, declare the maximum timing error, event age and allowed sound travel time for each site pair. Exclude observations with missing bounds, excessive error, stale timestamps, gaps or unsynchronized clocks. Keep those diagnostics visible locally.

For two distinct registered stations with independent sources, compare the gap between capture intervals (zero for overlap) with the pair's travel allowance plus both error bounds. At or below that limit, mark the pair as a **corroborated advisory**. Do not infer a common aircraft, bearing or position. Require direct pairwise agreement before adding another station to a group.

## Acceptance protocol

Replay generated fixtures with dry-run radio settings. Check both the number of groups and their member IDs.

| Input | Expected outcome |
|---|---|
| Two independent eligible stations exactly at the limit, delivered in reverse order | One corroborated pair |
| Same pair one millisecond beyond the limit | No pair |
| Simultaneous drone and impact, or two detectors on one microphone | No independent pair |
| Household alarm, revoked consent or forged recipient fields | Reject at collection, zero downstream deliveries |
| Qualified outdoor pair and one unsubscribed neighbor | One notice per eligible subscriber on the selected channel, none to the unsubscribed neighbor |
| Retry after collector restart, repeated radio message or duplicate microphone feed | No additional independent vote |
| Clock step, unknown error, expired event or missing clip in the qualifying sequence | No corroboration from that observation |
| A matches B and B matches C, but A misses C | No three-station group |
| Collector offline through queue overflow | Same local decisions as export disabled, bounded queue and visible losses |

For field evaluation, freeze thresholds before scoring. Compare event recall, false advisories per monitored hour, time to first advisory and missing coverage against each station alone. Report station availability and shared interference. Keep recordings and identifying site details outside Git.

## Nationwide synchronization

Synchronization means comparable capture intervals with measured uncertainty and consistent eligibility rules across participating fleets. Each host maintains its own clock. The national service neither sets microphone clocks nor aligns raw waveforms.

* **Device or gateway.** Map the first and last sample boundaries to UTC using a qualified clock mapping. Record timing profile, calibration age and policy revision alongside the proposed observation fields. Reject expired mappings. Keep samples and detailed calibration traces local.
* **Regional collection.** Place the private collector behind an OEM-managed gateway. Bind tenant and region to authenticated enrollment. Use a stable physical-source mapping across adapters, sessions and failover. Assign each eligible neighborhood to one authoritative collector, including at administrative borders. Exclude unregistered pairs. No cross-tenant grouping. During uncertain ownership, suspend grouping and count lost coverage.
* **National coordination.** Distribute versioned, authenticated timing limits, schema compatibility rules and expiry times to regions. Validate revisions before activation. Log acknowledgments and support authorized rollback. Aggregate coarse regional counts of enrolled, reporting and timing-qualified sources, eligible source-hours, advisory groups, drops and policy versions. Suppress sparse cells under a predeclared minimum cohort size. Keep source identifiers, pair membership and event histories regional. Never combine distant reports simply because their UTC intervals overlap.

The proposed inter-region link carries policy and aggregates only. Keep the monitor and inference server off the public network. During disconnection, use the last valid policy until expiry, then suspend network qualification. Continue local decisions. Replace aggregate snapshots by tenant, region and time bucket using increasing revisions so retries cannot inflate totals. A missing snapshot means unknown coverage.

Require explicit enrollment before export. On withdrawal stop export, purge pending records, revoke enrollment and reject delayed retries. Apply documented deletion deadlines to regional history and backups. Test withdrawal while disconnected and again on reconnect before replay. Reject unknown fields and incompatible schema versions. Verify that logs and error paths contain no audio or private registry data.

## Fleet load protocol

Before each run freeze the topology, software versions, seeds, reporting cadence, event mix, payload sizes, queue limits, freshness window, latency and recovery budgets, loss ceiling and resource limits. Missing budgets block acceptance. Use staggered traffic from every simulated source for one hour at the declared steady rate, then five minutes at twice that rate. Record offered and sustained throughput, p50/p95/p99 receipt latency, queue high-water marks, CPU, memory, bandwidth and recovery time. Report simulated cost projections separately from measured spend.

At each scale repeat the preceding fault cases. Inject retries and reorderings, restart collectors, isolate a region, force failover, expire a policy and restore an approved revision. Include simultaneous unrelated events in distant regions and duplicated feeds across gateways. Compare membership and aggregate totals to an independently generated expected ledger.

Require zero unauthorized records accepted, duplicate votes, distant groups, expired-policy votes or raw audio exports. Reconcile unique generated IDs to accepted, rejected, expired or dropped outcomes after drain. Account for duplicate attempts separately. Require no unexplained loss, all frozen budgets met and unchanged local decisions during outages.

For M9 and M14 predeclare minimum recall, maximum false advisories per monitored hour, latency, missing coverage and the required improvement over local operation. Score paired held-out sessions by device family and region with uncertainty intervals clustered by independent site or session. Report exclusions and insufficient samples. Do not claim improvement if the interval fails the declared margin.
