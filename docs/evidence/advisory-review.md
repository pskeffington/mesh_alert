# Offline advisory review receipt

Owner Codex. Review branch `review/advisory-lifecycle`. The initial checkout was `review/private-intake-health` at 3f1ac45ebc70f61c99d42c6661430048fe33c4bf. The focused branch starts from the observation and localization work on `dot/observation-contract-v1` at 3c178289a6ab37a3c3c629233b74c84627ad91af. The private intake changes are outside this branch.

Tested clean source **f5ae233ffc92a14b087a830bb2a8caad35bf5d12**, Git tree 6f9684072d5c3cb09da01a07b69c5843c270d2e4. The follow-up commit adds this receipt only. No changes to monitor, advisory gate, radio payload, services, contract or original formatter.

Changed paths relative to the observation branch

* `review.py`, `review_store.py`, `review_view.py`
* `tests/fixtures/review.jsonl`, `tests/test_review.py`, `tests/test_review_store.py`
* `README.md`, `docs/advisory-review.md`, `docs/evidence/advisory-review.md`

## Test results

Linux, Python 3.14.10. Inputs were generated fixtures and temporary user homes. The decision tests used real local SQLite files. No real observations, credentials, recording sources or operational equipment were used. The review program uses the Python standard library. CI was explicitly skipped to avoid network and service integration testing.

| Check | Outcome |
|---|---|
| `python -m unittest tests.test_review tests.test_review_store -q` | PASS, exit 0, 13 passed |
| Offline discovery below | PASS for 57 executed tests, exit 0, 62 discovered, 5 skipped, zero failures |
| `git diff --check 3c178289a6ab37a3c3c629233b74c84627ad91af` | PASS, exit 0 |
| `for f in *.sh scripts/*.sh; do bash -n "$f" || exit; done` | PASS, exit 0 |
| `git fsck --no-dangling` | PASS, exit 0 |
| Offscreen rendering of all four fixture rows in each language | PASS, exit 0, no missing glyphs |

```bash
PIP_NO_INDEX=1 python - <<'PY'
import sys, unittest
def offline(event, args):
    if event in ('socket.__new__', 'socket.connect', 'socket.getaddrinfo'):
        raise PermissionError('offline regression run')
sys.addaudithook(offline)
suite = unittest.defaultTestLoader.discover('.')
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
PY
```

The audit hook applies to the discovery interpreter. The local environment also denies network socket creation. The two loopback tests for WAV and TLS were skipped. The optional Meshtastic package was absent, skipping TCP signature, serial API and encoded advisory checks. The optional standalone schema checker was not run because jsonschema was unavailable. No new packages were installed.

Tests covered duplicate inputs, normalization across formats, restart recovery, atomic conflict rollback, age boundaries, repeated decisions, no confirmation action, immutable terminal states through the CLI, pagination, stale and missing data, malformed JSON and privacy redaction. Independent review initially found missing checks for contradictory direction metadata, skipped clips and impossible advisories. After repairs the reviewer reran all 13 focused tests successfully.

A separate local PyQt6 check with QT_QPA_PLATFORM=offscreen loaded the generated HTML through QTextDocument, drew each locale to an in-memory QImage, checked titles and counted zero missing glyph indices using QTextLayout. Counts were 966 English, 831 Hebrew and 1,052 Ukrainian glyphs. HTML tests checked UTF-8, document direction, isolated identifiers and fixed terminology. This is not cross-browser, screen-reader or native-speaker certification.

## Limitations

Review state belongs to one local user account. It is not a tamper-proof audit or user authentication system. Archive expiry uses saved monotonic processing age, independent of wall-clock review time. No field accuracy, delivery, event verification, deployment or live integration claim follows from these checks.
