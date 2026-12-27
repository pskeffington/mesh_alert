# Observation contract verification — 2026-12-27

- Base: `d66449bc8e05a21032dbc725974ae86335efb5ea`.
- Tested clean candidate: `9d987182fad57a6b8d08a1923474bcd782517300`. Changes limited to documentation, a JSON schema and isolated schema check; unchanged monitor, capture, gate, radio and backend.
- Isolated cloud Linux, Python, jsonschema 4.26.0. `python3 contracts/check_observation.py`: 22/22 synthetic cases passed (schema validity, classification/availability, excluded inputs, UTC date and local directional note). No device/model/radio access.
- `python3 -m unittest discover -v`: 42 tests, 38 passed, 3 skipped (optional radio client absent), 1 failed. `tests.test_lan.LANTests.test_https_verified_context_and_fixed_destination` expected an empty CA store after mocking CA load; observed one preloaded root CA. The same isolated test fails at the pinned base. This is a pre-existing test failure in this environment, not proof of deployment compromise or a candidate regression. The existing real local TLS identity fixture passed; investigate trust-store behavior before live deployment rather than weakening certificate validation.
- Shell syntax check across repository sh files passed. `git diff --check` against the pinned base passed.
- No operational tests, installation, service restart, production changes, radio transmission, directional field accuracy or model accuracy claimed. Additional docs-only changes after the tested revision record this receipt and test invocation.
