# Localization validation

Source reviewed: `ca26f2690f282be369b3e81504c2557b0758248a` (observation-contract review branch).
Scope: static local English, Hebrew and Ukrainian presentation of saved JSONL; no changes to the operational monitor.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_localization -v` | 7 passed |
| `python3 -m unittest discover -v` | 49 total: 45 passed, 3 skipped (optional radio client absent), 1 failed |
| `python3 contracts/check_observation.py` | 22 passed |
| Shell syntax and `git diff --check` | Passed |

The regression failure is the previously recorded baseline failure in
`tests.test_lan.LANTests.test_https_verified_context_and_fixed_destination`:
the mocked trust context expected an empty CA store but contained one preloaded
root on this host. No TLS code or test was changed. See the prior
[observation contract receipt](observation-contract.md).

Synthetic inputs only. The locale selector, fixed terminology catalog, UTF-8
serialization, right-to-left metadata for Hebrew, enum and invalid-input tests
passed. Native speaker review, target client rendering, live model operation,
actual radio delivery and deployment are not established. No message was
broadcast and no network or hardware was used by the formatter.
