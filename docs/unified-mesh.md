# Unified mesh network

Design proposal · [Roadmap M6–M9](../ROADMAP.md#unified-mesh-network)

A site can contribute observations from an existing microphone exposed through ALSA or PulseAudio. A camera or doorbell needs a compatible, authorized audio input first. Two feeds derived from the same microphone count as one source.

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
| `label`, `model_revision`, `skipped` | Advisory class, classifier provenance and missing clip count |

The collector stamps receipt separately. The current monitor sets `utc` after taking a clip from the queue and before calling the classifier. Its monotonic age measures elapsed time since the clip was read. Neither establishes when sound reached the microphone.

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
| Retry after collector restart, repeated radio message or duplicate microphone feed | No additional independent vote |
| Clock step, unknown error, expired event or missing clip in the qualifying sequence | No corroboration from that observation |
| A matches B and B matches C, but A misses C | No three-station group |
| Collector offline through queue overflow | Same local decisions as export disabled, bounded queue and visible losses |

For field evaluation, freeze thresholds before scoring. Compare event recall, false advisories per monitored hour, time to first advisory and missing coverage against each station alone. Report station availability and shared interference. Keep recordings and identifying site details outside Git.
