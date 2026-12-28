# Codex assignment for M6 and M6a

Implement a versioned station observation contract and an OEM audio ingest interface in parallel. Demonstrate that both paths produce equivalent observations from identical generated input without changing standalone behavior. This assignment defines pending gates. It grants no release or deployment approval.

Read [AGENTS.md](../AGENTS.md), [README](../README.md), [roadmap](../ROADMAP.md), [security](../SECURITY.md), [architecture](architecture.md) and [network protocol](unified-mesh.md). Design baseline is commit `ec70a0bfd2b8d10d9d3fb3878d8c59a2a5e98890`. Inspect the actual checkout before editing. In that baseline, `monitor.py` stamps UTC after dequeue and measures age from the completed read. Neither value establishes acoustic capture time.

## G0 · Integrator freezes the interface

1. Record clean base SHA, environment, dependency versions, affected paths and baseline checks below. Preserve unrelated edits in place. Compare intervening changes with the design baseline and resolve interface conflicts before branching.
2. Commit a public v1 window descriptor and generated golden vectors under `contracts/windows/v1/`. Define opaque source and session handles, clip sequence, first sample index, sample count, rate, discontinuity, clock domain, capture interval, qualification state and error bound. Specify units, half-open intervals, rounding, unknowns and version rejection. Keep PCM separate from metadata. Include expected outputs and rejection reasons.
3. Agree on one native profile, mono signed 16-bit little-endian PCM at 16 kHz. Freeze any additional conversion tolerances and target resource budgets before scoring. Assign separate implementers and an independent reviewer. Record contract revision and fixture hashes in each workstream.

4. Freeze the [multi-detector and notification cases](detectors-and-alerts.md). Keep the PCM interface independent of class. Supply synthetic labels for a transient spanning a boundary, a repeating alarm, simultaneous classes and unknown input. Define private routing expectations separately from export fixtures. No new live detectors or notification transports in M6/M6a.

**Exit** — Both owners reproduce the same fixture hashes and agree on expected results for valid, malformed, gap, restart and clock-step cases. Fork A and B from this checkpoint into separate worktrees. Run both concurrently without waiting for the other implementation. Only the integrator changes shared vectors, shared documentation, CI or integration tests. A contract revision requires both lanes to rerun affected gates.

## Lane A · M6 station events

Capture maintainer owns `contracts/observations/v1/`, `observations.py`, focused monitor integration and `tests/test_observations.py`.

| Gate | Implementation and acceptance |
|---|---|
| A1 Schema | Implement a closed versioned schema, serializer and validator using the observation fields in the network protocol. Define nullable timing and explicit eligibility reasons. Round-trip every valid fixture. Reject unsupported versions, extra fields, invalid ranges, reversed intervals and nonfinite values. Reject audio, transcripts, credentials and coordinates. |
| A2 Identity and timing | Use a fresh session per start and increasing event sequence within it. Retries retain the same identity. Span the contributing samples for each decision, including both qualifying windows for the legacy drone gate. Assign distinct event sequences to simultaneous classes. Repeated starts must never reuse an event key. Inject a skipped window, expired calibration, unknown bound and clock step separately. None may yield an eligible observation until continuity and timing qualification are restored. Keep unqualified diagnostics local. |
| A3 Monitor parity | Connect an optional in-memory observation sink after the existing advisory decision. Default off. Compare off, enabled, full and failing sinks with deterministic labels and time. Require identical local decisions, cooldown, rearm and fixed radio text. Bound buffering, count losses and keep capture independent of the consumer. No network transport. |

## Lane B · M6a ingest

SDK maintainer owns the public reference adapter under `reference/ingest/`, generated conformance tests in `tests/test_ingest.py` and a minimal host example. Keep the reference independent of Lane A code. Implement the production OEM SDK and vendor bindings only in an authorized private checkout against the same contract. Never copy private source, binaries, device profiles or internal manifests here. If access is unavailable, finish public work and report private verification BLOCKED. For M6a closure, run identical frozen vectors against the separately versioned package without fleet enrollment. Verify the public build has no private dependencies or credentials. Keep nationwide backend implementation separate and out of scope.

| Gate | Implementation and acceptance |
|---|---|
| B1 Lifecycle | Implement open, push, discontinuity and close per architecture. Reject unsupported versions, malformed lengths and invalid profiles. Mutate borrowed input immediately after push and verify retained samples are unchanged. Repeated close and reopen must leave no callbacks, buffered samples or prior session state. |
| B2 PCM parity | Replay generated silence, impulses and ramps in single-sample, irregular and multi-window chunks. Every complete native window must match the independent oracle byte for byte at 48,000 samples and 96,000 bytes. No partial output on close. Check index continuity and conversion delay for every additional supported profile. |
| B3 Isolation and load | Interleave two sources, reset one and stall the consumer. Require zero sample mixing, at most one pending window per source, newest retained, exact loss counts and a visible gap. Report peak memory, CPU and push p99 against G0 budgets. Block target acceptance where measurements are missing. |

## G1 · Independent lane review

Review A1–A3 and B1–B3 separately against the frozen fixtures. Require passing public checks and focused commits before integrating each lane. A failing lane does not stop independent work on the other. Keep private results in the private project. Report only approved compatibility status here.

## G2 · Combined replay

After both public reviews pass, the integrator combines the commits in a clean worktree and owns `tests/test_ingest_observations.py`. Use an independent oracle, injected clocks, stub labels and dry-run radio. Feed identical streams through the Linux reference path and the host example. Supply identical synthetic timing descriptors for parity tests. Also exercise the actual unknown-time fallback. Compare per-class identities, spans and eligibility using stub decisions on both paths. Require zero household exports and reject injected recipient or priority fields.

* Two consecutive positive windows produce one local advisory and, with qualified timing, one eligible six-second observation. Sustained positives produce no duplicate. Compare all deterministic fields and verify generated identities separately.
* Split positives with a gap or restart. Require zero cross-boundary confirmations. Invalidate timing without interrupting local operation and require zero eligible exports. Never substitute processing time for capture time.
* Replay overload and sink failure. Require baseline-equivalent local decisions for the same retained windows, reconciled loss counts and no sensitive fields in serialized output or logs.

## G3 · Verification and handoff

From the repository root run the baseline checks before and after changes. Run the focused suite after integration. Check each new module individually in its lane.

```bash
python -m unittest discover -v
git ls-files -z '*.sh' | xargs -0 -n1 bash -n
git diff --check
git diff --cached --check
```

```bash
python -m unittest -v tests.test_observations tests.test_ingest tests.test_ingest_observations
```

Run whitespace checks against the recorded base SHA as well. Investigate every failure. The design baseline showed a TLS context assertion failure under one interpreter and three optional radio skips. Reproduce differences before attributing them to the environment. Never weaken TLS or remove tests to pass a gate.

Return focused commit SHAs, changed paths, commands, exit codes, measured results, limitations and reviewer decisions. Place sanitized evidence in `docs/evidence/m6-m6a.md` with one row per gate, owner, fixture revision and PASS, FAIL, BLOCKED or NOT RUN. Identify test doubles, simulated clocks and untested hardware. Require all applicable checks passing and independent sign-off for closure. Record M6, M6a reference and private SDK status separately. Public parity alone cannot qualify an OEM device. Hand off to M6b for physical timing and M7 for authenticated collection only when their roadmap dependencies are met.

Thank you, Codex.
